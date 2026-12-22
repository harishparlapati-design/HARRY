"""HARRY configuration. All values come from environment variables or defaults.

No secret values are stored here. Tokens and keys, when needed, are read from
the environment by the module that uses them.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _default_data_dir() -> Path:
    return Path(os.environ.get("HARRY_DATA_DIR", str(Path.home() / ".harry" / "data")))


@dataclass(frozen=True)
class Settings:
    data_dir: Path = field(default_factory=_default_data_dir)
    ollama_host: str = field(
        default_factory=lambda: os.environ.get("HARRY_OLLAMA_HOST", "http://127.0.0.1:11434")
    )
    ollama_model: str = field(
        default_factory=lambda: os.environ.get("HARRY_OLLAMA_MODEL", "llama3.1:8b")
    )
    request_timeout: float = 30.0
    memory_db_name: str = "harry_memory.sqlite3"
    audit_log_name: str = "audit.jsonl"

    @property
    def memory_db_path(self) -> Path:
        return self.data_dir / self.memory_db_name

    @property
    def audit_log_path(self) -> Path:
        return self.data_dir / self.audit_log_name

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
