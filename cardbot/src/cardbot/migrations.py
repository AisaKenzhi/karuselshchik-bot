"""Версия схемы БД: одна точка, чтобы изменения базы не ломали существующую.

Максимальная применённая версия хранится в `PRAGMA user_version`. Каждый шаг —
функция (conn) -> None, применяемая по порядку. Сейчас шагов нет: все таблицы
создаются через `CREATE TABLE IF NOT EXISTS`, версия 1 — базовая точка отсчёта,
от которой пойдут будущие изменения.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from pathlib import Path

from .db import ClosingConnection

SCHEMA_VERSION = 1

Step = Callable[[sqlite3.Connection], None]

STEPS: dict[int, Step] = {}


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
