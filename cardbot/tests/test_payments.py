from __future__ import annotations

from datetime import UTC, datetime, timedelta

from cardbot.payments import (
    STARS,
    Payments,
    parse_payload,
    parse_team_payload,
    pro_payload,
    team_payload,
)
from cardbot.quota import PRO, QuotaStore
from cardbot.referral import Referrals


def _store(tmp_path) -> tuple[QuotaStore, Payments]:
    db = tmp_path / "bot.db"
    return QuotaStore(db, free_limit=5, pro_limit=200), Payments(db)


def test_payload_round_trip_and_rejects_garbage():
    assert parse_payload(pro_payload(42, 30)) == (42, 30)
    for bad in ["", "pro", "pro:42", "pro:x:y", "pro:0:30", "pro:42:0", "ref:42:30"]:
        assert parse_payload(bad) is None


def test_payment_is_idempotent(tmp_path):
    _quota, payments = _store(tmp_path)
    assert payments.record("charge-1", 42, 100, 30) is True
    assert payments.record("charge-1", 42, 100, 30) is False
    assert payments.count() == 1
    assert payments.stars_total() == 100
    assert payments.last(42).days == 30  # type: ignore[union-attr]
    assert payments.last(7) is None


def test_stars_currency_is_xtr():
    assert STARS == "XTR"


def test_team_payload_round_trip_and_rejects_garbage():
    assert parse_team_payload(team_payload(7, 12, 30)) == (7, 12, 30)
    for bad in [
        "",
        "tpro",
        "tpro:7",
        "tpro:7:12",
        "tpro:x:12:30",
        "tpro:7:x:30",
        "tpro:7:12:x",
        "tpro:0:12:30",
        "tpro:7:0:30",
        "tpro:7:12:0",
        "pro:7:30",
        "tpro:7:12:30:extra",
    ]:
        assert parse_team_payload(bad) is None


def test_extend_pro_starts_from_now_and_stacks(tmp_path):
    quota, _payments = _store(tmp_path)
    now = datetime(2026, 11, 29, 12, tzinfo=UTC)
    until = quota.extend_pro(7, 30, now=now)
    assert until == now + timedelta(days=30)
    assert quota.plan(7) == PRO
    again = quota.extend_pro(7, 7, now=now + timedelta(days=1))
    assert again == until + timedelta(days=7)


def test_expired_pro_does_not_add_to_stale_until(tmp_path):
    quota, _payments = _store(tmp_path)
    past = datetime(2026, 1, 1, tzinfo=UTC)
    quota.set_plan(9, PRO, until=past + timedelta(days=5))
    until = quota.extend_pro(9, 10, now=past + timedelta(days=365))
    assert until == past + timedelta(days=375)


def test_extend_rejects_non_positive(tmp_path):
    quota, _payments = _store(tmp_path)
    try:
        quota.extend_pro(1, 0)
    except ValueError as exc:
        assert "положительным" in str(exc)
    else:
        raise AssertionError("ожидалась ошибка")


def test_referral_code_activates_once_and_rewards_owner(tmp_path):
    refs = Referrals(tmp_path / "bot.db")
    code = refs.ensure_code(1, 7)
    assert refs.ensure_code(1, 7).code == code.code

    used = refs.activate(code.code.lower(), 2)
    assert used is not None and used.used_by == 2
    assert refs.activate(code.code, 3) is None
    assert refs.activate(code.code, 1) is None
    assert refs.invited(1) == 1


def test_referral_owner_cannot_use_own_code(tmp_path):
    refs = Referrals(tmp_path / "bot.db")
    code = refs.ensure_code(5, 7)
    assert refs.activate(code.code, 5) is None
    assert refs.invited(5) == 0


def test_referral_gives_new_code_after_use(tmp_path):
    refs = Referrals(tmp_path / "bot.db")
    first = refs.ensure_code(1, 7)
    refs.activate(first.code, 2)
    second = refs.ensure_code(1, 7)
    assert second.code != first.code
    assert not second.used


def test_double_refund_rejected(tmp_path):
    """Мутант 170: mark_refunded атомарен — повторный возврат отклоняется,
    rowcount-защита от гонки работает."""
    from cardbot.payments import Payments

    payments = Payments(tmp_path / "p.sqlite3")
    payments.record(charge_id="ch1", user_id=7, stars=100, days=30)
    assert payments.mark_refunded("ch1") is True, "первый возврат проходит"
    assert payments.mark_refunded("ch1") is False, "второй возврат отклонён — иначе двойная выплата"
    assert payments.mark_refunded("несуществующий") is False
