from __future__ import annotations

from datetime import UTC, datetime

from cardbot.referral import CODE_LEN, Referrals


def _refs(tmp_path) -> Referrals:
    return Referrals(tmp_path / "bot.db")


def test_ensure_code_is_stable_while_unused(tmp_path):
    refs = _refs(tmp_path)

    first = refs.ensure_code(10, 7)
    second = refs.ensure_code(10, 7)

    assert first.code == second.code
    assert len(first.code) == CODE_LEN
    assert first.owner_id == 10
    assert first.days == 7
    assert first.used is False


def test_free_code_keeps_days_of_first_request(tmp_path):
    refs = _refs(tmp_path)

    code = refs.ensure_code(10, 7)
    again = refs.ensure_code(10, 30)

    assert again.code == code.code
    assert again.days == 7


def test_activate_marks_code_used_once(tmp_path):
    refs = _refs(tmp_path)
    code = refs.ensure_code(10, 7)
    now = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)

    activated = refs.activate(code.code, 20, now=now)

    assert activated is not None
    assert activated.used_by == 20
    assert activated.used is True
    assert activated.used_at == now.isoformat(timespec="seconds")
    assert refs.activate(code.code, 30) is None


def test_activate_accepts_lowercase_and_padded_code(tmp_path):
    refs = _refs(tmp_path)
    code = refs.ensure_code(10, 7)

    activated = refs.activate(f"  {code.code.lower()}\n", 20)

    assert activated is not None
    assert activated.code == code.code


def test_activate_rejects_empty_and_unknown_codes(tmp_path):
    refs = _refs(tmp_path)

    assert refs.activate("", 20) is None
    assert refs.activate("   ", 20) is None
    assert refs.activate("ZZZZZZ", 20) is None
    assert refs.stats() == (0, 0)


def test_codes_of_two_owners_are_independent(tmp_path):
    refs = _refs(tmp_path)

    alice = refs.ensure_code(10, 7)
    bob = refs.ensure_code(20, 7)

    assert alice.code != bob.code
    assert refs.activate(alice.code, 20) is not None
    assert refs.activate(bob.code, 10) is not None


def test_used_code_is_replaced_by_fresh_one(tmp_path):
    refs = _refs(tmp_path)
    old = refs.ensure_code(10, 7)
    refs.activate(old.code, 20)

    new = refs.ensure_code(10, 7)

    assert new.code != old.code
    assert new.used is False


def test_invited_and_stats_count_only_activations(tmp_path):
    refs = _refs(tmp_path)
    one = refs.ensure_code(10, 7)
    refs.ensure_code(30, 7)

    assert refs.invited(10) == 0
    assert refs.stats() == (2, 0)

    refs.activate(one.code, 20)
    two = refs.ensure_code(10, 7)
    refs.activate(two.code, 21)

    assert refs.invited(10) == 2
    assert refs.invited(30) == 0
    assert refs.stats() == (3, 2)


def test_forget_drops_owned_and_activated_codes(tmp_path):
    refs = _refs(tmp_path)
    owned = refs.ensure_code(10, 7)
    other = refs.ensure_code(20, 7)
    refs.activate(other.code, 10)
    assert refs.stats() == (2, 1)

    refs.forget(10)

    assert refs.stats() == (0, 0)
    assert refs.activate(owned.code, 30) is None
    assert refs.activate(other.code, 30) is None
    assert refs.ensure_code(20, 7).code != other.code
