"""Счётчики событий: карусели, кружки, отказы по квоте, ошибки.

Хранятся в той же sqlite, что квоты и библиотека, поэтому /stats переживает
перезапуск бота и не требует отдельного стека метрик.
"""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .db import open_db

CAROUSEL = "carousel"
CIRCLE = "circle"
QUOTA_REFUSED = "quota_refused"
ERROR = "error"
PAID = "paid"

# Воронка: от захода до готовой карусели. Порядок важен — первый шаг база.
START = "start"
DEMO = "demo"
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
CREATE TABLE IF NOT EXISTS timings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    day TEXT NOT NULL,
    ms INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS timings_day ON timings (day, kind);
"""

# Человеческие названия замеряемых операций для админки.
KINDS: dict[str, str] = {
    "render": "рендер карусели",
    "circle": "кружок с субтитрами",
    "source": "загрузка статьи",
    "transcribe": "распознавание речи",
}


def today(now: datetime | None = None) -> str:
    return (now or datetime.now(UTC)).strftime("%Y-%m-%d")


def _percentile(values: list[int], share: int) -> int:
    """Ближайший ранг: p50 для 4 замеров — второй, p95 — последний."""
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, (len(ordered) * share + 99) // 100 - 1))
    return ordered[index]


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
        return open_db(self.path)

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

    def timing(self, kind: str, ms: float, *, day: str | None = None) -> None:
        """Запоминает длительность операции — для экрана «Скорость»."""
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO timings (kind, day, ms) VALUES (?, ?, ?)",
                (kind, day or today(), int(ms)),
            )

    def speeds(self, days: int = 7, *, now: datetime | None = None) -> dict[str, dict]:
        """По каждому виду операции за `days` дней: сколько, p50, p95, максимум."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=days - 1)).strftime("%Y-%m-%d")
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT kind, ms FROM timings WHERE day >= ? ORDER BY kind, ms", (since,)
            ).fetchall()
        grouped: dict[str, list[int]] = {}
        for row in rows:
            grouped.setdefault(str(row["kind"]), []).append(int(row["ms"]))
        result: dict[str, dict] = {}
        for kind, values in grouped.items():
            result[kind] = {
                "count": len(values),
                "p50": _percentile(values, 50),
                "p95": _percentile(values, 95),
                "max": values[-1],
            }
        return result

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
