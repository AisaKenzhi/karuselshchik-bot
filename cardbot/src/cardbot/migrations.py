"""Версия схемы БД: одна точка, чтобы изменения базы не ломали существующую.

Максимальная применённая версия хранится в `PRAGMA user_version`. Каждый шаг —
функция (conn) -> None, применяемая по порядку. Версия 2 добавляет журнал
действий админа, версия 3 — username и дату регистрации в таблице пользователей,
версия 4 — таблицу банов, версия 5 — флаги функций, версия 6 — акцент
пользователя для карточек, версия 7 — выданные триалы, версия 8 — отметки возвратов
в платежах, версия 9 — баланс пакетов генераций,
версия 10 — ценовые когорты и зафиксированная цена,
версия 11 — команды и бренд-киты B2B-режима; всё остальное создаётся через
`CREATE TABLE IF NOT EXISTS`.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from pathlib import Path

from .db import ClosingConnection

SCHEMA_VERSION = 11

Step = Callable[[sqlite3.Connection], None]


def _audit_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS audit ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " ts TEXT NOT NULL,"
        " admin_id INTEGER NOT NULL,"
        " action TEXT NOT NULL,"
        " target INTEGER,"
        " detail TEXT)"
    )


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {str(row[1]) for row in rows}


def _user_names(conn: sqlite3.Connection) -> None:
    """username и first_seen в users: поиск в админке по нику и дате регистрации.

    На новой базе таблицы ещё нет — создаём её сразу с нужными колонками;
    на старой — добавляем недостающие через ALTER TABLE.
    """
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        " user_id INTEGER PRIMARY KEY,"
        " plan TEXT NOT NULL DEFAULT 'free',"
        " plan_until TEXT,"
        " username TEXT,"
        " first_seen TEXT)"
    )
    columns = _columns(conn, "users")
    if "username" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN username TEXT")
    if "first_seen" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN first_seen TEXT")


def _bans_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS bans ("
        " user_id INTEGER PRIMARY KEY,"
        " ts TEXT NOT NULL,"
        " reason TEXT)"
    )


def _flags_table(conn: sqlite3.Connection) -> None:
    """Таблица флагов; оплата звёздами включена всем, как было до флагов."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS flags ("
        " name TEXT PRIMARY KEY,"
        " percent INTEGER NOT NULL DEFAULT 0,"
        " users TEXT NOT NULL DEFAULT '',"
        " updated TEXT)"
    )
    conn.execute(
        "INSERT INTO flags (name, percent, users) VALUES ('stars', 100, '')"
        " ON CONFLICT(name) DO NOTHING"
    )


def _price_cohorts(conn: sqlite3.Connection) -> None:
    """Когорта эксперимента и индивидуально зафиксированная цена.

    price_lock: раз пользователь заплатил по цене, она для него не растёт —
    храним минимальную цену, которую он когда-либо видел как платящий.
    """
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        " user_id INTEGER PRIMARY KEY,"
        " plan TEXT NOT NULL DEFAULT 'free',"
        " plan_until TEXT,"
        " username TEXT,"
        " first_seen TEXT,"
        " cohort TEXT,"
        " price_lock INTEGER)"
    )
    columns = _columns(conn, "users")
    if "cohort" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN cohort TEXT")
    if "price_lock" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN price_lock INTEGER")


def _pack_credits(conn: sqlite3.Connection) -> None:
    """Баланс разовых генераций: покупка пакетом, списывается при исчерпании лимита."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS pack_credits ("
        " user_id INTEGER PRIMARY KEY,"
        " credits INTEGER NOT NULL DEFAULT 0)"
    )


def _payment_refunds(conn: sqlite3.Connection) -> None:
    """refunded_at в payments: возврат строго один раз на чек."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS payments ("
        " charge_id TEXT PRIMARY KEY,"
        " user_id INTEGER NOT NULL,"
        " stars INTEGER NOT NULL,"
        " days INTEGER NOT NULL,"
        " created_at TEXT NOT NULL,"
        " refunded_at TEXT)"
    )
    columns = _columns(conn, "payments")
    if "refunded_at" not in columns:
        conn.execute("ALTER TABLE payments ADD COLUMN refunded_at TEXT")


