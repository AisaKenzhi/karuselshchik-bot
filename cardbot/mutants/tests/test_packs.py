"""R6.2: пакет генераций — тратится при исчерпании лимита, не сгорает."""

from __future__ import annotations

from cardbot.payments import pack_payload, parse_any_payload
from cardbot.quota import QuotaStore


def test_credits_spent_after_limit(tmp_path):
    quota = QuotaStore(tmp_path / "q.db", free_limit=1, pro_limit=5)
    quota.add_credits(1, 2)
    # первый — по дневному лимиту
    assert quota.consume(1).allowed
    # лимит исчерпан — идёт кредит пакета
    assert quota.consume(1).allowed
    assert quota.credits(1) == 1
    assert quota.consume(1).allowed
    assert quota.credits(1) == 0
    # всё кончилось — отказ
    assert not quota.consume(1).allowed


def test_credits_survive_across_days(tmp_path):
    """Пакет не обнуляется на следующий день — в этом его смысл."""
    from datetime import UTC, datetime, timedelta

    quota = QuotaStore(tmp_path / "q.db", free_limit=1, pro_limit=5)
    quota.add_credits(1, 5)
    day1 = datetime(2026, 12, 1, 10, tzinfo=UTC)
    day2 = day1 + timedelta(days=1)
    assert quota.consume(1, now=day1).allowed  # лимит
    assert quota.consume(1, now=day1).allowed  # кредит: лимит исчерпан
    assert quota.credits(1) == 4
    # на следующий день кредиты на месте
    assert quota.credits(1) == 4
    assert quota.consume(1, now=day2).allowed  # свежий лимит
    assert quota.credits(1) == 4  # кредит не тронут: лимит сначала


def test_add_credits_accumulates(tmp_path):
    quota = QuotaStore(tmp_path / "q.db")
    assert quota.add_credits(1, 20) == 20
    assert quota.add_credits(1, 20) == 40


def test_forget_wipes_credits(tmp_path):
    quota = QuotaStore(tmp_path / "q.db")
    quota.add_credits(1, 20)
    quota.forget(1)
    assert quota.credits(1) == 0


def test_pack_payload_roundtrip():
    assert parse_any_payload(pack_payload(42, 20)) == ("pack", 42, 20)
    assert parse_any_payload("pro:7:30") == ("pro", 7, 30)
    assert parse_any_payload("pack:0:20") is None
    assert parse_any_payload("pack:5:0") is None
    assert parse_any_payload("weird") is None
