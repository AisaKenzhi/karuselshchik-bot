"""Счётчики событий: карусели, кружки, отказы по квоте, ошибки.

Хранятся в той же sqlite, что квоты и библиотека, поэтому /stats переживает
перезапуск бота и не требует отдельного стека метрик.
"""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .db import ClosingConnection

CAROUSEL = "carousel"
CIRCLE = "circle"
QUOTA_REFUSED = "quota_refused"
ERROR = "error"
PAID = "paid"

# Воронка: от захода до готовой карусели. Порядок важен — первый шаг база.
START = "start"
MATERIAL = "material"
THEME = "theme"
RENDERED = "rendered"

FUNNEL_STEPS: tuple[tuple[str, str], ...] = (
    (START, "Зашли в бота"),
    (MATERIAL, "Прислали материал"),
    (THEME, "Выбрали шаблон"),
    (RENDERED, "Получили карусель"),
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS counters (
    name TEXT PRIMARY KEY,
    value INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS daily (
    day TEXT NOT NULL,
    name TEXT NOT NULL,
    value INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, name)
);
"""


def today(now: datetime | None = None) -> str:
    return (now or datetime.now(UTC)).strftime("%Y-%m-%d")


def funnel_report(counts: dict[str, int]) -> list[str]:
    """Строки воронки: количество на шаге и конверсия из предыдущего."""
    lines: list[str] = []
    previous: int | None = None
    for key, label in FUNNEL_STEPS:
        value = counts.get(key, 0)
        share = "" if not previous else f" · {value / previous:.0%}"
        lines.append(f"{label}: {value}{share}")
        previous = value
    return lines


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

    def bump_day(self, name: str, *, day: str | None = None, amount: int = 1) -> int:
        """Счётчик за конкретный день (UTC): воронка не смешивается по датам."""
        stamp = day or today()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO daily (day, name, value) VALUES (?, ?, ?) "
                "ON CONFLICT(day, name) DO UPDATE SET value = value + excluded.value",
                (stamp, name, amount),
            )
            row = conn.execute(
                "SELECT value FROM daily WHERE day = ? AND name = ?", (stamp, name)
            ).fetchone()
        return int(row["value"])

    def daily(self, day: str | None = None) -> dict[str, int]:
        stamp = day or today()
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name, value FROM daily WHERE day = ? ORDER BY name", (stamp,)
            ).fetchall()
        return {str(row["name"]): int(row["value"]) for row in rows}

    def daily_range(
        self, days: int = 7, *, now: datetime | None = None
    ) -> list[tuple[str, dict[str, int]]]:
        """Последние `days` дней по убыванию даты; пустой день — пустой словарь."""
        moment = now or datetime.now(UTC)
        result: list[tuple[str, dict[str, int]]] = []
        for shift in range(days):
            stamp = (moment - timedelta(days=shift)).strftime("%Y-%m-%d")
            result.append((stamp, self.daily(stamp)))
        return result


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
    for variant in ("A", "B"):
        shown = stats.get(f"ab_render_{variant}", 0)
        taken = stats.get(f"ab_taken_{variant}", 0)
        if shown or taken:
            share = f" ({taken * 100 // shown} %)" if shown else ""
            lines.append(f"CTA {variant}: показан {shown}, забрали {taken}{share}")
    return "\n".join(lines)
