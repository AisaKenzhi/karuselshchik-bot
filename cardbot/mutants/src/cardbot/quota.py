"""Freemium-квоты: N действий в сутки бесплатно, PRO — без ограничений по факту."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from .db import open_db

FREE = "free"
PRO = "pro"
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
from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute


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
mutants_x_utc_day__mutmut: MutantDict = {}  # type: ignore # mutmut generated


@_mutmut_mutated(mutants_x_utc_day__mutmut)
def utc_day(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_orig(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_1(now: datetime | None = None) -> str:
    moment = None
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_2(now: datetime | None = None) -> str:
    moment = now and datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_3(now: datetime | None = None) -> str:
    moment = now or datetime.now(None)
    if moment.tzinfo is not None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_4(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is None:
        moment = moment.astimezone(UTC)
    return moment.date().isoformat()


def x_utc_day__mutmut_5(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = None
    return moment.date().isoformat()


def x_utc_day__mutmut_6(now: datetime | None = None) -> str:
    moment = now or datetime.now(UTC)
    if moment.tzinfo is not None:
        moment = moment.astimezone(None)
    return moment.date().isoformat()

mutants_x_utc_day__mutmut['_mutmut_orig'] = x_utc_day__mutmut_orig # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_1'] = x_utc_day__mutmut_1 # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_2'] = x_utc_day__mutmut_2 # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_3'] = x_utc_day__mutmut_3 # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_4'] = x_utc_day__mutmut_4 # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_5'] = x_utc_day__mutmut_5 # type: ignore # mutmut generated
mutants_x_utc_day__mutmut['x_utc_day__mutmut_6'] = x_utc_day__mutmut_6 # type: ignore # mutmut generated


DAY_FORMATS = ("%d.%m.%Y", "%Y-%m-%d", "%d.%m.%y")
mutants_x__parse_day__mutmut: MutantDict = {}  # type: ignore # mutmut generated


@_mutmut_mutated(mutants_x__parse_day__mutmut)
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


def x__parse_day__mutmut_orig(text: str) -> str | None:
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


def x__parse_day__mutmut_1(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text or "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_2(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "XX.XX" not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_3(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_4(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "XX-XX" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_5(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_6(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = None
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_7(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(None, fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_8(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, None)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_9(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(fmt)
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_10(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, )
        except ValueError:
            continue
        return parsed.date().isoformat()
    return None


def x__parse_day__mutmut_11(text: str) -> str | None:
    """Понимает 30.11.2026, 2026-11-30 и 30.11.26 — иначе None."""
    if "." not in text and "-" not in text:
        return None
    for fmt in DAY_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            break
        return parsed.date().isoformat()
    return None

mutants_x__parse_day__mutmut['_mutmut_orig'] = x__parse_day__mutmut_orig # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_1'] = x__parse_day__mutmut_1 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_2'] = x__parse_day__mutmut_2 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_3'] = x__parse_day__mutmut_3 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_4'] = x__parse_day__mutmut_4 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_5'] = x__parse_day__mutmut_5 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_6'] = x__parse_day__mutmut_6 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_7'] = x__parse_day__mutmut_7 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_8'] = x__parse_day__mutmut_8 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_9'] = x__parse_day__mutmut_9 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_10'] = x__parse_day__mutmut_10 # type: ignore # mutmut generated
mutants_x__parse_day__mutmut['x__parse_day__mutmut_11'] = x__parse_day__mutmut_11 # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ_connect__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlimit_for__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁis_banned__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut: MutantDict = {}  # type: ignore # mutmut generated


class QuotaStore:
    @_mutmut_mutated(mutants_xǁQuotaStoreǁ__init____mutmut)
    def __init__(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_orig(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_1(self, path: Path | str, *, free_limit: int = 6, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_2(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 201) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_3(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = None
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_4(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(None)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_5(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = None
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_6(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = None
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_7(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=None, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_8(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=None)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_9(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_10(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, )
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_11(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=False, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_12(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=False)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
    def xǁQuotaStoreǁ__init____mutmut_13(self, path: Path | str, *, free_limit: int = 5, pro_limit: int = 200) -> None:
        self.path = Path(path)
        self.free_limit = free_limit
        self.pro_limit = pro_limit
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(None)

    @_mutmut_mutated(mutants_xǁQuotaStoreǁ_connect__mutmut)
    def _connect(self) -> sqlite3.Connection:
        return open_db(self.path)

    def xǁQuotaStoreǁ_connect__mutmut_orig(self) -> sqlite3.Connection:
        return open_db(self.path)

    def xǁQuotaStoreǁ_connect__mutmut_1(self) -> sqlite3.Connection:
        return open_db(None)

    @_mutmut_mutated(mutants_xǁQuotaStoreǁplan_counts__mutmut)
    def plan_counts(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_orig(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_1(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = None
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_2(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                None
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_3(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "XXSELECT plan, COUNT(*) AS n FROM users GROUP BY planXX"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_4(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "select plan, count(*) as n from users group by plan"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_5(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT PLAN, COUNT(*) AS N FROM USERS GROUP BY PLAN"
            ).fetchall()
        return {str(row["plan"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_6(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(None): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_7(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["XXplanXX"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_8(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["PLAN"]): int(row["n"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_9(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(None) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_10(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(row["XXnXX"]) for row in rows}

    def xǁQuotaStoreǁplan_counts__mutmut_11(self) -> dict[str, int]:
        """Сколько пользователей на каждом тарифе (для /stats)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan, COUNT(*) AS n FROM users GROUP BY plan"
            ).fetchall()
        return {str(row["plan"]): int(row["N"]) for row in rows}

    @_mutmut_mutated(mutants_xǁQuotaStoreǁplan__mutmut)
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

    def xǁQuotaStoreǁplan__mutmut_orig(self, user_id: int) -> str:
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

    def xǁQuotaStoreǁplan__mutmut_1(self, user_id: int) -> str:
        with self._connect() as conn:
            row = None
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

    def xǁQuotaStoreǁplan__mutmut_2(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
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

    def xǁQuotaStoreǁplan__mutmut_3(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", None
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

    def xǁQuotaStoreǁplan__mutmut_4(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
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

    def xǁQuotaStoreǁplan__mutmut_5(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", ).fetchone()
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

    def xǁQuotaStoreǁplan__mutmut_6(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT plan, plan_until FROM users WHERE user_id = ?XX", (user_id,)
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

    def xǁQuotaStoreǁplan__mutmut_7(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "select plan, plan_until from users where user_id = ?", (user_id,)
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

    def xǁQuotaStoreǁplan__mutmut_8(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT PLAN, PLAN_UNTIL FROM USERS WHERE USER_ID = ?", (user_id,)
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

    def xǁQuotaStoreǁplan__mutmut_9(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None:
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

    def xǁQuotaStoreǁplan__mutmut_10(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = None
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_11(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if (row["plan"] in PLANS) and False else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_12(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if (row["plan"] in PLANS) or True else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_13(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["XXplanXX"] if row["plan"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_14(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["PLAN"] if row["plan"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_15(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["XXplanXX"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_16(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["PLAN"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_17(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] not in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_18(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = None
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_19(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = row["XXplan_untilXX"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_20(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = row["PLAN_UNTIL"]
        if plan == PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_21(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = row["plan_until"]
        if plan == PRO or until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_22(self, user_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan, plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None:
            return FREE
        plan = row["plan"] if row["plan"] in PLANS else FREE
        until = row["plan_until"]
        if plan != PRO and until:
            try:
                deadline = datetime.fromisoformat(until)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_23(self, user_id: int) -> str:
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
                deadline = None
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_24(self, user_id: int) -> str:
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
                deadline = datetime.fromisoformat(None)
            except ValueError:
                return plan
            if datetime.now(UTC) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_25(self, user_id: int) -> str:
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
            if datetime.now(None) > deadline:
                return FREE
        return plan

    def xǁQuotaStoreǁplan__mutmut_26(self, user_id: int) -> str:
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
            if datetime.now(UTC) >= deadline:
                return FREE
        return plan

    @_mutmut_mutated(mutants_xǁQuotaStoreǁset_plan__mutmut)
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

    def xǁQuotaStoreǁset_plan__mutmut_orig(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_1(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_2(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(None)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_3(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                None,
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_4(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                None,
            )

    def xǁQuotaStoreǁset_plan__mutmut_5(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_6(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                )

    def xǁQuotaStoreǁset_plan__mutmut_7(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "XXINSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) XX"
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_8(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "insert into users (user_id, plan, plan_until) values (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_9(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO USERS (USER_ID, PLAN, PLAN_UNTIL) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_10(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "XXON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, XX"
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_11(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "on conflict(user_id) do update set plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_12(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(USER_ID) DO UPDATE SET PLAN = EXCLUDED.PLAN, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_13(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "XXplan_until = excluded.plan_untilXX",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_14(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "PLAN_UNTIL = EXCLUDED.PLAN_UNTIL",
                (user_id, plan, until.isoformat() if until else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_15(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if (until) and False else None),
            )

    def xǁQuotaStoreǁset_plan__mutmut_16(self, user_id: int, plan: str, until: datetime | None = None) -> None:
        if plan not in PLANS:
            raise ValueError(f"неизвестный тариф: {plan}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan, "
                "plan_until = excluded.plan_until",
                (user_id, plan, until.isoformat() if (until) or True else None),
            )

    @_mutmut_mutated(mutants_xǁQuotaStoreǁforget__mutmut)
    def forget(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_orig(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_1(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute(None, (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_2(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", None)
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_3(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute((user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_4(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", )
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_5(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("XXDELETE FROM usage WHERE user_id = ?XX", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_6(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("delete from usage where user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_7(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM USAGE WHERE USER_ID = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_8(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute(None, (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_9(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", None)
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_10(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute((user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_11(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", )
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_12(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("XXDELETE FROM users WHERE user_id = ?XX", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_13(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("delete from users where user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_14(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM USERS WHERE USER_ID = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_15(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute(None, (user_id,))

    def xǁQuotaStoreǁforget__mutmut_16(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", None)

    def xǁQuotaStoreǁforget__mutmut_17(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute((user_id,))

    def xǁQuotaStoreǁforget__mutmut_18(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM pack_credits WHERE user_id = ?", )

    def xǁQuotaStoreǁforget__mutmut_19(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("XXDELETE FROM pack_credits WHERE user_id = ?XX", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_20(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("delete from pack_credits where user_id = ?", (user_id,))

    def xǁQuotaStoreǁforget__mutmut_21(self, user_id: int) -> None:
        """Стирает тариф и расход этого пользователя."""
        with self._connect() as conn:
            conn.execute("DELETE FROM usage WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM PACK_CREDITS WHERE USER_ID = ?", (user_id,))

    @_mutmut_mutated(mutants_xǁQuotaStoreǁactivity__mutmut)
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

    def xǁQuotaStoreǁactivity__mutmut_orig(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_1(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = None
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_2(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                None, (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_3(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", None
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_4(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_5(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_6(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "XXSELECT user_id, day FROM usage WHERE day >= ?XX", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_7(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "select user_id, day from usage where day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_8(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT USER_ID, DAY FROM USAGE WHERE DAY >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_9(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = None
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_10(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(None)
        return activity

    def xǁQuotaStoreǁactivity__mutmut_11(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(None, set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_12(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), None).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_13(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_14(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), ).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_15(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(None), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_16(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["XXuser_idXX"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_17(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["USER_ID"]), set()).add(str(row["day"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_18(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(None))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_19(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["XXdayXX"]))
        return activity

    def xǁQuotaStoreǁactivity__mutmut_20(self, since: str) -> dict[int, set[str]]:
        """Кто в какие дни пользовался ботом; since — первая нужная дата (iso)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, day FROM usage WHERE day >= ?", (since,)
            ).fetchall()
        activity: dict[int, set[str]] = {}
        for row in rows:
            activity.setdefault(int(row["user_id"]), set()).add(str(row["DAY"]))
        return activity

    @_mutmut_mutated(mutants_xǁQuotaStoreǁplan_until__mutmut)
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

    def xǁQuotaStoreǁplan_until__mutmut_orig(self, user_id: int) -> datetime | None:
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

    def xǁQuotaStoreǁplan_until__mutmut_1(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = None
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_2(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_3(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", None
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_4(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_5(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_6(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT plan_until FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_7(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "select plan_until from users where user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_8(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT PLAN_UNTIL FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_9(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None and not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_10(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_11(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_12(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["XXplan_untilXX"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_13(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["PLAN_UNTIL"]:
            return None
        try:
            return datetime.fromisoformat(row["plan_until"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_14(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(None)
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_15(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["XXplan_untilXX"])
        except ValueError:
            return None

    def xǁQuotaStoreǁplan_until__mutmut_16(self, user_id: int) -> datetime | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT plan_until FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or not row["plan_until"]:
            return None
        try:
            return datetime.fromisoformat(row["PLAN_UNTIL"])
        except ValueError:
            return None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁextend_pro__mutmut)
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

    def xǁQuotaStoreǁextend_pro__mutmut_orig(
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

    def xǁQuotaStoreǁextend_pro__mutmut_1(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days < 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_2(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 1:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_3(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(None)
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_4(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = None
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_5(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now and datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_6(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(None)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_7(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = None
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_8(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(None)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_9(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = None
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_10(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment or self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_11(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None or current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_12(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is None and current > moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_13(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current >= moment and self.plan(user_id) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_14(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(None) == PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_15(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) != PRO:
            base = current
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_16(
        self, user_id: int, days: int, now: datetime | None = None
    ) -> datetime:
        """Продлевает PRO на days дней от текущего срока (или от сейчас)."""
        if days <= 0:
            raise ValueError(f"срок PRO должен быть положительным, получено {days}")
        moment = now or datetime.now(UTC)
        current = self.plan_until(user_id)
        base = moment
        if current is not None and current > moment and self.plan(user_id) == PRO:
            base = None
        until = base + timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_17(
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
        until = None
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_18(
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
        until = base - timedelta(days=days)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_19(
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
        until = base + timedelta(days=None)
        self.set_plan(user_id, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_20(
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
        self.set_plan(None, PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_21(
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
        self.set_plan(user_id, None, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_22(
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
        self.set_plan(user_id, PRO, until=None)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_23(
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
        self.set_plan(PRO, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_24(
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
        self.set_plan(user_id, until=until)
        return until

    def xǁQuotaStoreǁextend_pro__mutmut_25(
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
        self.set_plan(user_id, PRO, )
        return until

    @_mutmut_mutated(mutants_xǁQuotaStoreǁtrial_available__mutmut)
    def trial_available(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_orig(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_1(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(None) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_2(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) != PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_3(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return True
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_4(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = None
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_5(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_6(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", None
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_7(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_8(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_9(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT 1 FROM trials WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_10(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "select 1 from trials where user_id = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_11(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM TRIALS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        return row is None

    def xǁQuotaStoreǁtrial_available__mutmut_12(self, user_id: int) -> bool:
        """Триал доступен, если пользователь его никогда не брал и сейчас не PRO."""
        if self.plan(user_id) == PRO:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM trials WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row is not None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁgrant_trial__mutmut)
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

    def xǁQuotaStoreǁgrant_trial__mutmut_orig(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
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

    def xǁQuotaStoreǁgrant_trial__mutmut_1(self, user_id: int, days: int = 4, now: datetime | None = None) -> datetime:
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

    def xǁQuotaStoreǁgrant_trial__mutmut_2(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = None
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_3(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now and datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_4(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(None)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_5(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = None
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_6(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                None,
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_7(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                None,
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_8(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_9(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_10(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "XXINSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)XX",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_11(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "insert or ignore into trials (user_id, granted_at) values (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_12(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO TRIALS (USER_ID, GRANTED_AT) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_13(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec=None)),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_14(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="XXsecondsXX")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_15(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="SECONDS")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_16(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount == 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_17(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 2:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_18(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError(None)
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_19(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("XXтриал уже был выдан этому пользователюXX")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_20(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("ТРИАЛ УЖЕ БЫЛ ВЫДАН ЭТОМУ ПОЛЬЗОВАТЕЛЮ")
        return self.extend_pro(user_id, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_21(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(None, days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_22(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, None, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_23(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, now=None)

    def xǁQuotaStoreǁgrant_trial__mutmut_24(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(days, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_25(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, now=moment)

    def xǁQuotaStoreǁgrant_trial__mutmut_26(self, user_id: int, days: int = 3, now: datetime | None = None) -> datetime:
        """Выдаёт триал-PRO строго один раз; повторный вызов — исключение."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO trials (user_id, granted_at) VALUES (?, ?)",
                (user_id, moment.isoformat(timespec="seconds")),
            )
            if cursor.rowcount != 1:
                raise ValueError("триал уже был выдан этому пользователю")
        return self.extend_pro(user_id, days, )

    @_mutmut_mutated(mutants_xǁQuotaStoreǁlimit_for__mutmut)
    def limit_for(self, plan: str) -> int:
        return self.pro_limit if plan == PRO else self.free_limit

    def xǁQuotaStoreǁlimit_for__mutmut_orig(self, plan: str) -> int:
        return self.pro_limit if plan == PRO else self.free_limit

    def xǁQuotaStoreǁlimit_for__mutmut_1(self, plan: str) -> int:
        return self.pro_limit if (plan == PRO) and False else self.free_limit

    def xǁQuotaStoreǁlimit_for__mutmut_2(self, plan: str) -> int:
        return self.pro_limit if (plan == PRO) or True else self.free_limit

    def xǁQuotaStoreǁlimit_for__mutmut_3(self, plan: str) -> int:
        return self.pro_limit if plan != PRO else self.free_limit

    @_mutmut_mutated(mutants_xǁQuotaStoreǁusers_total__mutmut)
    def users_total(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_orig(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_1(self) -> int:
        conn = None
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_2(self) -> int:
        conn = self._connect()
        try:
            query = None  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_3(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = None
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_4(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(None).fetchone()
        finally:
            conn.close()
        return int(row["n"])

    def xǁQuotaStoreǁusers_total__mutmut_5(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(None)

    def xǁQuotaStoreǁusers_total__mutmut_6(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["XXnXX"])

    def xǁQuotaStoreǁusers_total__mutmut_7(self) -> int:
        conn = self._connect()
        try:
            query = f"SELECT COUNT(*) AS n FROM ({_USER_IDS})"  # noqa: S608 — _USER_IDS статический модульный SQL, ввод через ?
            row = conn.execute(query).fetchone()
        finally:
            conn.close()
        return int(row["N"])

    @_mutmut_mutated(mutants_xǁQuotaStoreǁusers_page__mutmut)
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

    def xǁQuotaStoreǁusers_page__mutmut_orig(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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

    def xǁQuotaStoreǁusers_page__mutmut_1(self, offset: int = 1, limit: int = 10) -> list[tuple[int, str]]:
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

    def xǁQuotaStoreǁusers_page__mutmut_2(self, offset: int = 0, limit: int = 11) -> list[tuple[int, str]]:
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

    def xǁQuotaStoreǁusers_page__mutmut_3(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
        """Страница пользователей для админ-панели: (user_id, тариф).

        Список объединяет users и usage: человек, который просто пользовался
        ботом, тоже должен быть виден админу.
        """
        conn = None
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

    def xǁQuotaStoreǁusers_page__mutmut_4(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
        """Страница пользователей для админ-панели: (user_id, тариф).

        Список объединяет users и usage: человек, который просто пользовался
        ботом, тоже должен быть виден админу.
        """
        conn = self._connect()
        try:
            join_from = None  # noqa: S608 — статический фрагмент, параметры через ?
            rows = conn.execute(
                "SELECT ids.user_id AS user_id, COALESCE(u.plan, ?) AS plan "
                + join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_5(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
        """Страница пользователей для админ-панели: (user_id, тариф).

        Список объединяет users и usage: человек, который просто пользовался
        ботом, тоже должен быть виден админу.
        """
        conn = self._connect()
        try:
            join_from = (
                f"FROM ({_USER_IDS}) AS ids LEFT JOIN users AS u ON u.user_id = ids.user_id "
            )  # noqa: S608 — статический фрагмент, параметры через ?
            rows = None
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_6(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                None,
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_7(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                None,
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_8(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_9(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_10(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                + join_from - "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_11(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                "SELECT ids.user_id AS user_id, COALESCE(u.plan, ?) AS plan " - join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_12(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                "XXSELECT ids.user_id AS user_id, COALESCE(u.plan, ?) AS plan XX"
                + join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_13(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                "select ids.user_id as user_id, coalesce(u.plan, ?) as plan "
                + join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_14(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                "SELECT IDS.USER_ID AS USER_ID, COALESCE(U.PLAN, ?) AS PLAN "
                + join_from
                + "ORDER BY ids.user_id LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_15(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                + "XXORDER BY ids.user_id LIMIT ? OFFSET ?XX",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_16(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                + "order by ids.user_id limit ? offset ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_17(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                + "ORDER BY IDS.USER_ID LIMIT ? OFFSET ?",
                (FREE, limit, max(0, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_18(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(None, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_19(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(0, None)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_20(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_21(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(0, )),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_22(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
                (FREE, limit, max(1, offset)),
            ).fetchall()
        finally:
            conn.close()
        return [(int(row["user_id"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_23(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(None), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_24(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(row["XXuser_idXX"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_25(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(row["USER_ID"]), str(row["plan"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_26(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(row["user_id"]), str(None)) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_27(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(row["user_id"]), str(row["XXplanXX"])) for row in rows]

    def xǁQuotaStoreǁusers_page__mutmut_28(self, offset: int = 0, limit: int = 10) -> list[tuple[int, str]]:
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
        return [(int(row["user_id"]), str(row["PLAN"])) for row in rows]

    @_mutmut_mutated(mutants_xǁQuotaStoreǁfirst_day__mutmut)
    def first_day(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_orig(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_1(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = None
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_2(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_3(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", None
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_4(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_5(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_6(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT MIN(day) AS day FROM usage WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_7(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "select min(day) as day from usage where user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_8(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(DAY) AS DAY FROM USAGE WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_9(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if (row and row["day"]) and False else None

    def xǁQuotaStoreǁfirst_day__mutmut_10(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if (row and row["day"]) or True else None

    def xǁQuotaStoreǁfirst_day__mutmut_11(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(None) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_12(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["XXdayXX"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_13(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["DAY"]) if row and row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_14(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row or row["day"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_15(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["XXdayXX"] else None

    def xǁQuotaStoreǁfirst_day__mutmut_16(self, user_id: int) -> str | None:
        """Первый день, когда пользователь что-то делал (по таблице usage)."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT MIN(day) AS day FROM usage WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["day"]) if row and row["DAY"] else None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁtouch__mutmut)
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

    def xǁQuotaStoreǁtouch__mutmut_orig(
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

    def xǁQuotaStoreǁtouch__mutmut_1(
        self, user_id: int, username: str | None, now: datetime | None = None
    ) -> None:
        """Запоминает ник и день первого появления — по ним ищет админка.

        Дата ставится один раз и потом не перезаписывается; ник обновляется
        при каждом апдейте, потому что человек может его сменить.
        """
        moment = None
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

    def xǁQuotaStoreǁtouch__mutmut_2(
        self, user_id: int, username: str | None, now: datetime | None = None
    ) -> None:
        """Запоминает ник и день первого появления — по ним ищет админка.

        Дата ставится один раз и потом не перезаписывается; ник обновляется
        при каждом апдейте, потому что человек может его сменить.
        """
        moment = now and datetime.now(UTC)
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

    def xǁQuotaStoreǁtouch__mutmut_3(
        self, user_id: int, username: str | None, now: datetime | None = None
    ) -> None:
        """Запоминает ник и день первого появления — по ним ищет админка.

        Дата ставится один раз и потом не перезаписывается; ник обновляется
        при каждом апдейте, потому что человек может его сменить.
        """
        moment = now or datetime.now(None)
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

    def xǁQuotaStoreǁtouch__mutmut_4(
        self, user_id: int, username: str | None, now: datetime | None = None
    ) -> None:
        """Запоминает ник и день первого появления — по ним ищет админка.

        Дата ставится один раз и потом не перезаписывается; ник обновляется
        при каждом апдейте, потому что человек может его сменить.
        """
        moment = now or datetime.now(UTC)
        day = None
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, username, first_seen)"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_5(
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
                None,
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_6(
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
                None,
            )

    def xǁQuotaStoreǁtouch__mutmut_7(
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
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_8(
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
                )

    def xǁQuotaStoreǁtouch__mutmut_9(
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
                "XXINSERT INTO users (user_id, plan, username, first_seen)XX"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_10(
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
                "insert into users (user_id, plan, username, first_seen)"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_11(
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
                "INSERT INTO USERS (USER_ID, PLAN, USERNAME, FIRST_SEEN)"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_12(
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
                "XX VALUES (?, ?, ?, ?)XX"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_13(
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
                " values (?, ?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_14(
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
                "XX ON CONFLICT(user_id) DO UPDATE SETXX"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_15(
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
                " on conflict(user_id) do update set"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_16(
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
                " ON CONFLICT(USER_ID) DO UPDATE SET"
                " username = excluded.username,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_17(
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
                "XX username = excluded.username,XX"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_18(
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
                " USERNAME = EXCLUDED.USERNAME,"
                " first_seen = COALESCE(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_19(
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
                "XX first_seen = COALESCE(users.first_seen, excluded.first_seen)XX",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_20(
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
                " first_seen = coalesce(users.first_seen, excluded.first_seen)",
                (user_id, FREE, username, day),
            )

    def xǁQuotaStoreǁtouch__mutmut_21(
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
                " FIRST_SEEN = COALESCE(USERS.FIRST_SEEN, EXCLUDED.FIRST_SEEN)",
                (user_id, FREE, username, day),
            )

    @_mutmut_mutated(mutants_xǁQuotaStoreǁusername__mutmut)
    def username(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_orig(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_1(self, user_id: int) -> str | None:
        conn = None
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_2(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = None
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_3(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_4(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", None
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_5(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_6(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_7(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "XXSELECT username FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_8(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "select username from users where user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_9(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT USERNAME FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_10(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if (row and row["username"]) and False else None

    def xǁQuotaStoreǁusername__mutmut_11(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if (row and row["username"]) or True else None

    def xǁQuotaStoreǁusername__mutmut_12(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(None) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_13(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["XXusernameXX"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_14(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["USERNAME"]) if row and row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_15(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row or row["username"] else None

    def xǁQuotaStoreǁusername__mutmut_16(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["XXusernameXX"] else None

    def xǁQuotaStoreǁusername__mutmut_17(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT username FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["username"]) if row and row["USERNAME"] else None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁfirst_seen__mutmut)
    def first_seen(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_orig(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_1(self, user_id: int) -> str | None:
        conn = None
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_2(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = None
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_3(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_4(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", None
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_5(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_6(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_7(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "XXSELECT first_seen FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_8(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "select first_seen from users where user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_9(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT FIRST_SEEN FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_10(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if (row and row["first_seen"]) and False else None

    def xǁQuotaStoreǁfirst_seen__mutmut_11(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if (row and row["first_seen"]) or True else None

    def xǁQuotaStoreǁfirst_seen__mutmut_12(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(None) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_13(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["XXfirst_seenXX"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_14(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["FIRST_SEEN"]) if row and row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_15(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row or row["first_seen"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_16(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["XXfirst_seenXX"] else None

    def xǁQuotaStoreǁfirst_seen__mutmut_17(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        return str(row["first_seen"]) if row and row["FIRST_SEEN"] else None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁban__mutmut)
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

    def xǁQuotaStoreǁban__mutmut_orig(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_1(self, user_id: int, reason: str = "XXXX", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_2(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = None
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_3(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now and datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_4(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(None)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_5(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                None,
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_6(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                None,
            )

    def xǁQuotaStoreǁban__mutmut_7(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_8(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                )

    def xǁQuotaStoreǁban__mutmut_9(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "XXINSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)XX"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_10(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "insert into bans (user_id, ts, reason) values (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_11(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO BANS (USER_ID, TS, REASON) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_12(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                "XX ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,XX"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_13(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " on conflict(user_id) do update set ts = excluded.ts,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_14(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(USER_ID) DO UPDATE SET TS = EXCLUDED.TS,"
                " reason = excluded.reason",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_15(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                "XX reason = excluded.reasonXX",
                (user_id, moment.isoformat(), reason),
            )

    def xǁQuotaStoreǁban__mutmut_16(self, user_id: int, reason: str = "", now: datetime | None = None) -> None:
        """Закрывает доступ: сообщения такого пользователя бот игнорирует."""
        moment = now or datetime.now(UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO bans (user_id, ts, reason) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET ts = excluded.ts,"
                " REASON = EXCLUDED.REASON",
                (user_id, moment.isoformat(), reason),
            )

    @_mutmut_mutated(mutants_xǁQuotaStoreǁunban__mutmut)
    def unban(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_orig(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_1(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = None
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_2(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(None, (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_3(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", None)
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_4(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute((user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_5(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", )
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_6(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("XXDELETE FROM bans WHERE user_id = ?XX", (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_7(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("delete from bans where user_id = ?", (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_8(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM BANS WHERE USER_ID = ?", (user_id,))
            return cursor.rowcount > 0

    def xǁQuotaStoreǁunban__mutmut_9(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            return cursor.rowcount >= 0

    def xǁQuotaStoreǁunban__mutmut_10(self, user_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            return cursor.rowcount > 1

    @_mutmut_mutated(mutants_xǁQuotaStoreǁis_banned__mutmut)
    def is_banned(self, user_id: int) -> bool:
        return self.ban_reason(user_id) is not None

    def xǁQuotaStoreǁis_banned__mutmut_orig(self, user_id: int) -> bool:
        return self.ban_reason(user_id) is not None

    def xǁQuotaStoreǁis_banned__mutmut_1(self, user_id: int) -> bool:
        return self.ban_reason(None) is not None

    def xǁQuotaStoreǁis_banned__mutmut_2(self, user_id: int) -> bool:
        return self.ban_reason(user_id) is None

    @_mutmut_mutated(mutants_xǁQuotaStoreǁban_reason__mutmut)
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

    def xǁQuotaStoreǁban_reason__mutmut_orig(self, user_id: int) -> str | None:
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

    def xǁQuotaStoreǁban_reason__mutmut_1(self, user_id: int) -> str | None:
        conn = None
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_2(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = None
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_3(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_4(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", None
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_5(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_6(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_7(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "XXSELECT reason FROM bans WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_8(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "select reason from bans where user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_9(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT REASON FROM BANS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_10(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is not None:
            return None
        return str(row["reason"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_11(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(None)

    def xǁQuotaStoreǁban_reason__mutmut_12(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] and "")

    def xǁQuotaStoreǁban_reason__mutmut_13(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["XXreasonXX"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_14(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["REASON"] or "")

    def xǁQuotaStoreǁban_reason__mutmut_15(self, user_id: int) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT reason FROM bans WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return None
        return str(row["reason"] or "XXXX")

    @_mutmut_mutated(mutants_xǁQuotaStoreǁbanned_ids__mutmut)
    def banned_ids(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_orig(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_1(self) -> list[int]:
        conn = None
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_2(self) -> list[int]:
        conn = self._connect()
        try:
            rows = None
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_3(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute(None).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_4(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("XXSELECT user_id FROM bans ORDER BY user_idXX").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_5(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("select user_id from bans order by user_id").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_6(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT USER_ID FROM BANS ORDER BY USER_ID").fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_7(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(None) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_8(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["XXuser_idXX"]) for row in rows]

    def xǁQuotaStoreǁbanned_ids__mutmut_9(self) -> list[int]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT user_id FROM bans ORDER BY user_id").fetchall()
        finally:
            conn.close()
        return [int(row["USER_ID"]) for row in rows]

    @_mutmut_mutated(mutants_xǁQuotaStoreǁgrant_until__mutmut)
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

    def xǁQuotaStoreǁgrant_until__mutmut_orig(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_1(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = None
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_2(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(None, datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_3(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), None, tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_4(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=None)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_5(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_6(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_7(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), )
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_8(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day - timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_9(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=None), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_10(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=2), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_11(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                None,
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_12(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                None,
            )

    def xǁQuotaStoreǁgrant_until__mutmut_13(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_14(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                )

    def xǁQuotaStoreǁgrant_until__mutmut_15(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "XXINSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)XX"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_16(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "insert into users (user_id, plan, plan_until) values (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_17(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO USERS (USER_ID, PLAN, PLAN_UNTIL) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_18(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                "XX ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,XX"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_19(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " on conflict(user_id) do update set plan = excluded.plan,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_20(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(USER_ID) DO UPDATE SET PLAN = EXCLUDED.PLAN,"
                " plan_until = excluded.plan_until",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_21(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                "XX plan_until = excluded.plan_untilXX",
                (user_id, PRO, until.isoformat()),
            )

    def xǁQuotaStoreǁgrant_until__mutmut_22(self, user_id: int, day: date) -> None:
        """PRO до конца указанного дня включительно."""
        until = datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, plan, plan_until) VALUES (?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET plan = excluded.plan,"
                " PLAN_UNTIL = EXCLUDED.PLAN_UNTIL",
                (user_id, PRO, until.isoformat()),
            )

    @_mutmut_mutated(mutants_xǁQuotaStoreǁrecipients__mutmut)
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

    def xǁQuotaStoreǁrecipients__mutmut_orig(self) -> list[int]:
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

    def xǁQuotaStoreǁrecipients__mutmut_1(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = None
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_2(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = None
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_3(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                None
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_4(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "XXSELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)XX"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_5(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "select user_id from (select user_id from users union select user_id from usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_6(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT USER_ID FROM (SELECT USER_ID FROM USERS UNION SELECT USER_ID FROM USAGE)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_7(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                "XX WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_idXX"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_8(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " where user_id not in (select user_id from bans) order by user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_9(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE USER_ID NOT IN (SELECT USER_ID FROM BANS) ORDER BY USER_ID"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["user_id"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_10(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(None) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_11(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["XXuser_idXX"]) for row in rows]

    def xǁQuotaStoreǁrecipients__mutmut_12(self) -> list[int]:
        """Все, кто пользовался ботом и не забанен — адресаты рассылки."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT user_id FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage)"
                " WHERE user_id NOT IN (SELECT user_id FROM bans) ORDER BY user_id"
            ).fetchall()
        finally:
            conn.close()
        return [int(row["USER_ID"]) for row in rows]

    @_mutmut_mutated(mutants_xǁQuotaStoreǁsearch__mutmut)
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

    def xǁQuotaStoreǁsearch__mutmut_orig(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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

    def xǁQuotaStoreǁsearch__mutmut_1(self, query: str, limit: int = 16) -> list[tuple[int, str | None]]:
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

    def xǁQuotaStoreǁsearch__mutmut_2(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = None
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

    def xǁQuotaStoreǁsearch__mutmut_3(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip(None).strip()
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

    def xǁQuotaStoreǁsearch__mutmut_4(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().rstrip("@").strip()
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

    def xǁQuotaStoreǁsearch__mutmut_5(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("XX@XX").strip()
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

    def xǁQuotaStoreǁsearch__mutmut_6(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if text:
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

    def xǁQuotaStoreǁsearch__mutmut_7(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = None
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

    def xǁQuotaStoreǁsearch__mutmut_8(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "XXFROM (SELECT user_id FROM users UNION SELECT user_id FROM usage) AS idsXX"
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

    def xǁQuotaStoreǁsearch__mutmut_9(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "from (select user_id from users union select user_id from usage) as ids"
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

    def xǁQuotaStoreǁsearch__mutmut_10(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "FROM (SELECT USER_ID FROM USERS UNION SELECT USER_ID FROM USAGE) AS IDS"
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

    def xǁQuotaStoreǁsearch__mutmut_11(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage) AS ids"
            "XX LEFT JOIN users AS u ON u.user_id = ids.user_idXX"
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

    def xǁQuotaStoreǁsearch__mutmut_12(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage) AS ids"
            " left join users as u on u.user_id = ids.user_id"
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

    def xǁQuotaStoreǁsearch__mutmut_13(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
        """Ищет пользователя по id, нику или дате регистрации.

        Цифры — id (полный или началом), `@ник` или просто слово — ник без
        учёта регистра, `30.11.2026` и `2026-11-30` — дата первого появления.
        """
        text = query.strip().lstrip("@").strip()
        if not text:
            return []
        source = (
            "FROM (SELECT user_id FROM users UNION SELECT user_id FROM usage) AS ids"
            " LEFT JOIN USERS AS U ON U.USER_ID = IDS.USER_ID"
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

    def xǁQuotaStoreǁsearch__mutmut_14(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
        day = None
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

    def xǁQuotaStoreǁsearch__mutmut_15(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
        day = _parse_day(None)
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

    def xǁQuotaStoreǁsearch__mutmut_16(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where = None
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

    def xǁQuotaStoreǁsearch__mutmut_17(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where = "XXids.user_id = ? OR CAST(ids.user_id AS TEXT) LIKE ?XX"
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

    def xǁQuotaStoreǁsearch__mutmut_18(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where = "ids.user_id = ? or cast(ids.user_id as text) like ?"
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

    def xǁQuotaStoreǁsearch__mutmut_19(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where = "IDS.USER_ID = ? OR CAST(IDS.USER_ID AS TEXT) LIKE ?"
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

    def xǁQuotaStoreǁsearch__mutmut_20(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            params: tuple[object, ...] = None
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

    def xǁQuotaStoreǁsearch__mutmut_21(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            params: tuple[object, ...] = (int(None), f"{text}%")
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

    def xǁQuotaStoreǁsearch__mutmut_22(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
        elif day is None:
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

    def xǁQuotaStoreǁsearch__mutmut_23(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = None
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

    def xǁQuotaStoreǁsearch__mutmut_24(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = "XXu.first_seen = ?XX", (day,)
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

    def xǁQuotaStoreǁsearch__mutmut_25(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = "U.FIRST_SEEN = ?", (day,)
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

    def xǁQuotaStoreǁsearch__mutmut_26(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = None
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

    def xǁQuotaStoreǁsearch__mutmut_27(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace(None, "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_28(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", None)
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

    def xǁQuotaStoreǁsearch__mutmut_29(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_30(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", )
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

    def xǁQuotaStoreǁsearch__mutmut_31(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace(None, "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_32(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", None).replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_33(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_34(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", ).replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_35(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace(None, "\\\\").replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_36(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", None).replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_37(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\\\").replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_38(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", ).replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_39(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("XX\\XX", "\\\\").replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_40(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "XX\\\\XX").replace("%", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_41(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("XX%XX", "\\%").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_42(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "XX\\%XX").replace("_", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_43(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("XX_XX", "\\_")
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

    def xǁQuotaStoreǁsearch__mutmut_44(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "XX\\_XX")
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

    def xǁQuotaStoreǁsearch__mutmut_45(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = None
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

    def xǁQuotaStoreǁsearch__mutmut_46(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = "XXu.username LIKE ? ESCAPE '\\' COLLATE NOCASEXX", (f"%{escaped}%",)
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

    def xǁQuotaStoreǁsearch__mutmut_47(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = "u.username like ? escape '\\' collate nocase", (f"%{escaped}%",)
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

    def xǁQuotaStoreǁsearch__mutmut_48(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            where, params = "U.USERNAME LIKE ? ESCAPE '\\' COLLATE NOCASE", (f"%{escaped}%",)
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

    def xǁQuotaStoreǁsearch__mutmut_49(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
        conn = None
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

    def xǁQuotaStoreǁsearch__mutmut_50(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            rows = None
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_51(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                None,
                (*params, max(1, limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_52(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                None,
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_53(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(1, limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_54(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_55(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(None, limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_56(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(1, None)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_57(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_58(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(1, )),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_59(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
                (*params, max(2, limit)),
            ).fetchall()
        finally:
            conn.close()
        return [
            (int(row["user_id"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_60(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(None), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_61(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["XXuser_idXX"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_62(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["USER_ID"]), str(row["username"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_63(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["username"]) if (row["username"]) and False else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_64(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["username"]) if (row["username"]) or True else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_65(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(None) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_66(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["XXusernameXX"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_67(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["USERNAME"]) if row["username"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_68(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["username"]) if row["XXusernameXX"] else None)
            for row in rows
        ]

    def xǁQuotaStoreǁsearch__mutmut_69(self, query: str, limit: int = 15) -> list[tuple[int, str | None]]:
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
            (int(row["user_id"]), str(row["username"]) if row["USERNAME"] else None)
            for row in rows
        ]

    @_mutmut_mutated(mutants_xǁQuotaStoreǁusage_totals__mutmut)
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

    def xǁQuotaStoreǁusage_totals__mutmut_orig(self, now: datetime | None = None) -> tuple[int, int]:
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

    def xǁQuotaStoreǁusage_totals__mutmut_1(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = None
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_2(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = None
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_3(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                None,
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_4(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM usage WHERE day = ? AND used > 0",
                None,
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_5(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_6(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM usage WHERE day = ? AND used > 0",
                ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_7(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "XXSELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active XX"
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_8(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "select coalesce(sum(used), 0) as actions, count(*) as active "
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_9(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(USED), 0) AS ACTIONS, COUNT(*) AS ACTIVE "
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_10(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "XXFROM usage WHERE day = ? AND used > 0XX",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_11(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "from usage where day = ? and used > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_12(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM USAGE WHERE DAY = ? AND USED > 0",
                (utc_day(now),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_13(self, now: datetime | None = None) -> tuple[int, int]:
        """Действий за сегодня и сколько пользователей ими пользовались."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS actions, COUNT(*) AS active "
                "FROM usage WHERE day = ? AND used > 0",
                (utc_day(None),),
            ).fetchone()
        finally:
            conn.close()
        return int(row["actions"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_14(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(None), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_15(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(row["XXactionsXX"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_16(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(row["ACTIONS"]), int(row["active"])

    def xǁQuotaStoreǁusage_totals__mutmut_17(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(row["actions"]), int(None)

    def xǁQuotaStoreǁusage_totals__mutmut_18(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(row["actions"]), int(row["XXactiveXX"])

    def xǁQuotaStoreǁusage_totals__mutmut_19(self, now: datetime | None = None) -> tuple[int, int]:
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
        return int(row["actions"]), int(row["ACTIVE"])

    @_mutmut_mutated(mutants_xǁQuotaStoreǁreset_today__mutmut)
    def reset_today(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_orig(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_1(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = None
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_2(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                None, (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_3(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", None
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_4(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_5(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_6(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "XXDELETE FROM usage WHERE user_id = ? AND day = ?XX", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_7(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "delete from usage where user_id = ? and day = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_8(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM USAGE WHERE USER_ID = ? AND DAY = ?", (user_id, utc_day(now))
            )
        finally:
            conn.close()

    def xǁQuotaStoreǁreset_today__mutmut_9(self, user_id: int, now: datetime | None = None) -> None:
        """Обнуляет сегодняшний счётчик действий пользователя."""
        conn = self._connect()
        try:
            conn.execute(
                "DELETE FROM usage WHERE user_id = ? AND day = ?", (user_id, utc_day(None))
            )
        finally:
            conn.close()

    @_mutmut_mutated(mutants_xǁQuotaStoreǁused_today__mutmut)
    def used_today(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_orig(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_1(self, user_id: int, now: datetime | None = None) -> int:
        day = None
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_2(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(None)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_3(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = None
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_4(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_5(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", None
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_6(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_7(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_8(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT used FROM usage WHERE user_id = ? AND day = ?XX", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_9(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "select used from usage where user_id = ? and day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_10(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT USED FROM USAGE WHERE USER_ID = ? AND DAY = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_11(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if (row) and False else 0

    def xǁQuotaStoreǁused_today__mutmut_12(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if (row) or True else 0

    def xǁQuotaStoreǁused_today__mutmut_13(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(None) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_14(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["XXusedXX"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_15(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["USED"]) if row else 0

    def xǁQuotaStoreǁused_today__mutmut_16(self, user_id: int, now: datetime | None = None) -> int:
        day = utc_day(now)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", (user_id, day)
            ).fetchone()
        return int(row["used"]) if row else 1

    @_mutmut_mutated(mutants_xǁQuotaStoreǁweek_usage__mutmut)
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

    def xǁQuotaStoreǁweek_usage__mutmut_orig(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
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

    def xǁQuotaStoreǁweek_usage__mutmut_1(self, user_id: int, days: int = 8, *, now: datetime | None = None) -> int:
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

    def xǁQuotaStoreǁweek_usage__mutmut_2(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = None
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_3(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now and datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_4(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(None)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_5(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = None
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_6(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment + timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_7(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=None)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_8(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) + 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_9(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(None, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_10(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, None) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_11(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_12(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, ) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_13(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(2, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_14(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 2)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_15(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = None
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_16(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                None,
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_17(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                None,
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_18(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_19(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_20(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT COALESCE(SUM(used), 0) AS n FROM usage XX"
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_21(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "select coalesce(sum(used), 0) as n from usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_22(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(USED), 0) AS N FROM USAGE "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_23(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "XXWHERE user_id = ? AND day >= ?XX",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_24(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "where user_id = ? and day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_25(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE USER_ID = ? AND DAY >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["n"])

    def xǁQuotaStoreǁweek_usage__mutmut_26(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(None)

    def xǁQuotaStoreǁweek_usage__mutmut_27(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["XXnXX"])

    def xǁQuotaStoreǁweek_usage__mutmut_28(self, user_id: int, days: int = 7, *, now: datetime | None = None) -> int:
        """Сколько каруселей сделано за последние `days` дней (включая сегодня)."""
        moment = now or datetime.now(UTC)
        since = (moment - timedelta(days=max(1, days) - 1)).date().isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(used), 0) AS n FROM usage "
                "WHERE user_id = ? AND day >= ?",
                (user_id, since),
            ).fetchone()
        return int(row["N"])

    @_mutmut_mutated(mutants_xǁQuotaStoreǁusage_rows__mutmut)
    def usage_rows(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_orig(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_1(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = None
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_2(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                None,
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_3(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                None,
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_4(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_5(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_6(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "XXSELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESCXX",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_7(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "select day, used from usage where user_id = ? order by day desc",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_8(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DAY, USED FROM USAGE WHERE USER_ID = ? ORDER BY DAY DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_9(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(None), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_10(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["XXdayXX"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_11(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["DAY"]), int(row["used"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_12(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(None)) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_13(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["XXusedXX"])) for row in rows]

    def xǁQuotaStoreǁusage_rows__mutmut_14(self, user_id: int) -> list[tuple[str, int]]:
        """История действий по дням, новые сверху — для экспорта данных."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT day, used FROM usage WHERE user_id = ? ORDER BY day DESC",
                (user_id,),
            ).fetchall()
        return [(str(row["day"]), int(row["USED"])) for row in rows]

    @_mutmut_mutated(mutants_xǁQuotaStoreǁpeek__mutmut)
    def peek(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_orig(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_1(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = None
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_2(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(None)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_3(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = None
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_4(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(None)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_5(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = None
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_6(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(None, now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_7(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, None)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_8(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(now)
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_9(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, )
        return Quota(used < limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_10(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(None, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_11(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, None, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_12(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, None, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_13(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, None, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_14(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, None)

    def xǁQuotaStoreǁpeek__mutmut_15(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_16(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_17(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_18(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_19(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, )

    def xǁQuotaStoreǁpeek__mutmut_20(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used <= limit, used, limit, plan, utc_day(now))

    def xǁQuotaStoreǁpeek__mutmut_21(self, user_id: int, now: datetime | None = None) -> Quota:
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        used = self.used_today(user_id, now)
        return Quota(used < limit, used, limit, plan, utc_day(None))

    @_mutmut_mutated(mutants_xǁQuotaStoreǁcohort__mutmut)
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

    def xǁQuotaStoreǁcohort__mutmut_orig(self, user_id: int) -> str:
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

    def xǁQuotaStoreǁcohort__mutmut_1(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = None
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

    def xǁQuotaStoreǁcohort__mutmut_2(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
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

    def xǁQuotaStoreǁcohort__mutmut_3(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", None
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

    def xǁQuotaStoreǁcohort__mutmut_4(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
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

    def xǁQuotaStoreǁcohort__mutmut_5(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", ).fetchone()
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

    def xǁQuotaStoreǁcohort__mutmut_6(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT cohort FROM users WHERE user_id = ?XX", (user_id,)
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

    def xǁQuotaStoreǁcohort__mutmut_7(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "select cohort from users where user_id = ?", (user_id,)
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

    def xǁQuotaStoreǁcohort__mutmut_8(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COHORT FROM USERS WHERE USER_ID = ?", (user_id,)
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

    def xǁQuotaStoreǁcohort__mutmut_9(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None or row["cohort"]:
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

    def xǁQuotaStoreǁcohort__mutmut_10(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None and row["cohort"]:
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

    def xǁQuotaStoreǁcohort__mutmut_11(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["XXcohortXX"]:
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

    def xǁQuotaStoreǁcohort__mutmut_12(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["COHORT"]:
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

    def xǁQuotaStoreǁcohort__mutmut_13(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["cohort"]:
            return str(None)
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

    def xǁQuotaStoreǁcohort__mutmut_14(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["cohort"]:
            return str(row["XXcohortXX"])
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

    def xǁQuotaStoreǁcohort__mutmut_15(self, user_id: int) -> str:
        """Когорта ценового эксперимента: назначается один раз и навсегда.

        Распределение по user_id — детерминированное, без состояния гонки:
        чётные в A, нечётные в B. Воспроизводимо и не меняется со временем.
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None and row["cohort"]:
            return str(row["COHORT"])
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

    def xǁQuotaStoreǁcohort__mutmut_16(self, user_id: int) -> str:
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
        assigned = None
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

    def xǁQuotaStoreǁcohort__mutmut_17(self, user_id: int) -> str:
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
        assigned = "A" if (user_id % 2 == 0) and False else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_18(self, user_id: int) -> str:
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
        assigned = "A" if (user_id % 2 == 0) or True else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_19(self, user_id: int) -> str:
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
        assigned = "XXAXX" if user_id % 2 == 0 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_20(self, user_id: int) -> str:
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
        assigned = "a" if user_id % 2 == 0 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_21(self, user_id: int) -> str:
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
        assigned = "A" if user_id / 2 == 0 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_22(self, user_id: int) -> str:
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
        assigned = "A" if user_id % 3 == 0 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_23(self, user_id: int) -> str:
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
        assigned = "A" if user_id % 2 != 0 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_24(self, user_id: int) -> str:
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
        assigned = "A" if user_id % 2 == 1 else "B"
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

    def xǁQuotaStoreǁcohort__mutmut_25(self, user_id: int) -> str:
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
        assigned = "A" if user_id % 2 == 0 else "XXBXX"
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

    def xǁQuotaStoreǁcohort__mutmut_26(self, user_id: int) -> str:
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
        assigned = "A" if user_id % 2 == 0 else "b"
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

    def xǁQuotaStoreǁcohort__mutmut_27(self, user_id: int) -> str:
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
                None,
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_28(self, user_id: int) -> str:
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
                None,
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_29(self, user_id: int) -> str:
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
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_30(self, user_id: int) -> str:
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
                )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_31(self, user_id: int) -> str:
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
                "XXUPDATE users SET cohort = ? WHERE user_id = ? AND cohort IS NULLXX",
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_32(self, user_id: int) -> str:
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
                "update users set cohort = ? where user_id = ? and cohort is null",
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_33(self, user_id: int) -> str:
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
                "UPDATE USERS SET COHORT = ? WHERE USER_ID = ? AND COHORT IS NULL",
                (assigned, user_id),
            )
        with self._connect() as conn:
            row = conn.execute(
                "SELECT cohort FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_34(self, user_id: int) -> str:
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
            row = None
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_35(self, user_id: int) -> str:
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
                None, (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_36(self, user_id: int) -> str:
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
                "SELECT cohort FROM users WHERE user_id = ?", None
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_37(self, user_id: int) -> str:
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
                (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_38(self, user_id: int) -> str:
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
                "SELECT cohort FROM users WHERE user_id = ?", ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_39(self, user_id: int) -> str:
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
                "XXSELECT cohort FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_40(self, user_id: int) -> str:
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
                "select cohort from users where user_id = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_41(self, user_id: int) -> str:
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
                "SELECT COHORT FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        return str(row["cohort"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_42(self, user_id: int) -> str:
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
        return str(row["cohort"]) if (row is not None and row["cohort"]) and False else assigned

    def xǁQuotaStoreǁcohort__mutmut_43(self, user_id: int) -> str:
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
        return str(row["cohort"]) if (row is not None and row["cohort"]) or True else assigned

    def xǁQuotaStoreǁcohort__mutmut_44(self, user_id: int) -> str:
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
        return str(None) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_45(self, user_id: int) -> str:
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
        return str(row["XXcohortXX"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_46(self, user_id: int) -> str:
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
        return str(row["COHORT"]) if row is not None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_47(self, user_id: int) -> str:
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
        return str(row["cohort"]) if row is not None or row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_48(self, user_id: int) -> str:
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
        return str(row["cohort"]) if row is None and row["cohort"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_49(self, user_id: int) -> str:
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
        return str(row["cohort"]) if row is not None and row["XXcohortXX"] else assigned

    def xǁQuotaStoreǁcohort__mutmut_50(self, user_id: int) -> str:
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
        return str(row["cohort"]) if row is not None and row["COHORT"] else assigned

    @_mutmut_mutated(mutants_xǁQuotaStoreǁlock_price__mutmut)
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

    def xǁQuotaStoreǁlock_price__mutmut_orig(self, user_id: int, stars: int) -> int:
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

    def xǁQuotaStoreǁlock_price__mutmut_1(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = None
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_2(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_3(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", None
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_4(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_5(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_6(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT price_lock FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_7(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "select price_lock from users where user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_8(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT PRICE_LOCK FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_9(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_10(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if (row is not None and row["price_lock"]) and False else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_11(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if (row is not None and row["price_lock"]) or True else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_12(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(None) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_13(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["XXprice_lockXX"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_14(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["PRICE_LOCK"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_15(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None or row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_16(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_17(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["XXprice_lockXX"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_18(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["PRICE_LOCK"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_19(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None and stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_20(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is not None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_21(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars <= current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_22(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    None,
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_23(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    None,
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_24(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_25(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE users SET price_lock = ? WHERE user_id = ?",
                    )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_26(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "XXUPDATE users SET price_lock = ? WHERE user_id = ?XX",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_27(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "update users set price_lock = ? where user_id = ?",
                    (stars, user_id),
                )
                return stars
        return current

    def xǁQuotaStoreǁlock_price__mutmut_28(self, user_id: int, stars: int) -> int:
        """Фиксирует цену платящего: храним минимум — цена никогда не растёт."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            current = int(row["price_lock"]) if row is not None and row["price_lock"] else None
            if current is None or stars < current:
                conn.execute(
                    "UPDATE USERS SET PRICE_LOCK = ? WHERE USER_ID = ?",
                    (stars, user_id),
                )
                return stars
        return current

    @_mutmut_mutated(mutants_xǁQuotaStoreǁprice_lock__mutmut)
    def price_lock(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_orig(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_1(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = None
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_2(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_3(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", None
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_4(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_5(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_6(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT price_lock FROM users WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_7(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "select price_lock from users where user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_8(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT PRICE_LOCK FROM USERS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_9(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None and row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_10(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is not None or row["price_lock"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_11(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["XXprice_lockXX"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_12(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["PRICE_LOCK"] is None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_13(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is not None:
            return None
        return int(row["price_lock"])

    def xǁQuotaStoreǁprice_lock__mutmut_14(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(None)

    def xǁQuotaStoreǁprice_lock__mutmut_15(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["XXprice_lockXX"])

    def xǁQuotaStoreǁprice_lock__mutmut_16(self, user_id: int) -> int | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT price_lock FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["price_lock"] is None:
            return None
        return int(row["PRICE_LOCK"])

    @_mutmut_mutated(mutants_xǁQuotaStoreǁcredits__mutmut)
    def credits(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_orig(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_1(self, user_id: int) -> int:
        with self._connect() as conn:
            row = None
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_2(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                None, (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_3(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", None
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_4(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_5(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_6(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "XXSELECT credits FROM pack_credits WHERE user_id = ?XX", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_7(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "select credits from pack_credits where user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_8(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT CREDITS FROM PACK_CREDITS WHERE USER_ID = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_9(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if (row) and False else 0

    def xǁQuotaStoreǁcredits__mutmut_10(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if (row) or True else 0

    def xǁQuotaStoreǁcredits__mutmut_11(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(None) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_12(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["XXcreditsXX"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_13(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["CREDITS"]) if row else 0

    def xǁQuotaStoreǁcredits__mutmut_14(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT credits FROM pack_credits WHERE user_id = ?", (user_id,)
            ).fetchone()
        return int(row["credits"]) if row else 1

    @_mutmut_mutated(mutants_xǁQuotaStoreǁadd_credits__mutmut)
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

    def xǁQuotaStoreǁadd_credits__mutmut_orig(self, user_id: int, count: int) -> int:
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

    def xǁQuotaStoreǁadd_credits__mutmut_1(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count < 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_2(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 1:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_3(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(None)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_4(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                None,
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_5(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                None,
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_6(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_7(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_8(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "XXINSERT INTO pack_credits (user_id, credits) VALUES (?, ?) XX"
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_9(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "insert into pack_credits (user_id, credits) values (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_10(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO PACK_CREDITS (USER_ID, CREDITS) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_11(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "XXON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.creditsXX",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_12(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "on conflict(user_id) do update set credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_13(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(USER_ID) DO UPDATE SET CREDITS = CREDITS + EXCLUDED.CREDITS",
                (user_id, count),
            )
        return self.credits(user_id)

    def xǁQuotaStoreǁadd_credits__mutmut_14(self, user_id: int, count: int) -> int:
        """Начисляет пакет генераций; возвращает новый баланс."""
        if count <= 0:
            raise ValueError(f"пакет должен быть положительным, получено {count}")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO pack_credits (user_id, credits) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET credits = credits + excluded.credits",
                (user_id, count),
            )
        return self.credits(None)

    @_mutmut_mutated(mutants_xǁQuotaStoreǁconsume__mutmut)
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

    def xǁQuotaStoreǁconsume__mutmut_orig(self, user_id: int, now: datetime | None = None) -> Quota:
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

    def xǁQuotaStoreǁconsume__mutmut_1(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = None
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

    def xǁQuotaStoreǁconsume__mutmut_2(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(None)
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

    def xǁQuotaStoreǁconsume__mutmut_3(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = None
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

    def xǁQuotaStoreǁconsume__mutmut_4(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(None)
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

    def xǁQuotaStoreǁconsume__mutmut_5(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = None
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

    def xǁQuotaStoreǁconsume__mutmut_6(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(None)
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

    def xǁQuotaStoreǁconsume__mutmut_7(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        conn = None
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

    def xǁQuotaStoreǁconsume__mutmut_8(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        conn = self._connect()
        try:
            conn.execute(None)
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

    def xǁQuotaStoreǁconsume__mutmut_9(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        conn = self._connect()
        try:
            conn.execute("XXBEGIN IMMEDIATEXX")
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

    def xǁQuotaStoreǁconsume__mutmut_10(self, user_id: int, now: datetime | None = None) -> Quota:
        """Атомарно списывает одно действие. Возвращает состояние после попытки.

        Дневной лимит исчерпан, но есть купленный пакет — тратится кредит пакета,
        а не отказ: пакеты для тех, кто делает контент пачками, но редко.
        """
        day = utc_day(now)
        plan = self.plan(user_id)
        limit = self.limit_for(plan)
        conn = self._connect()
        try:
            conn.execute("begin immediate")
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

    def xǁQuotaStoreǁconsume__mutmut_11(self, user_id: int, now: datetime | None = None) -> Quota:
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
            row = None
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

    def xǁQuotaStoreǁconsume__mutmut_12(self, user_id: int, now: datetime | None = None) -> Quota:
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
                None, (user_id, day)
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

    def xǁQuotaStoreǁconsume__mutmut_13(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", None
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

    def xǁQuotaStoreǁconsume__mutmut_14(self, user_id: int, now: datetime | None = None) -> Quota:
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
                (user_id, day)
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

    def xǁQuotaStoreǁconsume__mutmut_15(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "SELECT used FROM usage WHERE user_id = ? AND day = ?", ).fetchone()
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

    def xǁQuotaStoreǁconsume__mutmut_16(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "XXSELECT used FROM usage WHERE user_id = ? AND day = ?XX", (user_id, day)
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

    def xǁQuotaStoreǁconsume__mutmut_17(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "select used from usage where user_id = ? and day = ?", (user_id, day)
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

    def xǁQuotaStoreǁconsume__mutmut_18(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "SELECT USED FROM USAGE WHERE USER_ID = ? AND DAY = ?", (user_id, day)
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

    def xǁQuotaStoreǁconsume__mutmut_19(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = None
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

    def xǁQuotaStoreǁconsume__mutmut_20(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(row["used"]) if (row) and False else 0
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

    def xǁQuotaStoreǁconsume__mutmut_21(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(row["used"]) if (row) or True else 0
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

    def xǁQuotaStoreǁconsume__mutmut_22(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(None) if row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_23(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(row["XXusedXX"]) if row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_24(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(row["USED"]) if row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_25(self, user_id: int, now: datetime | None = None) -> Quota:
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
            used = int(row["used"]) if row else 1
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

    def xǁQuotaStoreǁconsume__mutmut_26(self, user_id: int, now: datetime | None = None) -> Quota:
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
            if used > limit:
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

    def xǁQuotaStoreǁconsume__mutmut_27(self, user_id: int, now: datetime | None = None) -> Quota:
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
                credit_row = None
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

    def xǁQuotaStoreǁconsume__mutmut_28(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    None, (user_id,)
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

    def xǁQuotaStoreǁconsume__mutmut_29(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    "SELECT credits FROM pack_credits WHERE user_id = ?", None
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

    def xǁQuotaStoreǁconsume__mutmut_30(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    (user_id,)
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

    def xǁQuotaStoreǁconsume__mutmut_31(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    "SELECT credits FROM pack_credits WHERE user_id = ?", ).fetchone()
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

    def xǁQuotaStoreǁconsume__mutmut_32(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    "XXSELECT credits FROM pack_credits WHERE user_id = ?XX", (user_id,)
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

    def xǁQuotaStoreǁconsume__mutmut_33(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    "select credits from pack_credits where user_id = ?", (user_id,)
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

    def xǁQuotaStoreǁconsume__mutmut_34(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    "SELECT CREDITS FROM PACK_CREDITS WHERE USER_ID = ?", (user_id,)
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

    def xǁQuotaStoreǁconsume__mutmut_35(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = None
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

    def xǁQuotaStoreǁconsume__mutmut_36(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(credit_row["credits"]) if (credit_row) and False else 0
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

    def xǁQuotaStoreǁconsume__mutmut_37(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(credit_row["credits"]) if (credit_row) or True else 0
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

    def xǁQuotaStoreǁconsume__mutmut_38(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(None) if credit_row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_39(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(credit_row["XXcreditsXX"]) if credit_row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_40(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(credit_row["CREDITS"]) if credit_row else 0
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

    def xǁQuotaStoreǁconsume__mutmut_41(self, user_id: int, now: datetime | None = None) -> Quota:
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
                balance = int(credit_row["credits"]) if credit_row else 1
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

    def xǁQuotaStoreǁconsume__mutmut_42(self, user_id: int, now: datetime | None = None) -> Quota:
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
                if balance >= 0:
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

    def xǁQuotaStoreǁconsume__mutmut_43(self, user_id: int, now: datetime | None = None) -> Quota:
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
                if balance > 1:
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

    def xǁQuotaStoreǁconsume__mutmut_44(self, user_id: int, now: datetime | None = None) -> Quota:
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
                        None,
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

    def xǁQuotaStoreǁconsume__mutmut_45(self, user_id: int, now: datetime | None = None) -> Quota:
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
                        None,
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

    def xǁQuotaStoreǁconsume__mutmut_46(self, user_id: int, now: datetime | None = None) -> Quota:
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

    def xǁQuotaStoreǁconsume__mutmut_47(self, user_id: int, now: datetime | None = None) -> Quota:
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

    def xǁQuotaStoreǁconsume__mutmut_48(self, user_id: int, now: datetime | None = None) -> Quota:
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
                        "XXUPDATE pack_credits SET credits = credits - 1 WHERE user_id = ?XX",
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

    def xǁQuotaStoreǁconsume__mutmut_49(self, user_id: int, now: datetime | None = None) -> Quota:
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
                        "update pack_credits set credits = credits - 1 where user_id = ?",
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

    def xǁQuotaStoreǁconsume__mutmut_50(self, user_id: int, now: datetime | None = None) -> Quota:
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
                        "UPDATE PACK_CREDITS SET CREDITS = CREDITS - 1 WHERE USER_ID = ?",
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

    def xǁQuotaStoreǁconsume__mutmut_51(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    conn.execute(None)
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

    def xǁQuotaStoreǁconsume__mutmut_52(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    conn.execute("XXCOMMITXX")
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

    def xǁQuotaStoreǁconsume__mutmut_53(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    conn.execute("commit")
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

    def xǁQuotaStoreǁconsume__mutmut_54(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(None, used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_55(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, None, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_56(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, None, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_57(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, limit, None, day)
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

    def xǁQuotaStoreǁconsume__mutmut_58(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, limit, plan, None)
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

    def xǁQuotaStoreǁconsume__mutmut_59(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_60(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_61(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_62(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, limit, day)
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

    def xǁQuotaStoreǁconsume__mutmut_63(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(True, used, limit, plan, )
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

    def xǁQuotaStoreǁconsume__mutmut_64(self, user_id: int, now: datetime | None = None) -> Quota:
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
                    return Quota(False, used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_65(self, user_id: int, now: datetime | None = None) -> Quota:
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
                conn.execute(None)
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

    def xǁQuotaStoreǁconsume__mutmut_66(self, user_id: int, now: datetime | None = None) -> Quota:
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
                conn.execute("XXCOMMITXX")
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

    def xǁQuotaStoreǁconsume__mutmut_67(self, user_id: int, now: datetime | None = None) -> Quota:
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
                conn.execute("commit")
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

    def xǁQuotaStoreǁconsume__mutmut_68(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(None, used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_69(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, None, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_70(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, None, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_71(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, limit, None, day)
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

    def xǁQuotaStoreǁconsume__mutmut_72(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, limit, plan, None)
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

    def xǁQuotaStoreǁconsume__mutmut_73(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_74(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_75(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_76(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, limit, day)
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

    def xǁQuotaStoreǁconsume__mutmut_77(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(False, used, limit, plan, )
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

    def xǁQuotaStoreǁconsume__mutmut_78(self, user_id: int, now: datetime | None = None) -> Quota:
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
                return Quota(True, used, limit, plan, day)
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

    def xǁQuotaStoreǁconsume__mutmut_79(self, user_id: int, now: datetime | None = None) -> Quota:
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
                None,
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_80(self, user_id: int, now: datetime | None = None) -> Quota:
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
                None,
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_81(self, user_id: int, now: datetime | None = None) -> Quota:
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
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_82(self, user_id: int, now: datetime | None = None) -> Quota:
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
                )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_83(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "XXINSERT INTO usage (user_id, day, used) VALUES (?, ?, 1) XX"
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

    def xǁQuotaStoreǁconsume__mutmut_84(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "insert into usage (user_id, day, used) values (?, ?, 1) "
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

    def xǁQuotaStoreǁconsume__mutmut_85(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "INSERT INTO USAGE (USER_ID, DAY, USED) VALUES (?, ?, 1) "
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

    def xǁQuotaStoreǁconsume__mutmut_86(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "XXON CONFLICT(user_id, day) DO UPDATE SET used = used + 1XX",
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_87(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "on conflict(user_id, day) do update set used = used + 1",
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_88(self, user_id: int, now: datetime | None = None) -> Quota:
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
                "ON CONFLICT(USER_ID, DAY) DO UPDATE SET USED = USED + 1",
                (user_id, day),
            )
            conn.execute("COMMIT")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_89(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute(None)
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_90(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute("XXCOMMITXX")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_91(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute("commit")
            return Quota(True, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_92(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(None, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_93(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, None, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_94(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, None, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_95(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, limit, None, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_96(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, limit, plan, None)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_97(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_98(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_99(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_100(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, limit, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_101(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 1, limit, plan, )
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_102(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(False, used + 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_103(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used - 1, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_104(self, user_id: int, now: datetime | None = None) -> Quota:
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
            return Quota(True, used + 2, limit, plan, day)
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_105(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute(None)
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_106(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute("XXROLLBACKXX")
            raise
        finally:
            conn.close()

    def xǁQuotaStoreǁconsume__mutmut_107(self, user_id: int, now: datetime | None = None) -> Quota:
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
            conn.execute("rollback")
            raise
        finally:
            conn.close()

mutants_xǁQuotaStoreǁ__init____mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ__init____mutmut['xǁQuotaStoreǁ__init____mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ__init____mutmut_13') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁ_connect__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ_connect__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁ_connect__mutmut['xǁQuotaStoreǁ_connect__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁ_connect__mutmut_1') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁplan_counts__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_counts__mutmut['xǁQuotaStoreǁplan_counts__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_counts__mutmut_11') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁplan__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan__mutmut['xǁQuotaStoreǁplan__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan__mutmut_26') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁset_plan__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁset_plan__mutmut['xǁQuotaStoreǁset_plan__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁset_plan__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁforget__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁforget__mutmut['xǁQuotaStoreǁforget__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁforget__mutmut_21') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁactivity__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁactivity__mutmut['xǁQuotaStoreǁactivity__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁactivity__mutmut_20') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁplan_until__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁplan_until__mutmut['xǁQuotaStoreǁplan_until__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁplan_until__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁextend_pro__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁextend_pro__mutmut['xǁQuotaStoreǁextend_pro__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁextend_pro__mutmut_25') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁtrial_available__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtrial_available__mutmut['xǁQuotaStoreǁtrial_available__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtrial_available__mutmut_12') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁgrant_trial__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_trial__mutmut['xǁQuotaStoreǁgrant_trial__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_trial__mutmut_26') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁlimit_for__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlimit_for__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlimit_for__mutmut['xǁQuotaStoreǁlimit_for__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlimit_for__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlimit_for__mutmut['xǁQuotaStoreǁlimit_for__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlimit_for__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlimit_for__mutmut['xǁQuotaStoreǁlimit_for__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlimit_for__mutmut_3') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁusers_total__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_total__mutmut['xǁQuotaStoreǁusers_total__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_total__mutmut_7') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁusers_page__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusers_page__mutmut['xǁQuotaStoreǁusers_page__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusers_page__mutmut_28') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁfirst_day__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_day__mutmut['xǁQuotaStoreǁfirst_day__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_day__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁtouch__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁtouch__mutmut['xǁQuotaStoreǁtouch__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁtouch__mutmut_21') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁusername__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusername__mutmut['xǁQuotaStoreǁusername__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusername__mutmut_17') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁfirst_seen__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁfirst_seen__mutmut['xǁQuotaStoreǁfirst_seen__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁfirst_seen__mutmut_17') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁban__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban__mutmut['xǁQuotaStoreǁban__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁunban__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁunban__mutmut['xǁQuotaStoreǁunban__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁunban__mutmut_10') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁis_banned__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁis_banned__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁis_banned__mutmut['xǁQuotaStoreǁis_banned__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁis_banned__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁis_banned__mutmut['xǁQuotaStoreǁis_banned__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁis_banned__mutmut_2') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁban_reason__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁban_reason__mutmut['xǁQuotaStoreǁban_reason__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁban_reason__mutmut_15') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁbanned_ids__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁbanned_ids__mutmut['xǁQuotaStoreǁbanned_ids__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁbanned_ids__mutmut_9') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁgrant_until__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁgrant_until__mutmut['xǁQuotaStoreǁgrant_until__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁgrant_until__mutmut_22') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁrecipients__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁrecipients__mutmut['xǁQuotaStoreǁrecipients__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁrecipients__mutmut_12') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁsearch__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_28') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_29'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_29') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_30'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_30') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_31'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_31') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_32'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_32') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_33'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_33') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_34'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_34') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_35'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_35') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_36'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_36') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_37'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_37') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_38'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_38') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_39'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_39') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_40'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_40') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_41'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_41') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_42'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_42') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_43'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_43') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_44'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_44') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_45'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_45') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_46'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_46') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_47'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_47') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_48'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_48') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_49'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_49') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_50'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_50') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_51'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_51') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_52'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_52') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_53'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_53') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_54'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_54') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_55'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_55') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_56'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_56') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_57'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_57') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_58'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_58') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_59'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_59') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_60'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_60') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_61'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_61') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_62'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_62') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_63'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_63') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_64'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_64') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_65'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_65') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_66'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_66') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_67'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_67') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_68'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_68') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁsearch__mutmut['xǁQuotaStoreǁsearch__mutmut_69'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁsearch__mutmut_69') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁusage_totals__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_totals__mutmut['xǁQuotaStoreǁusage_totals__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_totals__mutmut_19') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁreset_today__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁreset_today__mutmut['xǁQuotaStoreǁreset_today__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁreset_today__mutmut_9') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁused_today__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁused_today__mutmut['xǁQuotaStoreǁused_today__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁused_today__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁweek_usage__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁweek_usage__mutmut['xǁQuotaStoreǁweek_usage__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁweek_usage__mutmut_28') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁusage_rows__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁusage_rows__mutmut['xǁQuotaStoreǁusage_rows__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁusage_rows__mutmut_14') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁpeek__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁpeek__mutmut['xǁQuotaStoreǁpeek__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁpeek__mutmut_21') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁcohort__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_28') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_29'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_29') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_30'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_30') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_31'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_31') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_32'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_32') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_33'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_33') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_34'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_34') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_35'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_35') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_36'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_36') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_37'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_37') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_38'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_38') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_39'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_39') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_40'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_40') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_41'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_41') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_42'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_42') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_43'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_43') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_44'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_44') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_45'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_45') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_46'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_46') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_47'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_47') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_48'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_48') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_49'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_49') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcohort__mutmut['xǁQuotaStoreǁcohort__mutmut_50'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcohort__mutmut_50') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁlock_price__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁlock_price__mutmut['xǁQuotaStoreǁlock_price__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁlock_price__mutmut_28') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁprice_lock__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁprice_lock__mutmut['xǁQuotaStoreǁprice_lock__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁprice_lock__mutmut_16') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁcredits__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁcredits__mutmut['xǁQuotaStoreǁcredits__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁcredits__mutmut_14') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁadd_credits__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁadd_credits__mutmut['xǁQuotaStoreǁadd_credits__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁadd_credits__mutmut_14') # type: ignore # mutmut generated

mutants_xǁQuotaStoreǁconsume__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_1'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_1') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_2'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_2') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_3'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_3') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_4'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_4') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_5'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_5') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_6'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_6') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_7'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_7') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_8'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_8') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_9'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_9') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_10'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_10') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_11'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_11') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_12'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_12') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_13'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_13') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_14'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_14') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_15'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_15') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_16'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_16') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_17'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_17') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_18'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_18') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_19'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_19') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_20'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_20') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_21'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_21') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_22'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_22') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_23'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_23') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_24'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_24') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_25'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_25') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_26'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_26') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_27'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_27') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_28'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_28') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_29'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_29') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_30'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_30') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_31'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_31') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_32'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_32') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_33'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_33') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_34'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_34') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_35'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_35') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_36'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_36') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_37'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_37') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_38'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_38') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_39'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_39') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_40'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_40') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_41'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_41') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_42'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_42') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_43'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_43') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_44'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_44') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_45'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_45') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_46'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_46') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_47'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_47') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_48'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_48') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_49'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_49') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_50'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_50') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_51'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_51') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_52'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_52') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_53'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_53') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_54'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_54') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_55'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_55') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_56'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_56') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_57'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_57') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_58'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_58') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_59'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_59') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_60'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_60') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_61'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_61') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_62'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_62') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_63'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_63') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_64'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_64') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_65'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_65') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_66'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_66') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_67'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_67') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_68'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_68') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_69'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_69') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_70'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_70') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_71'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_71') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_72'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_72') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_73'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_73') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_74'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_74') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_75'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_75') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_76'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_76') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_77'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_77') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_78'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_78') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_79'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_79') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_80'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_80') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_81'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_81') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_82'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_82') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_83'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_83') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_84'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_84') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_85'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_85') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_86'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_86') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_87'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_87') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_88'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_88') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_89'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_89') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_90'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_90') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_91'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_91') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_92'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_92') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_93'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_93') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_94'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_94') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_95'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_95') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_96'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_96') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_97'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_97') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_98'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_98') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_99'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_99') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_100'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_100') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_101'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_101') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_102'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_102') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_103'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_103') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_104'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_104') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_105'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_105') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_106'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_106') # type: ignore # mutmut generated
mutants_xǁQuotaStoreǁconsume__mutmut['xǁQuotaStoreǁconsume__mutmut_107'] = _mutmut_get_class_attribute(QuotaStore, 'xǁQuotaStoreǁconsume__mutmut_107') # type: ignore # mutmut generated
