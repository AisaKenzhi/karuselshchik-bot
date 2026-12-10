"""Библиотека готовых каруселей: file_id карточек для инлайн-режима.

file_id принадлежит боту, поэтому инлайн может отдавать ранее отправленные фото
без публичного хостинга.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .db import open_db

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    theme TEXT NOT NULL,
    file_ids TEXT NOT NULL,
    created_at TEXT NOT NULL,
    dir TEXT,
    claimed INTEGER NOT NULL DEFAULT 0,
    reminded INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_items_user ON items(user_id, id DESC);
"""

EXTRA_COLUMNS = {
    "dir": "TEXT",
    "claimed": "INTEGER NOT NULL DEFAULT 0",
    "reminded": "INTEGER NOT NULL DEFAULT 0",
}


@dataclass(frozen=True)
class LibraryItem:
    id: int
    user_id: int
    title: str
    theme: str
    file_ids: tuple[str, ...]
    created_at: str
    dir: str | None = None
    claimed: bool = False
    reminded: bool = False


class Library:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            self._migrate(conn)

    @staticmethod
    def _migrate(conn: sqlite3.Connection) -> None:
        """Старые базы получают новые колонки без потери каруселей."""
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(items)")}
        for name, ddl in EXTRA_COLUMNS.items():
            if name not in existing:
                conn.execute(f"ALTER TABLE items ADD COLUMN {name} {ddl}")

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def add(
        self,
        user_id: int,
        title: str,
        theme: str,
        file_ids: tuple[str, ...] | list[str],
        *,
        dir: str | None = None,
        now: datetime | None = None,
    ) -> int:
        if not file_ids:
            raise ValueError("нужен хотя бы один file_id")
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO items (user_id, title, theme, file_ids, created_at, dir) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, title[:120], theme, json.dumps(list(file_ids)), moment, dir),
            )
            rowid = cursor.lastrowid
            if rowid is None:  # pragma: no cover - sqlite всегда отдаёт rowid
                raise RuntimeError("sqlite не вернул rowid")
            return int(rowid)

    def find_by_file_id(self, file_id: str) -> int | None:
        """id карусели по file_id одной из карточек — для жалоб и модерации."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, file_ids FROM items"
            ).fetchall()
        for row in rows:
            if file_id in tuple(json.loads(row["file_ids"])):
                return int(row["id"])
        return None

    def get(self, item_id: int, user_id: int) -> LibraryItem | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM items WHERE id = ? AND user_id = ?", (item_id, user_id)
            ).fetchone()
        return None if row is None else self._row(row)

    def replace_file_id(
        self, item_id: int, user_id: int, index: int, file_id: str
    ) -> bool:
        """Меняет одну карточку в карусели: остальные file_id остаются как были."""
        item = self.get(item_id, user_id)
        if item is None or not 0 <= index < len(item.file_ids):
            return False
        files = list(item.file_ids)
        files[index] = file_id
        with self._connect() as conn:
            conn.execute(
                "UPDATE items SET file_ids = ? WHERE id = ? AND user_id = ?",
                (json.dumps(files), item_id, user_id),
            )
        return True

    def mark_claimed(self, item_id: int, user_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE items SET claimed = 1 WHERE id = ? AND user_id = ?",
                (item_id, user_id),
            )

    def due_reminders(
        self, *, age_hours: int = 24, now: datetime | None = None, limit: int = 50
    ) -> list[LibraryItem]:
        """Карусели старше age_hours, которые пользователь так и не забрал."""
        moment = now or datetime.now(UTC)
        cutoff = (moment - timedelta(hours=age_hours)).isoformat(timespec="seconds")
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE claimed = 0 AND reminded = 0 "
                "AND created_at <= ? ORDER BY id LIMIT ?",
                (cutoff, limit),
            ).fetchall()
        return [self._row(row) for row in rows]

    def mark_reminded(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE items SET reminded = 1 WHERE id = ?", (item_id,))

    def totals(self) -> tuple[int, int]:
        """Сколько каруселей в библиотеке и у скольких пользователей."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS items, COUNT(DISTINCT user_id) AS users FROM items"
            ).fetchone()
        return int(row["items"]), int(row["users"])

    def recent_all(self, limit: int = 10) -> list[LibraryItem]:
        """Последние карусели всех пользователей — для админ-панели."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items ORDER BY id DESC LIMIT ?", (max(0, limit),)
            ).fetchall()
        return [self._row(row) for row in rows]

    def older_than(self, user_id: int, keep: int = 20) -> list[LibraryItem]:
        """Всё, что старше keep последних каруселей пользователя."""
        if keep < 0:
            raise ValueError("keep не может быть отрицательным")
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE user_id = ? ORDER BY id DESC LIMIT -1 OFFSET ?",
                (user_id, keep),
            ).fetchall()
        return [self._row(row) for row in rows]

    def expired(self, created_before: str) -> list[LibraryItem]:
        """Карусели, созданные раньше указанного момента (isoformat, UTC)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE created_at < ?", (created_before,)
            ).fetchall()
        return [self._row(row) for row in rows]

    def all_dirs(self) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT dir FROM items WHERE dir IS NOT NULL"
            ).fetchall()
        return {str(row["dir"]) for row in rows}

    def remove(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM items WHERE id = ?", (item_id,))

    def forget(self, user_id: int) -> list[str]:
        """Удаляет карусели пользователя и возвращает папки, которые надо стереть."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT dir FROM items WHERE user_id = ? AND dir IS NOT NULL", (user_id,)
            ).fetchall()
            conn.execute("DELETE FROM items WHERE user_id = ?", (user_id,))
        return [str(row["dir"]) for row in rows]

    def made_since(self, user_id: int, since: str) -> list[LibraryItem]:
        """Карусели пользователя, созданные начиная с даты `since` (YYYY-MM-DD)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE user_id = ? AND created_at >= ? "
                "ORDER BY id DESC",
                (user_id, since),
            ).fetchall()
        return [self._row(row) for row in rows]

    def search(self, user_id: int, query: str, limit: int = 10) -> list[LibraryItem]:
        """Ищет карусели пользователя по заголовку без учёта регистра.

        Сравнение идёт в Python через casefold: SQLite LIKE не знает регистра
        для кириллицы.
        """
        needle = query.strip().casefold()
        if not needle:
            return []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE user_id = ? ORDER BY id DESC", (user_id,)
            ).fetchall()
        found = [
            item
            for item in (self._row(row) for row in rows)
            if needle in item.title.casefold()
        ]
        return found[: max(0, limit)]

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
            dir=None if row["dir"] is None else str(row["dir"]),
            claimed=bool(row["claimed"]),
            reminded=bool(row["reminded"]),
        )
