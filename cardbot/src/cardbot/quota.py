"""Freemium-квоты: N действий в сутки бесплатно, PRO — без ограничений по факту."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .db import ClosingConnection

FREE = "free"
PRO = "pro"
PLANS = (FREE, PRO)
_USER_IDS = "SELECT user_id FROM users UNION SELECT user_id FROM usage"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    plan TEXT NOT NULL DEFAULT 'free',
    plan_until TEXT
);
CREATE TABLE IF NOT EXISTS usage (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    used INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
"""


@dataclass(frozen=True)
class Quota:
    allowed: bool
    used: int
    limit: int
    plan: str
    day: str

    @property
    def remaining(self) -> int:
        return max(0, self.limit - self.used)


def utc_day(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


class QuotaStore:
    def __init__(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.path, timeout=10, isolation_level=None, factory=ClosingConnection
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def plan_counts(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def plan(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def set_plan(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def forget(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))

    def activity(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def plan_until(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def extend_pro(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def limit_for(self, plan: str) -> int:
        return self.pro_limit if plan == PRO else self.free_limit

    def users_total(self) -> int:
        conn = self._connect()
        try:
            row = conn.execute(f"SELECT COUNT(*) AS n FROM ({_USER_IDS})").fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def users_page(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
        """Страница пользователей для админ-панели: (user_id, тариф).

        Список объединяет users и usage: человек, который просто пользовался
        ботом, тоже должен быть виден админу.
        """
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT ids.user_id AS user_id, COALESCE(u.plan, ?) AS plan "
                f"FROM ({_USER_IDS}) AS ids LEFT JOIN users AS u ON u.user_id = ids.user_id "
                "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def first_day(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def usage_totals(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def reset_today(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def used_today(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def peek(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def consume(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки."""
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
            used = int(row["used"]) if row else 0
            if used >= limit:
                conn.execute("COMMIT")
                return Quota(False, used, limit, plan, day)
            conn.execute(
                "INSERT INTO usage (user_id, day, used) VALUES (?, ?, 1) "
                "ON CONFLICT(user_id, day) DO UPDATE SET used = used + 1",
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
