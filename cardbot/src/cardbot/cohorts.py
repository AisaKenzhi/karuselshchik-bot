"""Удержание: сколько людей, активных N дней назад, вернулись сегодня.

Считаем по таблице `usage` (пользователь × день), она появляется при каждой
генерации — отдельная аналитика не нужна.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

HORIZONS = (1, 7, 30)


def retention(
    activity: dict[int, set[str]], *, day: date, horizon: int
) -> tuple[int, int]:
    """(сколько было активно в день day-horizon, сколько из них заходило в day)."""
    base_day = (day - timedelta(days=horizon)).isoformat()
    today = day.isoformat()
    base = [user for user, days in activity.items() if base_day in days]
    returned = [user for user in base if today in activity[user]]
    return len(base), len(returned)


def report(
    activity: dict[int, set[str]],
    *,
    day: date | None = None,
    horizons: tuple[int, ...] = HORIZONS,
) -> list[str]:
    today = day or datetime.now(UTC).date()
    lines: list[str] = []
    for horizon in horizons:
        base, back = retention(activity, day=today, horizon=horizon)
        share = f"{back / base:.0%}" if base else "—"
        lines.append(f"D{horizon}: было {base}, вернулись {back} ({share})")
    return lines
