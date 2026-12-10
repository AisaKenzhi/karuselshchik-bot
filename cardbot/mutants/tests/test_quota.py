from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from cardbot.quota import PRO, QuotaStore, utc_day


@pytest.fixture
def store(tmp_path):
    return QuotaStore(tmp_path / "q.sqlite3", free_limit=5, pro_limit=200)


NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


def test_free_limit_is_five_then_refused(store):
    allowed = [store.consume(1, NOW).allowed for _ in range(5)]
    assert allowed == [True] * 5
    sixth = store.consume(1, NOW)
    assert sixth.allowed is False
    assert sixth.remaining == 0
    assert sixth.used == 5


def test_counter_resets_next_day(store):
    for _ in range(5):
        store.consume(1, NOW)
    tomorrow = NOW + timedelta(days=1)
    fresh = store.consume(1, tomorrow)
    assert fresh.allowed is True
    assert fresh.used == 1
    assert fresh.day == utc_day(tomorrow)


def test_peek_does_not_spend(store):
    store.consume(7, NOW)
    before = store.peek(7, NOW)
    after = store.peek(7, NOW)
    assert before.used == after.used == 1


def test_pro_plan_has_higher_limit(store):
    store.set_plan(42, PRO)
    quota = store.consume(42, NOW)
    assert quota.plan == "pro"
    assert quota.limit == 200
    assert quota.allowed is True


def test_expired_pro_falls_back_to_free(store):
    store.set_plan(5, PRO, until=datetime.now(UTC) - timedelta(days=1))
    assert store.plan(5) == "free"
    assert store.peek(5, NOW).limit == 5


def test_active_pro_stays(store):
    store.set_plan(6, PRO, until=datetime.now(UTC) + timedelta(days=30))
    assert store.plan(6) == "pro"


def test_invalid_plan_is_rejected(store):
    with pytest.raises(ValueError):
        store.set_plan(1, "platinum")


def test_users_are_isolated(store):
    store.consume(1, NOW)
    store.consume(1, NOW)
    assert store.peek(2, NOW).used == 0
    assert store.peek(1, NOW).used == 2


def test_utc_boundary_uses_date_not_time():
    late = datetime(2026, 11, 29, 23, 59, 59, tzinfo=UTC)
    early = datetime(2026, 11, 30, 0, 0, 1, tzinfo=UTC)
    assert utc_day(late) != utc_day(early)
