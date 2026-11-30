"""Версия схемы БД: одна точка, чтобы изменения базы не ломали существующую.

Максимальная применённая версия хранится в `PRAGMA user_version`. Каждый шаг —
функция (conn) -> None, применяемая по порядку. Версия 2 добавляет журнал
действий админа; всё остальное создаётся через `CREATE TABLE IF NOT EXISTS`.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from pathlib import Path

from .db import ClosingConnection

SCHEMA_VERSION = 2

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


STEPS: dict[int, Step] = {2: _audit_table}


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
