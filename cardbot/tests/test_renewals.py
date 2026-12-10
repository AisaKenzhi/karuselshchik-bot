"""R6.1: напоминания о продлении — за 3 дня, раз в сутки, отказ не отбирает дни."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from cardbot.nudges import Nudges
from cardbot.quota import QuotaStore

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def test_due_within_three_days(tmp_path):
    nudges = Nudges(tmp_path / "n.db")
    until = NOW + timedelta(days=2)
    assert nudges.renewal_due(1, until, now=NOW)


def test_not_due_far_future(tmp_path):
    nudges = Nudges(tmp_path / "n.db")
    until = NOW + timedelta(days=10)
    assert not nudges.renewal_due(1, until, now=NOW)


def test_not_due_after_expiry(tmp_path):
    nudges = Nudges(tmp_path / "n.db")
    until = NOW - timedelta(hours=1)
    assert not nudges.renewal_due(1, until, now=NOW)


def test_once_per_day(tmp_path):
    nudges = Nudges(tmp_path / "n.db")
    until = NOW + timedelta(days=2)
    nudges.mark_renewal(1, now=NOW)
    assert not nudges.renewal_due(1, until, now=NOW + timedelta(hours=12))
    assert nudges.renewal_due(1, until, now=NOW + timedelta(days=1, hours=1))


def test_optout_stops_reminders(tmp_path):
    nudges = Nudges(tmp_path / "n.db")
    until = NOW + timedelta(days=2)
    nudges.optout_renewal(1)
    assert not nudges.renewal_due(1, until, now=NOW)


def test_optout_keeps_paid_days(tmp_path):
    """Отказ от напоминаний — не отказ от PRO: срок в квотах нетронут."""
    quota = QuotaStore(tmp_path / "q.db")
    nudges = Nudges(tmp_path / "n.db")
    until = quota.extend_pro(1, 30)
    nudges.optout_renewal(1)
    assert quota.plan(1) == "pro"
    assert quota.plan_until(1) == until
