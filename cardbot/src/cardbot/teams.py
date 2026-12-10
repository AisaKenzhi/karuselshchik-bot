"""B2B-режим (R6.6): команды с общим счётом PRO, своими лимитами и составом.

Команда — рабочее пространство нескольких пользователей: владелец покупает
PRO на команду, и все участники работают в пределах общего дневного лимита,
а не своих личных квот. Приглашение — ссылка с токеном `/start team_<token>`.
У пользователя одна активная команда: именно её лимит и бренд действуют
на новые карусели.
"""

from __future__ import annotations

import secrets
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .db import open_db
from .quota import utc_day

DEFAULT_TEAM_LIMIT = 100
MAX_TEAM_NAME = 64
ROLES = ("owner", "member")

SCHEMA = """
CREATE TABLE IF NOT EXISTS teams (
    team_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    owner_id INTEGER NOT NULL,
    created TEXT NOT NULL,
    pro_until TEXT,
    day_limit INTEGER
);
CREATE TABLE IF NOT EXISTS team_members (
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    role TEXT NOT NULL DEFAULT 'member',
    added TEXT NOT NULL,
    PRIMARY KEY (team_id, user_id)
);
CREATE TABLE IF NOT EXISTS team_invites (
    token TEXT PRIMARY KEY,
    team_id INTEGER NOT NULL,
    created TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS team_usage (
    team_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    used INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (team_id, day)
);
CREATE TABLE IF NOT EXISTS team_active (
    user_id INTEGER PRIMARY KEY,
    team_id INTEGER NOT NULL
);
"""


@dataclass(frozen=True)
class Team:
    team_id: int
    name: str
    owner_id: int
    created: str
    pro_until: datetime | None
    day_limit: int


@dataclass(frozen=True)
class TeamUsage:
    allowed: bool
    used: int
    limit: int
    day: str

    @property
    def remaining(self) -> int:
        return max(0, self.limit - self.used)


def _now_text() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _check_name(name: str) -> str:
    cleaned = " ".join((name or "").split())
    if not cleaned:
        raise ValueError("название команды пустое")
    if len(cleaned) > MAX_TEAM_NAME:
        raise ValueError(f"название длиннее {MAX_TEAM_NAME} символов")
    return cleaned


