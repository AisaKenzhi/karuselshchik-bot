"""Реферальные коды: приглашение друга даёт PRO обоим, код одноразовый.

Код живёт в sqlite рядом с квотами. Активировать можно ровно один раз и не свой:
повторная активация возвращает None, поэтому гонка двух получателей безопасна —
побеждает тот, чей UPDATE затронул строку.
"""

from __future__ import annotations

import secrets
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .db import open_db

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CODE_LEN = 6

SCHEMA = """
CREATE TABLE IF NOT EXISTS referral_codes (
    code TEXT PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    days INTEGER NOT NULL,
    used_by INTEGER,
    used_at TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_referral_owner ON referral_codes(owner_id, used_at);
CREATE TABLE IF NOT EXISTS referral_bonus (
    owner_id INTEGER PRIMARY KEY,
    invites INTEGER NOT NULL,
    granted_at TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class Code:
    code: str
    owner_id: int
    days: int
    used_by: int | None
    used_at: str | None
    created_at: str

    @property
    def used(self) -> bool:
        return self.used_by is not None


def _row_to_code(row: sqlite3.Row) -> Code:
    return Code(
        code=str(row["code"]),
        owner_id=int(row["owner_id"]),
        days=int(row["days"]),
        used_by=None if row["used_by"] is None else int(row["used_by"]),
        used_at=None if row["used_at"] is None else str(row["used_at"]),
        created_at=str(row["created_at"]),
    )


class Referrals:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def ensure_code(
        self, owner_id: int, days: int, *, now: datetime | None = None
    ) -> Code:
        """Свободный код пользователя или новый, если свободных нет."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM referral_codes WHERE owner_id = ? AND used_by IS NULL "
                "ORDER BY created_at LIMIT 1",
                (owner_id,),
            ).fetchone()
            if row is not None:
                return _row_to_code(row)
            moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
            for _ in range(20):
                code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LEN))
                try:
                    conn.execute(
                        "INSERT INTO referral_codes (code, owner_id, days, created_at) "
                        "VALUES (?, ?, ?, ?)",
                        (code, owner_id, days, moment),
                    )
                except sqlite3.IntegrityError:
                    continue
                row = conn.execute(
                    "SELECT * FROM referral_codes WHERE code = ?", (code,)
                ).fetchone()
                return _row_to_code(row)
        raise RuntimeError("не удалось сгенерировать свободный код")

    def activate(
        self, code: str, user_id: int, *, now: datetime | None = None
    ) -> Code | None:
        """Активирует чужой свободный код. None — код не найден, свой или занят."""
        normalized = code.strip().upper()
        if not normalized:
            return None
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE referral_codes SET used_by = ?, used_at = ? "
                "WHERE code = ? AND used_by IS NULL AND owner_id != ?",
                (user_id, moment, normalized, user_id),
            )
            if cursor.rowcount != 1:
                return None
            row = conn.execute(
                "SELECT * FROM referral_codes WHERE code = ?", (normalized,)
            ).fetchone()
        return _row_to_code(row)

    def invited(self, owner_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM referral_codes "
                "WHERE owner_id = ? AND used_by IS NOT NULL",
                (owner_id,),
            ).fetchone()
        return int(row["n"])

    def activated_ids(self, owner_id: int) -> list[int]:
        """Кто активировал коды этого пользователя."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT used_by FROM referral_codes "
                "WHERE owner_id = ? AND used_by IS NOT NULL",
                (owner_id,),
            ).fetchall()
        return [int(row["used_by"]) for row in rows]

    def inviter_of(self, user_id: int) -> int | None:
        """Чей код активировал пользователь; None — он пришёл сам."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT owner_id FROM referral_codes WHERE used_by = ? "
                "ORDER BY used_at DESC LIMIT 1",
                (user_id,),
            ).fetchone()
        return int(row["owner_id"]) if row else None

    def top(self, limit: int = 10) -> list[tuple[int, int]]:
        """Лидерборд: владелец и сколько его кодов активировали."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT owner_id, COUNT(*) AS n FROM referral_codes "
                "WHERE used_by IS NOT NULL GROUP BY owner_id "
                "ORDER BY n DESC, owner_id ASC LIMIT ?",
                (max(1, limit),),
            ).fetchall()
        return [(int(row["owner_id"]), int(row["n"])) for row in rows]

    def bonus(self, owner_id: int) -> str | None:
        """Когда выдан бонус за приглашения; None — ещё не выдавали."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT granted_at FROM referral_bonus WHERE owner_id = ?",
                (owner_id,),
            ).fetchone()
        return str(row["granted_at"]) if row else None

    def mark_bonus(
        self, owner_id: int, invites: int, *, now: datetime | None = None
    ) -> bool:
        """Записывает бонус ровно один раз на аккаунт; True — записали сейчас."""
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO referral_bonus(owner_id, invites, granted_at) "
                "VALUES (?, ?, ?)",
                (owner_id, max(0, invites), moment),
            )
            return cursor.rowcount == 1

    def stats(self) -> tuple[int, int]:
        """Всего выданных кодов и сколько из них активировали."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS total, "
                "COALESCE(SUM(CASE WHEN used_by IS NOT NULL THEN 1 ELSE 0 END), 0) AS used "
                "FROM referral_codes"
            ).fetchone()
        return int(row["total"]), int(row["used"])

    def forget(self, user_id: int) -> None:
        """Убирает и выданные коды, и активации этого пользователя."""
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM referral_codes WHERE owner_id = ? OR used_by = ?",
                (user_id, user_id),
            )
