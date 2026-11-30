"""Счётчики событий: карусели, кружки, отказы по квоте, ошибки.

Хранятся в той же sqlite, что квоты и библиотека, поэтому /stats переживает
перезапуск бота и не требует отдельного стека метрик.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .db import ClosingConnection

CAROUSEL = "carousel"
CIRCLE = "circle"
QUOTA_REFUSED = "quota_refused"
ERROR = "error"
PAID = "paid"

SCHEMA = """
CREATE TABLE IF NOT EXISTS counters (
    name TEXT PRIMARY KEY,
    value INTEGER NOT NULL DEFAULT 0
);
"""


class Metrics:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10, factory=ClosingConnection)
        conn.row_factory = sqlite3.Row
        return conn

    def bump(self, name: str, amount: int = 1) -> int:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO counters (name, value) VALUES (?, ?) "
                "ON CONFLICT(name) DO UPDATE SET value = value + excluded.value",
                (name, amount),
            )
            row = conn.execute(
                "SELECT value FROM counters WHERE name = ?", (name,)
            ).fetchone()
        return int(row["value"])

    def value(self, name: str) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM counters WHERE name = ?", (name,)
            ).fetchone()
        return 0 if row is None else int(row["value"])

    def snapshot(self) -> dict[str, int]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name, value FROM counters ORDER BY name"
            ).fetchall()
        return {str(row["name"]): int(row["value"]) for row in rows}


def format_stats(stats: dict[str, int], *, payments: int, pro: int, free: int) -> str:
    """Текст для /stats: только цифры, которые бот реально считает."""
    lines = [
        "📊 Статистика",
        f"Карусели: {stats.get(CAROUSEL, 0)}",
        f"Кружки: {stats.get(CIRCLE, 0)}",
        f"Отказы по квоте: {stats.get(QUOTA_REFUSED, 0)}",
        f"Ошибки: {stats.get(ERROR, 0)}",
        f"Оплат: {payments}",
        f"PRO: {pro}, бесплатных: {free}",
    ]
    return "\n".join(lines)
