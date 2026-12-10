"""R6.6: рабочее пространство пользователя — личный счёт или счёт команды.

TeamQuota — тот же QuotaStore, но с учётом активной команды: если она есть
и у неё действует командный PRO, план считается PRO, а действия списываются
из общего командного лимита (team_usage), личная дневная квота не тратится.
Хендлеры ничего не знают о командах — интерфейс не изменился.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .plans import Plan
from .quota import Quota, QuotaStore, utc_day
from .teams import Team, TeamStore


class TeamQuota(QuotaStore):
    """Квоты с учётом активной команды поверх обычного хранилища."""

    def __init__(
        self,
        path: Path | str,
        teams: TeamStore,
        *,
        free_limit: int = 5,
        pro_limit: int = 200,
    ) -> None:
        super().__init__(path, free_limit=free_limit, pro_limit=pro_limit)
        self.teams = teams

    def pro_team(self, user_id: int) -> Team | None:
        """Активная команда с действующим командным PRO, либо None."""
        team = self.teams.active_team(user_id)
        if team is not None and self.teams.is_pro(team.team_id):
            return team
        return None

    def plan(self, user_id: int) -> str:
        if self.pro_team(user_id) is not None:
            return Plan.PRO
        return super().plan(user_id)

    def plan_until(self, user_id: int) -> datetime | None:
        personal = super().plan_until(user_id)
        team = self.pro_team(user_id)
        team_until = team.pro_until if team else None
        moments = [m for m in (personal, team_until) if m is not None]
        return max(moments) if moments else None

    def peek(self, user_id: int, now: datetime | None = None) -> Quota:
        team = self.pro_team(user_id)
        if team is None:
            return super().peek(user_id, now)
        usage = self.teams.peek_usage(team.team_id, now)
        return Quota(usage.allowed, usage.used, usage.limit, Plan.PRO, utc_day(now))

    def consume(self, user_id: int, now: datetime | None = None) -> Quota:
        team = self.pro_team(user_id)
        if team is None:
            return super().consume(user_id, now)
        usage = self.teams.consume_usage(team.team_id, now)
        return Quota(usage.allowed, usage.used, usage.limit, Plan.PRO, utc_day(now))


def brand_owner(teams: TeamStore, user_id: int) -> tuple[str, int]:
    """Чей бренд рисовать на карусели: активной команды, если она есть.

    Работа в командном пространстве — это работа под именем команды, поэтому
    командный кит важнее личного; без активной команды — личный бренд.
    """
    team = teams.active_team(user_id)
    if team is not None:
        return ("team", team.team_id)
    return ("user", user_id)
