"""Воронка: дневные счётчики, конверсии и экран в админ-панели."""

from __future__ import annotations

from datetime import UTC, datetime

from cardbot import admin
from cardbot.bot import admin_screen
from cardbot.config import Settings
from cardbot.metrics import (
    FUNNEL_STEPS,
    MATERIAL,
    RENDERED,
    START,
    THEME,
    Metrics,
    funnel_report,
    today,
)
from cardbot.service import App


def _app(tmp_path) -> App:
    return App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", admin_ids="1")
    )


def test_daily_counters_are_separate_days(tmp_path):
    metrics = Metrics(tmp_path / "db.sqlite3")
    metrics.bump_day(START)
    metrics.bump_day(START)
    metrics.bump_day(START, day="2026-01-01")
    assert metrics.daily() == {START: 2}
    assert metrics.daily("2026-01-01") == {START: 1}
    assert metrics.daily("2026-01-02") == {}


def test_daily_range_returns_seven_days_newest_first(tmp_path):
    metrics = Metrics(tmp_path / "db.sqlite3")
    metrics.bump_day(MATERIAL, day="2026-01-05")
    rows = metrics.daily_range(7, now=datetime(2026, 1, 6, 12, tzinfo=UTC))
    assert [day for day, _counts in rows] == [
        "2026-01-06",
        "2026-01-05",
        "2026-01-04",
        "2026-01-03",
        "2026-01-02",
        "2026-01-01",
        "2025-12-31",
    ]
    assert rows[1][1] == {MATERIAL: 1}


def test_funnel_report_shows_steps_and_conversions():
    counts = {START: 100, MATERIAL: 40, THEME: 30, RENDERED: 12}
    lines = funnel_report(counts)
    assert len(lines) == len(FUNNEL_STEPS)
    assert lines[0] == "Зашли в бота: 100"
    assert lines[1] == "Прислали материал: 40 · 40%"
    assert lines[2] == "Выбрали шаблон: 30 · 75%"
    assert lines[3] == "Получили карусель: 12 · 40%"


def test_funnel_report_handles_empty_day():
    lines = funnel_report({})
    assert all(line.endswith(": 0") for line in lines)


def test_admin_funnel_screen_shows_today_and_week(tmp_path):
    app = _app(tmp_path)
    app.metrics.bump_day(START)
    app.metrics.bump_day(MATERIAL)
    screen = admin.funnel(app)
    assert "📈 Воронка" in screen.text
    assert f"{today()[5:]}" in screen.text
    assert any("adm:funnel" in button.data for row in screen.rows for button in row)


def test_admin_funnel_screen_says_when_empty(tmp_path):
    app = _app(tmp_path)
    assert "Пока пусто" in admin.funnel(app).text


def test_admin_dispatch_knows_funnel(tmp_path):
    app = _app(tmp_path)
    screen, note = admin_screen(app, ["adm", "funnel"])
    assert note is None
    assert "Воронка" in screen.text
