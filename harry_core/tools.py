"""Typed tool registry with permission checks, timeouts and audit logging.

Replaces the legacy behaviour of importing arbitrary Python files from a
tools folder. Tools are registered in code or configuration with an explicit
permission, risk level and argument schema.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from typing import Any, Callable

from .audit import AuditLog, redact
from .security import PermissionDenied, PermissionPolicy

_TYPE_CHECKS: dict[str, Callable[[Any], bool]] = {
    "str": lambda v: isinstance(v, str),
    "int": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "bool": lambda v: isinstance(v, bool),
}


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    permission: str
    risk: str
    parameters: dict[str, str]
    handler: Callable[[dict], Any]
    timeout: float = 5.0


@dataclass
class ToolResult:
    ok: bool
    result: Any = None
    error: str | None = None
    denied: bool = False

    def as_dict(self) -> dict:
        out: dict[str, Any] = {"ok": self.ok}
        if self.ok:
            out["result"] = self.result
        else:
            out["error"] = self.error
        if self.denied:
            out["denied"] = True
        return out


class ToolRegistry:
    def __init__(self, policy: PermissionPolicy, audit: AuditLog | None = None):
        self.policy = policy
        self.audit = audit
        self._tools: dict[str, ToolSpec] = {}
        self._lock = threading.Lock()

    def register(self, spec: ToolSpec) -> None:
        if spec.risk not in ("read", "write", "control"):
            raise ValueError(f"unknown risk level for tool {spec.name}")
        with self._lock:
            if spec.name in self._tools:
                raise ValueError(f"tool already registered: {spec.name}")
            self._tools[spec.name] = spec

    def get(self, name: str) -> ToolSpec | None:
        return self._tools.get(name)

    def names(self) -> list[str]:
        return sorted(self._tools)

    def catalog(self) -> list[dict]:
        return [
            {
                "name": spec.name,
                "description": spec.description,
                "permission": spec.permission,
                "risk": spec.risk,
                "parameters": dict(spec.parameters),
            }
            for spec in (self._tools[n] for n in self.names())
        ]

    def _audit(self, event: str, **fields) -> None:
        if self.audit is not None:
            actor = fields.pop("actor", "tool_registry")
            self.audit.write(event, actor=actor, **fields)

    def _validate(self, spec: ToolSpec, args: dict) -> str | None:
        for key, type_name in spec.parameters.items():
            required = not type_name.startswith("?")
            base = type_name.lstrip("?")
            if key not in args:
                if required:
                    return f"missing argument: {key}"
                continue
            check = _TYPE_CHECKS.get(base)
            if check is None:
                return f"bad schema type for {key}"
            if not check(args[key]):
                return f"argument {key} must be {base}"
        extra = sorted(set(args) - set(spec.parameters))
        if extra:
            return f"unexpected argument(s): {', '.join(extra)}"
        return None

    def call(self, name: str, args: dict | None = None, actor: str = "user") -> ToolResult:
        args = dict(args or {})
        spec = self._tools.get(str(name))
        if spec is None:
            self._audit("tool_unknown", actor=actor, tool=name)
            return ToolResult(False, error=f"unknown tool: {name}")

        problem = self._validate(spec, args)
        if problem is not None:
            self._audit("tool_invalid_args", actor=actor, tool=name, problem=problem)
            return ToolResult(False, error=problem)

        try:
            self.policy.check(spec.permission, spec.risk)
        except PermissionDenied as exc:
            self._audit("tool_denied", actor=actor, tool=name, reason=str(exc))
            return ToolResult(False, error=f"permission denied: {exc}", denied=True)

        safe_args = redact(json.dumps(args, ensure_ascii=False, default=str))[:500]
        self._audit("tool_call", actor=actor, tool=name, args=safe_args)

        box: dict[str, Any] = {}

        def target() -> None:
            try:
                box["value"] = spec.handler(args)
            except Exception as exc:  # tool failure is data, not a crash
                box["error"] = f"{type(exc).__name__}: {exc}"

        worker = threading.Thread(target=target, daemon=True, name=f"tool-{spec.name}")
        worker.start()
        worker.join(spec.timeout)
        if worker.is_alive():
            self._audit("tool_timeout", actor=actor, tool=name)
            return ToolResult(False, error=f"tool {spec.name} timed out after {spec.timeout}s")
        if "error" in box:
            self._audit("tool_error", actor=actor, tool=name, error=box["error"])
            return ToolResult(False, error=box["error"])

        self._audit("tool_result", actor=actor, tool=name, ok=True)
        return ToolResult(True, result=box.get("value"))
