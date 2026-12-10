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


# --- R10.10: тесты, убивающие выживших мутантов ---

def test_extend_pro_stacks_from_current_end(tmp_path):
    """Мутант 174: продление активного PRO отсчитывается от текущего конца,
    а не от «сейчас» — иначе продление сжигает оплаченные дни."""
    from datetime import UTC, datetime, timedelta

    from cardbot.quota import PRO, QuotaStore

    store = QuotaStore(tmp_path / "q.sqlite3", free_limit=5, pro_limit=100)
    moment = datetime.now(UTC)
    current_end = moment + timedelta(days=10)
    store.set_plan(7, PRO, until=current_end)
    until = store.extend_pro(7, 5, now=moment)
    assert until == current_end + timedelta(days=5), (
        f"продление должно идти от {current_end}, а не от {moment}"
    )


def test_usage_days_ignores_days_outside_window(tmp_path):
    """Мутант 419: сумма использований берётся только внутри окна дней."""
    from datetime import UTC, datetime, timedelta

    from cardbot.quota import QuotaStore

    store = QuotaStore(tmp_path / "q.sqlite3", free_limit=50, pro_limit=100)
    moment = datetime.now(UTC)
    # сегодня — 2 действия, 10 дней назад — ещё 3 (вне недельного окна)
    store.consume(7)
    store.consume(7)
    old_day = (moment - timedelta(days=10)).date().isoformat()
    with store._connect() as conn:
        conn.execute(
            "INSERT INTO usage (user_id, day, used) VALUES (?, ?, ?)", (7, old_day, 3)
        )
    week = store.week_usage(7, days=7, now=moment)
    assert week == 2, f"в окне 7 дней должно быть 2 действия, не 5: получено {week}"


def test_peek_boundary_at_exact_limit(tmp_path):
    """Мутант 437: used < limit — граничное значение. На лимите отказ,
    за одно действие до него — разрешение."""
    from cardbot.quota import QuotaStore

    store = QuotaStore(tmp_path / "q.sqlite3", free_limit=3, pro_limit=100)
    for _ in range(2):
        store.consume(7)
    assert store.peek(7).allowed is True, "2 из 3 — ещё можно"
    store.consume(7)
    assert store.peek(7).allowed is False, "3 из 3 — лимит исчерпан, отказ"