class TeamStore:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def _row_to_team(self, row: sqlite3.Row) -> Team:
        until = None
        if row["pro_until"]:
            try:
                until = datetime.fromisoformat(str(row["pro_until"]))
            except ValueError:
                until = None
        limit = int(row["day_limit"]) if row["day_limit"] else DEFAULT_TEAM_LIMIT
        return Team(
            team_id=int(row["team_id"]),
            name=str(row["name"]),
            owner_id=int(row["owner_id"]),
            created=str(row["created"]),
            pro_until=until,
            day_limit=limit,
        )

    # --- состав и жизненный цикл --------------------------------------

    def create(self, owner_id: int, name: str) -> int:
        cleaned = _check_name(name)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO teams (name, owner_id, created) VALUES (?, ?, ?)",
                (cleaned, owner_id, _now_text()),
            )
            team_id = int(cursor.lastrowid)
            conn.execute(
                "INSERT INTO team_members (team_id, user_id, role, added) VALUES (?, ?, ?, ?)",
                (team_id, owner_id, "owner", _now_text()),
            )
        return team_id

    def get(self, team_id: int) -> Team | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM teams WHERE team_id = ?", (team_id,)
            ).fetchone()
        return self._row_to_team(row) if row else None

    def rename(self, team_id: int, name: str) -> None:
        cleaned = _check_name(name)
        with self._connect() as conn:
            conn.execute("UPDATE teams SET name = ? WHERE team_id = ?", (cleaned, team_id))

    def teams_of(self, user_id: int) -> list[Team]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT t.* FROM teams t JOIN team_members m ON m.team_id = t.team_id"
                " WHERE m.user_id = ? ORDER BY t.team_id",
                (user_id,),
            ).fetchall()
        return [self._row_to_team(row) for row in rows]

    def members(self, team_id: int) -> list[tuple[int, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, role FROM team_members WHERE team_id = ? ORDER BY added",
                (team_id,),
            ).fetchall()
        return [(int(row["user_id"]), str(row["role"])) for row in rows]

    def role_of(self, team_id: int, user_id: int) -> str | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT role FROM team_members WHERE team_id = ? AND user_id = ?",
                (team_id, user_id),
            ).fetchone()
        return str(row["role"]) if row else None

    def add_member(self, team_id: int, user_id: int, role: str = "member") -> None:
        if role not in ROLES:
            raise ValueError(f"неизвестная роль: {role}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO team_members (team_id, user_id, role, added) VALUES (?, ?, ?, ?)"
                " ON CONFLICT(team_id, user_id) DO NOTHING",
                (team_id, user_id, role, _now_text()),
            )

    def remove_member(self, team_id: int, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM team_members WHERE team_id = ? AND user_id = ?",
                (team_id, user_id),
            )
            conn.execute(
                "DELETE FROM team_active WHERE user_id = ? AND team_id = ?",
                (user_id, team_id),
            )
            return cursor.rowcount > 0

    def leave(self, team_id: int, user_id: int) -> None:
        """Участник выходит сам. Владелец не может бросить команду с людьми."""
        role = self.role_of(team_id, user_id)
        if role is None:
            raise ValueError("вас нет в этой команде")
        if role == "owner" and len(self.members(team_id)) > 1:
            raise ValueError("владелец не может выйти, пока в команде есть участники")
        self.remove_member(team_id, user_id)

    def delete(self, team_id: int) -> None:
        with self._connect() as conn:
            for table in ("teams", "team_members", "team_invites", "team_usage"):
                conn.execute(f"DELETE FROM {table} WHERE team_id = ?", (team_id,))  # noqa: S608 — статические имена таблиц
            conn.execute("DELETE FROM team_active WHERE team_id = ?", (team_id,))

    def forget_user(self, user_id: int) -> None:
        """GDPR: команды без других участников стираются, с людьми — переживают уход."""
        for team in self.teams_of(user_id):
            others = [uid for uid, _ in self.members(team.team_id) if uid != user_id]
            if team.owner_id == user_id and not others:
                self.delete(team.team_id)
            else:
                self.remove_member(team.team_id, user_id)
        with self._connect() as conn:
            conn.execute("DELETE FROM team_active WHERE user_id = ?", (user_id,))

    # --- приглашения ---------------------------------------------------

    def invite_token(self, team_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT token FROM team_invites WHERE team_id = ?", (team_id,)
            ).fetchone()
            if row:
                return str(row["token"])
            token = secrets.token_urlsafe(12)
            conn.execute(
                "INSERT INTO team_invites (token, team_id, created) VALUES (?, ?, ?)",
                (token, team_id, _now_text()),
            )
        return token

    def reset_invite(self, team_id: int) -> str:
        """Новая ссылка, старая перестаёт работать — если та ушла не тем людям."""
        with self._connect() as conn:
            conn.execute("DELETE FROM team_invites WHERE team_id = ?", (team_id,))
        return self.invite_token(team_id)

    def join(self, token: str, user_id: int) -> int | None:
        """Вход по ссылке-приглашению. None — токен неизвестен."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT team_id FROM team_invites WHERE token = ?", (token,)
            ).fetchone()
        if row is None:
            return None
        team_id = int(row["team_id"])
        if self.get(team_id) is None:
            return None
        self.add_member(team_id, user_id)
        return team_id

    # --- активная команда пользователя ---------------------------------

    def set_active(self, user_id: int, team_id: int | None) -> None:
        with self._connect() as conn:
            if team_id is None:
                conn.execute("DELETE FROM team_active WHERE user_id = ?", (user_id,))
                return
            if self.role_of(team_id, user_id) is None:
                raise ValueError("вы не участник этой команды")
            conn.execute(
                "INSERT INTO team_active (user_id, team_id) VALUES (?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET team_id = excluded.team_id",
                (user_id, team_id),
            )

    def active_team(self, user_id: int) -> Team | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT team_id FROM team_active WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return None
        team = self.get(int(row["team_id"]))
        if team is None or self.role_of(team.team_id, user_id) is None:
            with self._connect() as conn:
                conn.execute("DELETE FROM team_active WHERE user_id = ?", (user_id,))
            return None
        return team

    # --- счёт на команду: PRO и общий лимит ----------------------------

    def extend_pro(
        self, team_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает командный PRO от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        team = self.get(team_id)
        if team is None:
            raise ValueError(f"команда {team_id} не найдена")
        base = moment
        if team.pro_until is not None and team.pro_until > moment:
            base = team.pro_until
        until = base + timedelta(days=days)
        with self._connect() as conn:
            conn.execute(
                "UPDATE teams SET pro_until = ? WHERE team_id = ?",
                (until.isoformat(), team_id),
            )
        return until

    def is_pro(self, team_id: int, now: datetime | None = None) -> bool:
        team = self.get(team_id)
        if team is None or team.pro_until is None:
            return False
        return team.pro_until > (now or datetime.now(UTC))

    def set_limit(self, team_id: int, limit: int) -> None:
        """Свой дневной лимит команды: от одного короткого до тысячи."""
        if not 1 <= limit <= 1000:
            raise ValueError("лимит команды — от 1 до 1000")
        with self._connect() as conn:
            conn.execute(
                "UPDATE teams SET day_limit = ? WHERE team_id = ?", (limit, team_id)
            )

    def used_today(self, team_id: int, now: datetime | None = None) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM team_usage WHERE team_id = ? AND day = ?",
                (team_id, utc_day(now)),
            ).fetchone()
        return int(row["used"]) if row else 0

    def peek_usage(self, team_id: int, now: datetime | None = None) -> TeamUsage:
        team = self.get(team_id)
        limit = team.day_limit if team else DEFAULT_TEAM_LIMIT
        used = self.used_today(team_id, now)
        return TeamUsage(used < limit, used, limit, utc_day(now))

    def consume_usage(self, team_id: int, now: datetime | None = None) -> TeamUsage:
        """Атомарно списывает одно действие из общего командного лимита."""
        day = utc_day(now)
        team = self.get(team_id)
        if team is None:
            raise ValueError(f"команда {team_id} не найдена")
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT used FROM team_usage WHERE team_id = ? AND day = ?",
                (team_id, day),
            ).fetchone()
            used = int(row["used"]) if row else 0
            allowed = used < team.day_limit
            if allowed:
                conn.execute(
                    "INSERT INTO team_usage (team_id, day, used) VALUES (?, ?, 1)"
                    " ON CONFLICT(team_id, day) DO UPDATE SET used = used + 1",
                    (team_id, day),
                )
                used += 1
            conn.commit()
        finally:
            conn.close()
        return TeamUsage(allowed, used, team.day_limit, day)

    def usage_rows(self, team_id: int) -> list[tuple[str, int]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM team_usage WHERE team_id = ? ORDER BY day DESC",
                (team_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]


def invite_payload(token: str) -> str:
    return f"team_{token}"


def parse_invite_payload(arg: str) -> str | None:
    """`/start team_<token>` → token; всё остальное — None."""
    if not arg.startswith("team_"):
        return None
    token = arg[5:].strip()
    return token or None

