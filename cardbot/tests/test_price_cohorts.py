"""R6.5: ценовые эксперименты — когорта стабильна, цена платящего не растёт."""

from __future__ import annotations

from cardbot.payments import price_for
from cardbot.quota import QuotaStore


class FakeSettings:
    pro_stars = 100
    pro_stars_b = 150


def make(tmp_path):
    return QuotaStore(tmp_path / "q.db")


def test_cohort_deterministic_and_stable(tmp_path):
    quota = make(tmp_path)
    quota.extend_pro(2, 1)  # создаёт строку users
    quota.extend_pro(3, 1)
    assert quota.cohort(2) == "A"
    assert quota.cohort(3) == "B"
    # повторные вызовы — та же когорта
    assert quota.cohort(2) == "A"
    assert quota.cohort(3) == "B"


def test_price_by_cohort(tmp_path):
    quota = make(tmp_path)
    quota.extend_pro(2, 1)
    quota.extend_pro(3, 1)
    assert price_for(FakeSettings, quota, 2) == 100  # когорта A
    assert price_for(FakeSettings, quota, 3) == 150  # когорта B


def test_price_never_rises_for_payer(tmp_path):
    """Заплатив по 100, пользователь B никогда не увидит 150."""
    quota = make(tmp_path)
    quota.extend_pro(3, 1)  # нечётный → когорта B, цена 150
    assert price_for(FakeSettings, quota, 3) == 150
    quota.lock_price(3, 100)  # когда-то заплатил 100
    assert price_for(FakeSettings, quota, 3) == 100


def test_lock_keeps_minimum(tmp_path):
    quota = make(tmp_path)
    quota.extend_pro(1, 1)
    assert quota.lock_price(1, 100) == 100
    assert quota.lock_price(1, 150) == 100  # повышение не перезаписывает
    assert quota.lock_price(1, 80) == 80    # понижение — да, в пользу пользователя


def test_lock_without_user_is_safe(tmp_path):
    quota = make(tmp_path)
    assert quota.price_lock(999) is None
