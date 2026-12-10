"""Удержание D1/D7/D30: расчёт по дням активности и экран админки."""

from __future__ import annotations

from datetime import UTC, date, datetime

from cardbot import admin
from cardbot.bot import admin_screen
from cardbot.cohorts import report, retention
from cardbot.config import Settings
from cardbot.quota import QuotaStore
from cardbot.service import App


def test_retention_counts_returners():
    activity = {
        1: {"2026-01-01", "2026-01-02"},
        2: {"2026-01-01"},
        3: {"2026-01-01", "2026-01-08"},
        4: {"2026-01-02"},
    }
    assert retention(activity, day=date(2026, 1, 2), horizon=1) == (3, 1)
    assert retention(activity, day=date(2026, 1, 8), horizon=7) == (3, 1)
    assert retention(activity, day=date(2026, 1, 2), horizon=30) == (0, 0)


def test_report_handles_empty_base():
    lines = report({}, day=date(2026, 1, 10))
    assert lines == [
        "D1: было 0, вернулись 0 (—)",
        "D7: было 0, вернулись 0 (—)",
        "D30: было 0, вернулись 0 (—)",
    ]


def test_report_shares_percentages():
    activity = {
        1: {"2026-01-09", "2026-01-10"},
        2: {"2026-01-09", "2026-01-10"},
        3: {"2026-01-09"},
        4: {"2026-01-10"},
    }
    lines = report(activity, day=date(2026, 1, 10), horizons=(1,))
    assert lines == ["D1: было 3, вернулись 2 (67%)"]


def test_quota_activity_reads_usage_rows(tmp_path):
    quota = QuotaStore(tmp_path / "db.sqlite3")
    quota.consume(5, now=datetime(2026, 1, 9, 12, tzinfo=UTC))
    quota.consume(5, now=datetime(2026, 1, 10, 12, tzinfo=UTC))
    quota.consume(6, now=datetime(2026, 1, 10, 12, tzinfo=UTC))
    activity = quota.activity("2026-01-01")
    assert activity == {5: {"2026-01-09", "2026-01-10"}, 6: {"2026-01-10"}}
    assert quota.activity("2026-01-10") == {5: {"2026-01-10"}, 6: {"2026-01-10"}}


def test_admin_retention_screen_and_dispatch(tmp_path):
    app = App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", admin_ids="1")
    )
    screen = admin.retention(app, today=date(2026, 1, 10))
    assert "📉 Удержание" in screen.text
    assert "D1:" in screen.text and "D30:" in screen.text
    dispatch, note = admin_screen(app, ["adm", "retention"])
    assert note is None
    assert "Удержание" in dispatch.text
