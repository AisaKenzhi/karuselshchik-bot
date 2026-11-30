"""Флаги функций: включение по проценту пользователей или по списку id, из админки.

Флаг без записи в базе выключен для всех: так новая функция сначала появляется
у тех, кому её включили вручную. Решение детерминированное — один и тот же
человек всегда попадает в ту же группу, поэтому «покатили на 10 %» не мигает
при каждом нажатии.
"""

from __future__ import annotations

import sqlite3
import zlib
from dataclasses import dataclass, field
from datetime import UTC, datetime

from .db import ClosingConnection

SCHEMA = """
CREATE TABLE IF NOT EXISTS flags (
    name TEXT PRIMARY KEY,
    percent INTEGER NOT NULL DEFAULT 0,
    users TEXT NOT NULL DEFAULT '',
    updated TEXT
);
"""

# Известные флаги: имя → что включает. Порядок задаёт экран админки.
KNOWN = {
    "stars": "оплата PRO звёздами Telegram",
}


def bucket(name: str, user_id: int) -> int:
    """Стабильный «процент» пользователя для флага: 0–99."""
    return zlib.crc32(f"{name}:{user_id}".encode()) % 100


@dataclass
class Flag:
    name: str
    percent: int = 0
    users: set[int] = field(default_factory=set)
    updated: str = ""

    def allows(self, user_id: int) -> bool:
        if user_id in self.users:
            return True
        if self.percent <= 0:
            return False
        if self.percent >= 100:
            return True
        return bucket(self.name, user_id) < self.percent

    def line(self) -> str:
        who = f"{self.percent} %" if self.percent else "выключен"
        extra = f" · вручную: {len(self.users)}" if self.users else ""
        return f"{self.name}: {who}{extra}"


class Flags:
    def __init__(self, path) -> None:
        self.path = path
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.path, timeout=10, isolation_level=None, factory=ClosingConnection
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def get(self, name: str) -> Flag:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT name, percent, users, updated FROM flags WHERE name = ?", (name,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return Flag(name)
        return Flag(
            name=str(row["name"]),
            percent=int(row["percent"]),
            users=_ids(row["users"]),
            updated=str(row["updated"] or ""),
        )

    def enabled(self, name: str, user_id: int) -> bool:
        return self.get(name).allows(user_id)

    def set(
        self,
        name: str,
        percent: int | None = None,
        users: set[int] | None = None,
        now: datetime | None = None,
    ) -> Flag:
        current = self.get(name)
        flag = Flag(
            name=name,
            percent=current.percent if percent is None else _clamp(percent),
            users=current.users if users is None else set(users),
            updated=(now or datetime.now(UTC)).isoformat(),
        )
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO flags (name, percent, users, updated) VALUES (?, ?, ?, ?)"
                " ON CONFLICT(name) DO UPDATE SET percent = excluded.percent,"
                " users = excluded.users, updated = excluded.updated",
                (flag.name, flag.percent, _dump(flag.users), flag.updated),
            )
        return flag

    def allow(self, name: str, user_id: int) -> Flag:
        """Включает флаг одному человеку, не трогая процент."""
        return self.set(name, users=self.get(name).users | {user_id})

    def deny(self, name: str, user_id: int) -> Flag:
        return self.set(name, users=self.get(name).users - {user_id})

    def all(self) -> list[Flag]:
        return [self.get(name) for name in KNOWN]


def _clamp(percent: int) -> int:
    return max(0, min(100, int(percent)))


def _dump(users: set[int]) -> str:
    return ",".join(str(user_id) for user_id in sorted(users))


def _ids(value: str | None) -> set[int]:
    if not value:
        return set()
    result = set()
    for part in str(value).split(","):
        part = part.strip()
        if part.lstrip("-").isdigit():
            result.add(int(part))
    return result
