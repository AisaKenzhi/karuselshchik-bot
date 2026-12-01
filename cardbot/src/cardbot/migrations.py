"""Версия схемы БД: одна точка, чтобы изменения базы не ломали существующую.

Максимальная применённая версия хранится в `PRAGMA user_version`. Каждый шаг —
функция (conn) -> None, применяемая по порядку. Версия 2 добавляет журнал
действий админа, версия 3 — username и дату регистрации в таблице пользователей,
версия 4 — таблицу банов, версия 5 — флаги функций, версия 6 — акцент
пользователя для карточек; всё остальное создаётся через
`CREATE TABLE IF NOT EXISTS`.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from pathlib import Path

from .db import ClosingConnection

SCHEMA_VERSION = 6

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


def _brand_table(conn: sqlite3.Connection) -> None:
    """Акцентный цвет пользователя; старые базы живут без него."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS brand ("
        " user_id INTEGER PRIMARY KEY,"
        " accent TEXT NOT NULL,"
        " updated TEXT)"
    )


STEPS: dict[int, Step] = {
    2: _audit_table,
    3: _user_names,
    4: _bans_table,
    5: _flags_table,
    6: _brand_table,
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
