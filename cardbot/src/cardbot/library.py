"""Библиотека готовых каруселей: file_id карточек для инлайн-режима.

file_id принадлежит боту, поэтому инлайн может отдавать ранее отправленные фото
без публичного хостинга.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    theme TEXT NOT NULL,
    file_ids TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_items_user ON items(user_id, id DESC);
"""


@dataclass(frozen=True)
class LibraryItem:
    id: int
    user_id: int
    title: str
    theme: str
    file_ids: tuple[str, ...]
    created_at: str


class Library:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def add(
        self,
        user_id: int,
        title: str,
        theme: str,
        file_ids: tuple[str, ...] | list[str],
        *,
        now: datetime | None = None,
    ) -> int:
        if not file_ids:
            raise ValueError("нужен хотя бы один file_id")
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO items (user_id, title, theme, file_ids, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (user_id, title[:120], theme, json.dumps(list(file_ids)), moment),
            )
            return int(cursor.lastrowid)

    def recent(self, user_id: int, limit: int = 10) -> list[LibraryItem]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [self._row(row) for row in rows]

    def count(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM items WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["n"])

    @staticmethod
    def _row(row: sqlite3.Row) -> LibraryItem:
        return LibraryItem(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            title=str(row["title"]),
            theme=str(row["theme"]),
            file_ids=tuple(json.loads(row["file_ids"])),
            created_at=str(row["created_at"]),
        )
