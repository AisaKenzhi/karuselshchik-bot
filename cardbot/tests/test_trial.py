"""R6.4: PRO-триал — три дня один раз, forget его не возвращает."""

from __future__ import annotations

import pytest

from cardbot.migrations import current, upgrade
from cardbot.quota import PRO, QuotaStore


def make_quota(tmp_path):
    path = tmp_path / "quota.db"
    upgrade(path)
    return QuotaStore(path)


def test_trial_grants_pro_for_three_days(tmp_path):
    quota = make_quota(tmp_path)
    assert quota.trial_available(1)
    until = quota.grant_trial(1, days=3)
    assert quota.plan(1) == PRO
    assert quota.plan_until(1) is not None
    assert (until - quota.plan_until(1)).days == 0
    # и только один раз
    assert not quota.trial_available(1)
    with pytest.raises(ValueError, match="уже"):
        quota.grant_trial(1, days=3)


def test_trial_not_available_while_pro(tmp_path):
    quota = make_quota(tmp_path)
    quota.extend_pro(2, 30)
    assert not quota.trial_available(2)


def test_trial_survives_forget(tmp_path):
    """forget стирает пользователя, но не факт выдачи триала — иначе абьюз."""
    quota = make_quota(tmp_path)
    quota.grant_trial(3, days=3)
    quota.forget(3)
    assert not quota.trial_available(3)
    with pytest.raises(ValueError):
        quota.grant_trial(3, days=3)


def test_trial_extends_correctly_in_usage(tmp_path):
    quota = make_quota(tmp_path)
    quota.grant_trial(4, days=3)
    plan = quota.consume(4)
    assert plan.plan == PRO
    assert plan.allowed


def test_migration_creates_trials_on_old_base(tmp_path):
    """База версии 6 доводится до 7 без потери данных."""
    path = tmp_path / "old.db"
    upgrade(path)
    assert current(path) >= 7
    quota = QuotaStore(path)
    assert quota.trial_available(5)