def _trials_table(conn: sqlite3.Connection) -> None:
    """Выданные PRO-триалы: один раз на аккаунт, даже после /forget.

    Осознанный tradeoff: таблица не входит в GDPR-стирание, потому что хранит
    только user_id и дату выдачи — без неё триал раздаётся бесконечно.
    """
    conn.execute(
        "CREATE TABLE IF NOT EXISTS trials ("
        " user_id INTEGER PRIMARY KEY,"
        " granted_at TEXT NOT NULL)"
    )


def _brand_table(conn: sqlite3.Connection) -> None:
    """Акцентный цвет пользователя; старые базы живут без него."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS brand ("
        " user_id INTEGER PRIMARY KEY,"
        " accent TEXT NOT NULL,"
        " updated TEXT)"
    )


def _team_tables(conn: sqlite3.Connection) -> None:
    """R6.6: команды с общим счётом и лимитом, приглашения, активное пространство."""
    conn.executescript(
        "CREATE TABLE IF NOT EXISTS teams ("
        " team_id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " name TEXT NOT NULL,"
        " owner_id INTEGER NOT NULL,"
        " created TEXT NOT NULL,"
        " pro_until TEXT,"
        " day_limit INTEGER);"
        "CREATE TABLE IF NOT EXISTS team_members ("
        " team_id INTEGER NOT NULL,"
        " user_id INTEGER NOT NULL,"
        " role TEXT NOT NULL DEFAULT 'member',"
        " added TEXT NOT NULL,"
        " PRIMARY KEY (team_id, user_id));"
        "CREATE TABLE IF NOT EXISTS team_invites ("
        " token TEXT PRIMARY KEY,"
        " team_id INTEGER NOT NULL,"
        " created TEXT NOT NULL);"
        "CREATE TABLE IF NOT EXISTS team_usage ("
        " team_id INTEGER NOT NULL,"
        " day TEXT NOT NULL,"
        " used INTEGER NOT NULL DEFAULT 0,"
        " PRIMARY KEY (team_id, day));"
        "CREATE TABLE IF NOT EXISTS team_active ("
        " user_id INTEGER PRIMARY KEY,"
        " team_id INTEGER NOT NULL);"
        "CREATE TABLE IF NOT EXISTS brand_kits ("
        " kit_id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " owner_kind TEXT NOT NULL,"
        " owner_id INTEGER NOT NULL,"
        " name TEXT NOT NULL,"
        " accent TEXT,"
        " logo TEXT,"
        " template TEXT,"
        " fmt TEXT,"
        " active INTEGER NOT NULL DEFAULT 0,"
        " created TEXT NOT NULL)"
    )


STEPS: dict[int, Step] = {
    2: _audit_table,
    3: _user_names,
    4: _bans_table,
    5: _flags_table,
    6: _brand_table,
    7: _trials_table,
    8: _payment_refunds,
    9: _pack_credits,
    10: _price_cohorts,
    11: _team_tables,
}


def current(path: Path | str) -> int:
    conn = sqlite3.connect(path)
    try:
        return int(conn.execute("PRAGMA user_version").fetchone()[0])
    finally:
        conn.close()


def upgrade(path: Path | str) -> int:
    """Доводит базу до SCHEMA_VERSION и возвращает итоговую версию."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with ClosingConnection(str(path)) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        version = int(conn.execute("PRAGMA user_version").fetchone()[0])
        if version > SCHEMA_VERSION:
            raise RuntimeError(
                f"база новее кода: схема {version}, код понимает {SCHEMA_VERSION}. "
                "Обнови бота."
            )
        for target in range(version + 1, SCHEMA_VERSION + 1):
            step = STEPS.get(target)
            if step is not None:
                step(conn)
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    return SCHEMA_VERSION
