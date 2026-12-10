"""Оплата PRO звёздами Telegram: инвойс, идемпотентный чек, итоги для /stats.

Провайдер не нужен: для валюты XTR Telegram сам принимает оплату звёздами,
поэтому provider_token пустой, а сумма в prices — это число звёзд.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from .db import open_db
from .plans import PaymentKind

STARS = "XTR"

SCHEMA = """
CREATE TABLE IF NOT EXISTS payments (
    charge_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    stars INTEGER NOT NULL,
    days INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    refunded_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id, created_at DESC);
"""


@dataclass(frozen=True)
class Receipt:
    charge_id: str
    user_id: int
    stars: int
    days: int
    created_at: str


def pro_payload(user_id: int, days: int) -> str:
    return f"pro:{user_id}:{days}"


def team_payload(user_id: int, team_id: int, days: int) -> str:
    """Счёт на команду (R6.6): платит участник, PRO получает команда."""
    return f"tpro:{user_id}:{team_id}:{days}"


def parse_team_payload(payload: str) -> tuple[int, int, int] | None:
    """`tpro:user:team:days` → (user_id, team_id, days); не наш формат — None."""
    head, _, rest = payload.partition(":")
    if head != PaymentKind.TPRO or not rest:
        return None
    raw_user, _, rest = rest.partition(":")
    raw_team, _, raw_days = rest.partition(":")
    if not raw_days or ":" in raw_days:
        return None
    try:
        user_id = int(raw_user)
        team_id = int(raw_team)
        days = int(raw_days)
    except ValueError:
        return None
    if user_id <= 0 or team_id <= 0 or days <= 0:
        return None
    return user_id, team_id, days


def parse_payload(payload: str) -> tuple[int, int] | None:
    """Возвращает (user_id, days) или None, если payload не наш."""
    head, _, rest = payload.partition(":")
    if head != PaymentKind.PRO or not rest:
        return None
    raw_user, _, raw_days = rest.partition(":")
    if not raw_days or ":" in raw_days:
        return None
    try:
        user_id = int(raw_user)
        days = int(raw_days)
    except ValueError:
        return None
    if user_id <= 0 or days <= 0:
        return None
    return user_id, days


if TYPE_CHECKING:
    from .config import Settings
    from .quota import QuotaStore


def pack_payload(user_id: int, count: int) -> str:
    return f"pack:{user_id}:{count}"


def parse_any_payload(payload: str) -> tuple[str, int, int] | None:
    """Разбор любого нашего payload: ('pro'|'pack', user_id, количество).

    pro — количество дней, pack — количество генераций.
    """
    head, _, rest = payload.partition(":")
    if head not in (PaymentKind.PRO, PaymentKind.PACK) or not rest:
        return None
    raw_user, _, raw_count = rest.partition(":")
    if not raw_count or ":" in raw_count:
        return None
    try:
        user_id = int(raw_user)
        count = int(raw_count)
    except ValueError:
        return None
    if user_id <= 0 or count <= 0:
        return None
    return head, user_id, count


def price_for(settings: Settings, quota: QuotaStore, user_id: int) -> int:
    """Цена PRO для пользователя: когорта эксперимента, но не выше зафиксированной.

    R6.5: новые пользователи распределяются по когортам A/B с разной ценой;
    тот, кто уже платил, никогда не видит повышения — действует минимум.
    """
    cohort_price = (
        settings.pro_stars if quota.cohort(user_id) == "A" else settings.pro_stars_b
    )
    locked = quota.price_lock(user_id)
    if locked is not None:
        return min(locked, cohort_price)
    return cohort_price


class Payments:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def record(
        self,
        charge_id: str,
        user_id: int,
        stars: int,
        days: int,
        *,
        now: datetime | None = None,
    ) -> bool:
        """Сохраняет чек. False означает, что такой charge_id уже был."""
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO payments (charge_id, user_id, stars, days, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (charge_id, user_id, stars, days, moment),
            )
            return cursor.rowcount == 1

    def find(self, charge_id: str) -> Receipt | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT charge_id, user_id, stars, days, created_at FROM payments "
                "WHERE charge_id = ?",
                (charge_id,),
            ).fetchone()
        if row is None:
            return None
        return Receipt(
            charge_id=str(row["charge_id"]),
            user_id=int(row["user_id"]),
            stars=int(row["stars"]),
            days=int(row["days"]),
            created_at=str(row["created_at"]),
        )

    def is_refunded(self, charge_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT refunded_at FROM payments WHERE charge_id = ?", (charge_id,)
            ).fetchone()
        return row is not None and row["refunded_at"] is not None

    def mark_refunded(self, charge_id: str, *, now: datetime | None = None) -> bool:
        """Отмечает возврат. False — чека нет или он уже возвращён (двойной возврат)."""
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE payments SET refunded_at = ? WHERE charge_id = ? AND refunded_at IS NULL",
                (moment, charge_id),
            )
            return cursor.rowcount == 1

    def by_user(self) -> dict[int, tuple[int, int]]:
        """Сумма звёзд и число платежей по каждому пользователю."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, SUM(stars) AS stars, COUNT(*) AS n "
                "FROM payments GROUP BY user_id"
            ).fetchall()
        return {int(row["user_id"]): (int(row["stars"]), int(row["n"])) for row in rows}

    def stars_total(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COALESCE(SUM(stars), 0) AS n FROM payments").fetchone()
        return int(row["n"])

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM payments").fetchone()
        return int(row["n"])

    def forget(self, user_id: int) -> None:
        """Стирает историю платежей пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM payments WHERE user_id = ?", (user_id,))

    def last(self, user_id: int) -> Receipt | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM payments WHERE user_id = ? ORDER BY created_at DESC, rowid DESC "
                "LIMIT 1",
                (user_id,),
            ).fetchone()
        if row is None:
            return None
        return Receipt(
            charge_id=str(row["charge_id"]),
            user_id=int(row["user_id"]),
            stars=int(row["stars"]),
            days=int(row["days"]),
            created_at=str(row["created_at"]),
        )

    def paying_users(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(DISTINCT user_id) AS n FROM payments"
            ).fetchone()
        return int(row["n"])

    def for_user(self, user_id: int) -> list[Receipt]:
        """Все чеки пользователя, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM payments WHERE user_id = ? "
                "ORDER BY created_at DESC, rowid DESC",
                (user_id,),
            ).fetchall()
        return [
            Receipt(
                charge_id=str(row["charge_id"]),
                user_id=int(row["user_id"]),
                stars=int(row["stars"]),
                days=int(row["days"]),
                created_at=str(row["created_at"]),
            )
            for row in rows
        ]

    def recent(self, limit: int = 5) -> list[Receipt]:
        """Последние чеки, новые сверху — для админ-панели."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM payments ORDER BY created_at DESC, rowid DESC LIMIT ?",
                (max(0, limit),),
            ).fetchall()
        return [
            Receipt(
                charge_id=str(row["charge_id"]),
                user_id=int(row["user_id"]),
                stars=int(row["stars"]),
                days=int(row["days"]),
                created_at=str(row["created_at"]),
            )
            for row in rows
        ]
