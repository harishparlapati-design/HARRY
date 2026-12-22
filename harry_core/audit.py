"""Append-only audit log with secret redaction.

Every tool call, permission denial and memory change can be recorded here.
Secret-shaped values are replaced before they reach disk.
"""

from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

# Patterns that look like credentials. They are redacted, never logged.
SECRET_PATTERNS = (
    re.compile(r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key)\b[\"']?\s*[:=]\s*[\"']?[^\s\"',}]+"),
    re.compile(r"(?i)\bbearer\s+[a-z0-9._\-]+"),
    re.compile(r"\bsk-[A-Za-z0-9]{10,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

REDACTED = "[REDACTED]"


def contains_secret(text: str) -> bool:
    """Return True when the text looks like it contains a credential."""
    return any(p.search(str(text)) for p in SECRET_PATTERNS)


def redact(text: str) -> str:
    """Replace secret-shaped substrings with a redaction marker."""
    out = str(text)
    for pattern in SECRET_PATTERNS:
        out = pattern.sub(REDACTED, out)
    return out


class AuditLog:
    """Thread-safe JSON-lines audit log. Each line is one event."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def write(self, event: str, actor: str = "system", **fields) -> dict:
        record = {
            "ts": time.time(),
            "event": str(event),
            "actor": str(actor),
        }
        for key, value in fields.items():
            if isinstance(value, (dict, list, tuple)):
                value = redact(json.dumps(value, ensure_ascii=False, default=str))
            else:
                value = redact(str(value))
            record[key] = value
        line = json.dumps(record, ensure_ascii=False)
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        return record

    def read(self, limit: int = 100) -> list[dict]:
        if not self.path.exists():
            return []
        with self._lock:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        out = []
        for line in lines[-limit:]:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
        return out
