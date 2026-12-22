"""Permission policy for tools.

Tools declare a permission name and a risk level. The policy denies by default.
"control" risk tools (for example launching desktop apps) require the
administrator to turn on control access explicitly.
"""

from __future__ import annotations

from typing import Iterable

RISK_LEVELS = frozenset({"read", "write", "control"})

# Read-only tools and local memory are granted by default.
DEFAULT_GRANTS = frozenset(
    {
        "time.read",
        "math.calculate",
        "network.read",
        "memory.read",
        "memory.write",
    }
)


class PermissionDenied(PermissionError):
    """Raised when a tool call is not allowed by the current policy."""


class PermissionPolicy:
    def __init__(self, granted: Iterable[str] | None = None, allow_control: bool = False):
        self._granted = set(DEFAULT_GRANTS if granted is None else granted)
        self.allow_control = bool(allow_control)

    @property
    def granted(self) -> frozenset[str]:
        return frozenset(self._granted)

    def grant(self, permission: str) -> None:
        self._granted.add(str(permission))

    def revoke(self, permission: str) -> None:
        self._granted.discard(str(permission))

    def is_granted(self, permission: str) -> bool:
        return str(permission) in self._granted

    def check(self, permission: str, risk: str) -> None:
        if risk not in RISK_LEVELS:
            raise ValueError(f"unknown risk level: {risk!r}")
        if risk == "control" and not self.allow_control:
            raise PermissionDenied(
                f"control-level tool '{permission}' needs explicit administrator approval"
            )
        if not self.is_granted(permission):
            raise PermissionDenied(f"permission '{permission}' is not granted")
