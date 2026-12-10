"""R6.6: счёт на команду — TeamQuota переключает лимиты на общий счёт."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from cardbot.plans import Plan
from cardbot.quota import QuotaStore
from cardbot.teams import TeamStore
from cardbot.workspace import TeamQuota


def _stack(tmp_path, free_limit=2, pro_limit=10):
    base = QuotaStore(tmp_path / "bot.db", free_limit=free_limit, pro_limit=pro_limit)
    teams = TeamStore(tmp_path / "bot.db")
    return base, teams, TeamQuota(
        tmp_path / "bot.db", teams, free_limit=free_limit, pro_limit=pro_limit
    )


def test_personal_quota_without_team(tmp_path):
    base, teams, quota = _stack(tmp_path)
    assert quota.peek(1).plan == Plan.FREE
    assert quota.consume(1).used == 1
    assert base.used_today(1) == 1


def test_pro_team_switches_to_shared_pool(tmp_path):
    base, teams, quota = _stack(tmp_path)
    team_id = teams.create(1, "Команда")
    teams.extend_pro(team_id, 30)
    teams.set_active(1, team_id)
    teams.set_limit(team_id, 3)

    peeked = quota.peek(1)
    assert peeked.plan == Plan.PRO
    assert peeked.limit == 3  # лимит команды, а не личный PRO-лимит
    quota.consume(1)
    assert base.used_today(1) == 0  # личный счётчик не тратится
    assert teams.used_today(team_id) == 1


def test_member_without_invite_gets_nothing(tmp_path):
    base, teams, quota = _stack(tmp_path)
    team_id = teams.create(1, "Команда")
    teams.extend_pro(team_id, 30)

    assert quota.plan(2) == Plan.FREE  # посторонний не в команде
    token = teams.invite_token(team_id)
    teams.join(token, 2)
    teams.set_active(2, team_id)
    assert quota.plan(2) == Plan.PRO


def test_inactive_or_expired_team_falls_back(tmp_path):
    base, teams, quota = _stack(tmp_path)
    team_id = teams.create(1, "Команда")
    past = datetime.now(UTC) - timedelta(days=40)
    teams.extend_pro(team_id, 30, now=past)  # срок уже вышел
    teams.set_active(1, team_id)

    assert quota.plan(1) == Plan.FREE
    assert quota.pro_team(1) is None
    # команда есть, но не активна — личная квота
    teams.extend_pro(team_id, 30)
    teams.set_active(1, None)
    assert quota.plan(1) == Plan.FREE


def test_plan_until_is_max_of_personal_and_team(tmp_path):
    base, teams, quota = _stack(tmp_path)
    team_id = teams.create(1, "Команда")
    teams.extend_pro(team_id, 60)
    teams.set_active(1, team_id)
    personal = base.extend_pro(1, 5)

    until = quota.plan_until(1)
    assert until > personal + timedelta(days=30)


def test_team_pool_shared_between_members(tmp_path):
    base, teams, quota = _stack(tmp_path)
    team_id = teams.create(1, "Команда")
    teams.extend_pro(team_id, 30)
    teams.set_limit(team_id, 2)
    token = teams.invite_token(team_id)
    teams.join(token, 2)
    teams.set_active(1, team_id)
    teams.set_active(2, team_id)

    assert quota.consume(1).allowed is True
    assert quota.consume(2).allowed is True
    assert quota.consume(1).allowed is False  # общий лимит исчерпан обоими
