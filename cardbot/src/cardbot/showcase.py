"""R4.8: публичная витрина лучших каруселей — только по согласию автора."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime

from .db import open_db


@dataclass(frozen=True)
class ShowcaseItem:
    item_id: int
    user_id: int
    title: str
    theme: str
    file_ids: tuple[str, ...]
    added_at: str


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class Showcase:
    """Витрина — отдельное хранение: библиотека чистится ретенцией, витрина нет."""

    def __init__(self, path) -> None:
        self.path = path
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS showcase ("
                " item_id INTEGER PRIMARY KEY,"
                " user_id INTEGER NOT NULL,"
                " title TEXT NOT NULL DEFAULT '',"
                " theme TEXT NOT NULL DEFAULT '',"
                " file_ids TEXT NOT NULL,"
                " added_at TEXT NOT NULL)"
            )

    def add(
        self,
        item_id: int,
        user_id: int,
        title: str,
        theme: str,
        file_ids: tuple[str, ...] | list[str],
    ) -> None:
        """Согласие автора дано — карусель в витрине. file_ids копируются."""
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO showcase (item_id, user_id, title, theme, file_ids, added_at)"
                " VALUES (?, ?, ?, ?, ?, ?)"
                " ON CONFLICT(item_id) DO UPDATE SET"
                " file_ids = excluded.file_ids, added_at = excluded.added_at",
                (item_id, user_id, title[:120], theme, json.dumps(list(file_ids)), _now()),
            )

    def remove(self, item_id: int) -> bool:
        with open_db(self.path) as conn:
            cursor = conn.execute("DELETE FROM showcase WHERE item_id = ?", (item_id,))
            return cursor.rowcount == 1

    def contains(self, item_id: int) -> bool:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT 1 FROM showcase WHERE item_id = ?", (item_id,)
            ).fetchone()
        return row is not None

    def latest(self, limit: int = 5) -> list[ShowcaseItem]:
        with open_db(self.path) as conn:
            rows = conn.execute(
                "SELECT item_id, user_id, title, theme, file_ids, added_at"
                " FROM showcase ORDER BY rowid DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            ShowcaseItem(
                int(r["item_id"]), int(r["user_id"]), str(r["title"]), str(r["theme"]),
                tuple(json.loads(r["file_ids"])), str(r["added_at"]),
            )
            for r in rows
        ]

    def count(self) -> int:
        with open_db(self.path) as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM showcase").fetchone()
        return int(row["n"])
