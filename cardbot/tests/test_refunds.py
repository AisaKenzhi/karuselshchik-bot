"""R6.3: возврат звёздами — строго один раз на чек."""

from __future__ import annotations

from cardbot.migrations import upgrade
from cardbot.payments import Payments


def make_payments(tmp_path) -> Payments:
    path = tmp_path / "pay.db"
    upgrade(path)
    return Payments(path)


def test_double_refund_rejected(tmp_path):
    payments = make_payments(tmp_path)
    payments.record("ch1", 1, 100, 30)
    assert payments.mark_refunded("ch1")
    assert payments.is_refunded("ch1")
    # второй возврат на тот же чек — отклонён
    assert not payments.mark_refunded("ch1")


def test_refund_unknown_charge(tmp_path):
    payments = make_payments(tmp_path)
    assert not payments.mark_refunded("no-such-charge")


def test_find_receipt(tmp_path):
    payments = make_payments(tmp_path)
    payments.record("ch2", 7, 150, 30)
    receipt = payments.find("ch2")
    assert receipt is not None
    assert receipt.user_id == 7 and receipt.stars == 150
    assert payments.find("missing") is None


def test_fresh_db_has_refund_column(tmp_path):
    """Новая база создаётся сразу с refunded_at."""
    payments = make_payments(tmp_path)
    payments.record("ch3", 2, 100, 30)
    assert not payments.is_refunded("ch3")
