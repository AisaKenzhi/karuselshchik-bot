from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

import pytest

from cardbot.metrics import (
    CAROUSEL,
    ERROR,
    MATERIAL,
    RENDERED,
    START,
    THEME,
    Metrics,
    format_stats,
    funnel_report,
    today,
)

NOW = datetime(2026, 11, 30, 12, tzinfo=UTC)


@pytest.fixture
def metrics(tmp_path):
    return Metrics(tmp_path / "m.sqlite3")


def test_bump_counts_and_returns_total(metrics):
    assert metrics.bump(CAROUSEL) == 1
    assert metrics.bump(CAROUSEL) == 2
    assert metrics.bump(CAROUSEL, 3) == 5
    assert metrics.value(CAROUSEL) == 5


def test_value_of_unknown_counter_is_zero(metrics):
    assert metrics.value("nothing") == 0


def test_snapshot_lists_all_counters_sorted(metrics):
    metrics.bump(CAROUSEL)
    metrics.bump(ERROR)

    assert metrics.snapshot() == {CAROUSEL: 1, ERROR: 1}


def test_counters_survive_a_new_instance(tmp_path):
    path = tmp_path / "m.sqlite3"
    Metrics(path).bump(CAROUSEL)
    Metrics(path).bump(CAROUSEL)

    assert Metrics(path).value(CAROUSEL) == 2


def test_bump_day_keeps_days_apart(metrics):
    metrics.bump_day(MATERIAL, day="2026-11-29")
    metrics.bump_day(MATERIAL, day="2026-11-29")
    metrics.bump_day(MATERIAL, day="2026-11-30")

    assert metrics.daily("2026-11-29") == {MATERIAL: 2}
    assert metrics.daily("2026-11-30") == {MATERIAL: 1}


def test_daily_range_returns_recent_days_newest_first(metrics):
    metrics.bump_day(THEME, day="2026-11-28")
    metrics.bump_day(THEME, day="2026-11-30")

    report = metrics.daily_range(3, now=NOW)

    assert [day for day, _ in report] == ["2026-11-30", "2026-11-29", "2026-11-28"]
    assert report[0][1] == {THEME: 1}
    assert report[1][1] == {}
    assert report[2][1] == {THEME: 1}


def test_closes_every_connection(metrics):
    """Соединения из ClosingConnection не должны висеть открытыми.

    Если бы они текли, sqlite упёрся бы в лимит файловых дескрипторов;
    здесь проверяем, что после сотни записей база читается без блокировок.
    """
    for _ in range(100):
        metrics.bump(CAROUSEL)

    with sqlite3.connect(metrics.path) as conn:
        assert conn.execute("SELECT value FROM counters").fetchone() == (100,)


def test_today_uses_utc():
    assert today(NOW) == "2026-11-30"


def test_funnel_report_shows_share_from_previous_step():
    counts = {START: 100, MATERIAL: 50, THEME: 25, RENDERED: 10}

    lines = funnel_report(counts)

    assert lines[0] == "Зашли в бота: 100"
    assert lines[1] == "Прислали материал: 50 · 50%"
    assert lines[3] == "Получили карусель: 10 · 40%"


def test_funnel_report_survives_zero_first_step():
    lines = funnel_report({})

    assert lines[0] == "Зашли в бота: 0"
    assert lines[1] == "Прислали материал: 0"


def test_format_stats_prints_core_numbers():
    text = format_stats({CAROUSEL: 7, ERROR: 2}, payments=3, pro=4, free=5)

    assert "Карусели: 7" in text
    assert "Ошибки: 2" in text
    assert "Оплат: 3" in text
    assert "PRO: 4, бесплатных: 5" in text
    assert "CTA" not in text


def test_format_stats_adds_cta_split_when_present():
    stats = {"ab_render_A": 10, "ab_taken_A": 2, "ab_render_B": 4}

    text = format_stats(stats, payments=0, pro=0, free=0)

    assert "CTA A: показан 10, забрали 2 (20 %)" in text
    assert "CTA B: показан 4, забрали 0" in text
