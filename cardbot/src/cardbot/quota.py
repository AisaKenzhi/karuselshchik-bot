"""Freemium-квоты: N действий в сутки бесплатно, PRO — без ограничений по факту."""

from __future__ import annotations

from .plans import Plan

import sqlite3
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from .db import open_db

FREE = Plan.FREE
PRO = Plan.PRO
PLANS = (FREE, PRO)
_USER_IDS = "SELECT user_id FROM users UNION SELECT user_id FROM usage"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    plan TEXT NOT NULL DEFAULT 'free',
    plan_until TEXT,
    username TEXT,
    first_seen TEXT,
    cohort TEXT,
    price_lock INTEGER
);
CREATE TABLE IF NOT EXISTS usage (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    used INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
CREATE TABLE IF NOT EXISTS bans (
    user_id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    reason TEXT
);
CREATE TABLE IF NOT EXISTS trials (
    user_id INTEGER PRIMARY KEY,
    granted_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pack_credits (
    user_id INTEGER PRIMARY KEY,
    credits INTEGER NOT NULL DEFAULT 0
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


DAY_FORMATS = ("%d.%m.%Y", "%Y-%m-%d", "%d.%m.%y")


def _parse_day(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


class QuotaStore:
    def __init__(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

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
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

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

    def trial_available(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def grant_trial(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def limit_for(self, plan: str) -> int:
        return self.pro_limit if plan == PRO else self.free_limit

    def users_total(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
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
            join_from = (
                f"FROM ({_USER_IDS}) AS ids LEFT JOIN users AS u ON u.user_id = ids.user_id "
            )  # noqa: S608 — статический фрагмент, параметры через ?
            rows = conn.execute(
                "SELECT ids.user_id AS user_id, COALESCE(u.plan, ?) AS plan "
                + join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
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

    def touch(
        self, user_id: int, username: str | None, now: datetime | None = None
    ) -> None:
        """Запоминает ник и день первого появления — по ним ищет админка.

        Дата ставится один раз и потом не перезаписывается; ник обновляется
        при каждом апдейте, потому что человек может его сменить.
        """
        moment = now or datetime.now(UTC)
        day = moment.date().isoformat()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, username, first_seen)"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def username(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def first_seen(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def ban(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def unban(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            return cursor.rowcount > 0

    def is_banned(self, user_id: int) -> bool:
        return self.ban_reason(user_id) is not None

    def ban_reason(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def banned_ids(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def grant_until(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def recipients(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def search(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage) AS ids"
            " LEFT JOIN users AS u ON u.user_id = ids.user_id"
        )
        day = _parse_day(text)
        if text.isdigit():
            where = "ids.user_id = ? OR CAST(ids.user_id AS TEXT) LIKE ?"
            params: tuple[object, ...] = (int(text), f"{text}%")
        elif day is not None:
            where, params = "u.first_seen = ?", (day,)
        else:
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            where, params = "u.username LIKE ? ESCAPE '\\' COLLATE NOCASE", (f"%{escaped}%",)
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT ids.user_id AS user_id, u.username AS username {source}"
                f" WHERE {where} ORDER BY ids.user_id LIMIT ?",
                (*params, max(1, limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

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

    def week_usage(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def usage_rows(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def peek(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def cohort(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["cohort"]:
            return str(row["cohort"])
        assigned = "A" if user_id % 2 == 0 else "B"
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET cohort = ? WHERE user_id = ? AND cohort IS NULL",
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def lock_price(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def price_lock(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def credits(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def add_credits(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def consume(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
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
                credit_row = conn.execute(
                    "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
                ).fetchone()
                balance = int(credit_row["credits"]) if credit_row else 0
                if balance > 0:
                    conn.execute(
                        "UPDATE pack_credits SET credits = credits - 1 WHERE user_id = ?",
                        (user_id,),
                    )
                    conn.execute("COMMIT")
                    return Quota(True, used, limit, plan, day)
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
