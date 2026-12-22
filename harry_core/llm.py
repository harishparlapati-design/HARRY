"""Model provider layer with a fallback chain.

OllamaProvider talks to a local Ollama server over HTTP using only the
standard library. Tests inject a fake transport; no network is used in tests.
Other providers can implement the same small `chat(messages) -> str` method.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Callable, Protocol

Messages = list[dict[str, str]]
Transport = Callable[[str, dict, float], dict]


class ProviderError(RuntimeError):
    """Raised when a provider cannot produce a response."""


class ChatProvider(Protocol):
    name: str

    def chat(self, messages: Messages) -> str: ...


def _urllib_post(url: str, payload: dict, timeout: float) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise ProviderError(f"request failed: {exc}") from exc


class OllamaProvider:
    name = "ollama"

    def __init__(
        self,
        host: str = "http://127.0.0.1:11434",
        model: str = "llama3.1:8b",
        timeout: float = 30.0,
        transport: Transport | None = None,
    ):
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = float(timeout)
        self._transport = transport or _urllib_post

    def chat(self, messages: Messages) -> str:
        payload = {"model": self.model, "messages": messages, "stream": False}
        try:
            data = self._transport(f"{self.host}/api/chat", payload, self.timeout)
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"ollama transport error: {exc}") from exc
        if not isinstance(data, dict):
            raise ProviderError("ollama returned a non-object response")
        message = data.get("message") or {}
        content = str(message.get("content") or "").strip()
        if not content:
            raise ProviderError("ollama returned an empty response")
        return content


class FallbackChain:
    """Try providers in order. Raise ProviderError only if every one fails."""

    name = "fallback_chain"

    def __init__(self, providers: list[ChatProvider]):
        if not providers:
            raise ValueError("fallback chain needs at least one provider")
        self.providers = list(providers)
        self.errors: list[str] = []

    def chat(self, messages: Messages) -> str:
        self.errors = []
        for provider in self.providers:
            try:
                return provider.chat(messages)
            except Exception as exc:
                self.errors.append(f"{getattr(provider, 'name', 'provider')}: {exc}")
        raise ProviderError("all providers failed: " + "; ".join(self.errors))
