"""Safe built-in tools registered into a ToolRegistry.

- get_time: read-only clock.
- calculate: safe arithmetic through Python's AST, no eval().
- wikipedia_lookup: read-only summary lookup (network, injectable fetch).
- web_search: provider-based search (injectable provider).
- launch_app: control-level, allowlist only, no shell. Denied by default.
"""

from __future__ import annotations

import ast
import datetime as _dt
import json
import operator
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

from .tools import ToolRegistry, ToolSpec

_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_EXPRESSION_CHARS = 120
MAX_EXPONENT = 64


def safe_calculate(expression: str) -> float | int:
    """Evaluate a basic arithmetic expression. Raise ValueError when unsafe."""
    expr = str(expression)
    if not expr or len(expr) > MAX_EXPRESSION_CHARS:
        raise ValueError("expression is empty or too long")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid expression") from exc

    def visit(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
                raise ValueError("exponent is too large")
            return _ALLOWED_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        raise ValueError("expression contains a disallowed operation")

    return visit(tree)


def _get_time(args: dict) -> dict:
    now = _dt.datetime.now(_dt.timezone.utc)
    return {
        "utc_iso": now.isoformat(timespec="seconds"),
        "local_iso": _dt.datetime.now().isoformat(timespec="seconds"),
        "weekday": now.strftime("%A"),
    }


def _calculate(args: dict) -> dict:
    return {"expression": args["expression"], "value": safe_calculate(args["expression"])}


def _default_fetch_json(url: str, timeout: float = 10.0) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "HARRY/0.1 (personal assistant)"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _wikipedia(args: dict, fetch_json: Callable[[str], dict] | None = None) -> dict:
    title = str(args["title"]).strip()
    if not title or len(title) > 200:
        raise ValueError("title is empty or too long")
    fetch = fetch_json or _default_fetch_json
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title, safe="")
    try:
        data = fetch(url)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise RuntimeError(f"wikipedia lookup failed: {exc}") from exc
    return {
        "title": data.get("title", title),
        "summary": data.get("extract", ""),
        "url": (data.get("content_urls") or {}).get("desktop", {}).get("page", ""),
    }


class _DuckDuckGoLite:
    """Minimal HTML search reader. Returns title/link/snippet items."""

    name = "duckduckgo_lite"

    def __init__(self, fetch_html: Callable[[str], str] | None = None):
        self._fetch_html = fetch_html or self._default_fetch

    @staticmethod
    def _default_fetch(url: str) -> str:
        request = urllib.request.Request(url, headers={"User-Agent": "HARRY/0.1 (personal assistant)"})
        with urllib.request.urlopen(request, timeout=10.0) as response:
            return response.read().decode("utf-8", errors="replace")

    def search(self, query: str, limit: int = 5) -> list[dict]:
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
        html = self._fetch_html(url)
        results = []
        pattern = re.compile(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S)
        for href, title in pattern.findall(html):
            clean = re.sub(r"<[^>]+>", "", title).strip()
            results.append({"title": clean, "url": href})
            if len(results) >= limit:
                break
        return results


def _web_search(args: dict, provider: Any = None) -> dict:
    query = str(args["query"]).strip()
    if not query or len(query) > 300:
        raise ValueError("query is empty or too long")
    provider = provider or _DuckDuckGoLite()
    try:
        results = provider.search(query, limit=5)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise RuntimeError(f"web search failed: {exc}") from exc
    return {"query": query, "results": list(results)[:5]}


def _launch_app(args: dict, allowlist: dict[str, list[str]] | None = None,
                launcher: Callable[[list[str]], Any] | None = None) -> dict:
    app = str(args["app"]).strip().lower()
    allowed = {k.lower(): v for k, v in (allowlist or {}).items()}
    if app not in allowed:
        raise PermissionError(f"app '{app}' is not in the allowlist")
    argv = list(allowed[app])
    if not argv:
        raise ValueError(f"app '{app}' has an empty launch command")
    run = launcher or (lambda cmd: subprocess.Popen(cmd, shell=False))  # no shell
    run(argv)
    return {"launched": app}


def register_builtins(
    registry: ToolRegistry,
    *,
    fetch_json: Callable[[str], dict] | None = None,
    search_provider: Any = None,
    app_allowlist: dict[str, list[str]] | None = None,
    app_launcher: Callable[[list[str]], Any] | None = None,
) -> ToolRegistry:
    registry.register(ToolSpec("get_time", "Return current UTC and local time.", "time.read", "read", {}, _get_time))
    registry.register(
        ToolSpec(
            "calculate",
            "Evaluate a safe arithmetic expression.",
            "math.calculate",
            "read",
            {"expression": "str"},
            _calculate,
            timeout=2.0,
        )
    )
    registry.register(
        ToolSpec(
            "wikipedia_lookup",
            "Read a short Wikipedia summary for a title.",
            "network.read",
            "read",
            {"title": "str"},
            lambda args: _wikipedia(args, fetch_json),
            timeout=15.0,
        )
    )
    registry.register(
        ToolSpec(
            "web_search",
            "Search the web and return a few result links.",
            "network.read",
            "read",
            {"query": "str"},
            lambda args: _web_search(args, search_provider),
            timeout=20.0,
        )
    )
    registry.register(
        ToolSpec(
            "launch_app",
            "Start an allowlisted desktop application (no shell).",
            "apps.launch",
            "control",
            {"app": "str"},
            lambda args: _launch_app(args, app_allowlist, app_launcher),
            timeout=10.0,
        )
    )
    return registry
