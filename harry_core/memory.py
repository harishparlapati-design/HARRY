"""Persistent, inspectable memory store built on SQLite (standard library).

Stores administrator-approved facts, preferences and conversation turns.
Every memory keeps provenance (source), confidence, timestamps and an optional
expiry. Values that look like credentials are rejected.
"""

from __future__ import annotations

import re
import sqlite3
import time
from pathlib import Path
from typing import Callable

from .audit import contains_secret

_TOKEN = re.compile(r"\w+", re.UNICODE)
_STOPWORDS = frozenset(
    "a an the is are was were be been to of in on at for with and or but if then "
    "this that these those it its as by from my your i you me we they".split()
)
SNIPPET_LIMIT = 2000
VALID_KINDS = frozenset({"fact", "preference", "project", "procedure", "person"})


class SecretRejected(ValueError):
    """Raised when text passed to memory looks like a credential."""


def tokens(text: str) -> list[str]:
    out = []
    for tok in _TOKEN.findall(str(text).lower()):
        if tok in _STOPWORDS or len(tok) < 2:
            continue
        out.append(tok)
    return out


class MemoryStore:
    def __init__(self, db_path: str | Path, clock: Callable[[], float] = time.time):
        self.db_path = Path(db_path)
        self._clock = clock
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._migrate()

    def _migrate(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                kind TEXT NOT NULL DEFAULT 'fact',
                tags TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL DEFAULT 'user',
                confidence REAL NOT NULL DEFAULT 1.0,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                expires_at REAL
            );
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL,
                role TEXT NOT NULL,
                text TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # -- long-term memory -------------------------------------------------

    def remember(
        self,
        text: str,
        kind: str = "fact",
        tags: tuple[str, ...] | list[str] = (),
        source: str = "user",
        confidence: float = 1.0,
        ttl_seconds: float | None = None,
    ) -> int:
        clean = str(text).strip()
        if not clean:
            raise ValueError("memory text is empty")
        if len(clean) > SNIPPET_LIMIT:
            raise ValueError(f"memory text is too long (max {SNIPPET_LIMIT} chars)")
        if kind not in VALID_KINDS:
            raise ValueError(f"unknown memory kind: {kind}")
        if contains_secret(clean):
            raise SecretRejected("memory looks like it contains a credential; not stored")
        if not 0.0 <= float(confidence) <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        now = self._clock()
        expires_at = None if ttl_seconds is None else now + float(ttl_seconds)
        tag_str = ",".join(sorted({str(t).strip().lower() for t in tags if str(t).strip()}))
        cur = self._conn.execute(
            "INSERT INTO memories (text, kind, tags, source, confidence, created_at, updated_at, expires_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (clean, kind, tag_str, str(source), float(confidence), now, now, expires_at),
        )
        self._conn.commit()
        return int(cur.lastrowid)

    def get(self, memory_id: int) -> dict | None:
        row = self._conn.execute("SELECT * FROM memories WHERE id = ?", (int(memory_id),)).fetchone()
        return self._row(row) if row else None

    def _row(self, row: sqlite3.Row) -> dict:
        item = dict(row)
        item["tags"] = [t for t in str(item.get("tags") or "").split(",") if t]
        return item

    def _expired(self, item: dict) -> bool:
        return item.get("expires_at") is not None and item["expires_at"] <= self._clock()

    def list_all(self, kind: str | None = None, tag: str | None = None, limit: int = 100) -> list[dict]:
        self.purge_expired()
        sql = "SELECT * FROM memories"
        clauses, params = [], []
        if kind:
            clauses.append("kind = ?")
            params.append(kind)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY updated_at DESC LIMIT ?"
        params.append(int(limit))
        items = [self._row(r) for r in self._conn.execute(sql, params).fetchall()]
        if tag:
            wanted = tag.strip().lower()
            items = [i for i in items if wanted in i["tags"]]
        return items

    def search(self, query: str, limit: int = 5, kind: str | None = None) -> list[dict]:
        self.purge_expired()
        q = set(tokens(query))
        if not q:
            return []
        rows = self._conn.execute("SELECT * FROM memories").fetchall()
        scored = []
        for row in rows:
            item = self._row(row)
            if kind and item["kind"] != kind:
                continue
            overlap = len(q & set(tokens(item["text"] + " " + " ".join(item["tags"]))))
            if not overlap:
                continue
            score = overlap + float(item["confidence"]) * 0.5
            scored.append((score, item["updated_at"], item))
        scored.sort(key=lambda x: (-x[0], -x[1]))
        return [item for _, _, item in scored[: max(0, int(limit))]]

    def correct(
        self,
        memory_id: int,
        text: str | None = None,
        tags: tuple[str, ...] | list[str] | None = None,
        confidence: float | None = None,
    ) -> bool:
        item = self.get(memory_id)
        if item is None:
            return False
        new_text = item["text"] if text is None else str(text).strip()
        if not new_text:
            raise ValueError("memory text is empty")
        if contains_secret(new_text):
            raise SecretRejected("memory looks like it contains a credential; not stored")
        new_tags = item["tags"] if tags is None else sorted({str(t).strip().lower() for t in tags if str(t).strip()})
        new_conf = item["confidence"] if confidence is None else float(confidence)
        if not 0.0 <= new_conf <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        self._conn.execute(
            "UPDATE memories SET text = ?, tags = ?, confidence = ?, updated_at = ? WHERE id = ?",
            (new_text, ",".join(new_tags), new_conf, self._clock(), int(memory_id)),
        )
        self._conn.commit()
        return True

    def forget(self, memory_id: int) -> bool:
        cur = self._conn.execute("DELETE FROM memories WHERE id = ?", (int(memory_id),))
        self._conn.commit()
        return cur.rowcount > 0

    def forget_matching(self, query: str) -> int:
        q = str(query).strip().lower()
        if not q:
            return 0
        cur = self._conn.execute("DELETE FROM memories WHERE lower(text) LIKE ?", (f"%{q}%",))
        self._conn.commit()
        return int(cur.rowcount)

    def purge_expired(self) -> int:
        now = self._clock()
        cur = self._conn.execute("DELETE FROM memories WHERE expires_at IS NOT NULL AND expires_at <= ?", (now,))
        self._conn.commit()
        return int(cur.rowcount)

    # -- conversation turns ----------------------------------------------

    def add_turn(self, role: str, text: str) -> None:
        if role not in ("user", "assistant", "system"):
            raise ValueError(f"bad role: {role}")
        self._conn.execute(
            "INSERT INTO turns (ts, role, text) VALUES (?, ?, ?)",
            (self._clock(), role, str(text)),
        )
        self._conn.commit()

    def recent_turns(self, limit: int = 10) -> list[dict]:
        rows = self._conn.execute(
            "SELECT ts, role, text FROM turns ORDER BY id DESC LIMIT ?", (int(limit),)
        ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def stats(self) -> dict:
        mem = self._conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        turns = self._conn.execute("SELECT COUNT(*) FROM turns").fetchone()[0]
        return {"memories": int(mem), "turns": int(turns)}
