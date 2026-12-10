"""Соединение sqlite, которое закрывается само на выходе из `with`.

Штатный `with sqlite3.connect(...) as conn` только коммитит транзакцию:
сам файл остаётся открытым до сборки мусора. На длинной серии запросов это
упирается в лимит дескрипторов и в блокировки базы, поэтому все хранилища
создают соединения через ClosingConnection.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

BUSY_MS = 5000

# Тип ошибки хранилища экспортируем из тонкого слоя: обработчикам не нужно
# знать, что сейчас под ним sqlite, а завтра может быть другой backend.
DatabaseError = sqlite3.Error


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc, tb):
        try:
            return super().__exit__(exc_type, exc, tb)
        finally:
            self.close()


def open_db(path: Path | str, *, timeout: float = 10.0) -> sqlite3.Connection:
    """Соединение с настройками под несколько писателей и частые чтения.

    WAL — читатели не ждут писателя; busy_timeout вместо мгновенной ошибки
    «database is locked» при короткой конкуренции; synchronous=NORMAL —
    дешевле fsync и на WAL не теряет подтверждённые коммиты при падении
    процесса (только при отключении питания).
    """
    conn = sqlite3.connect(
        path, timeout=timeout, isolation_level=None, factory=ClosingConnection
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(f"PRAGMA busy_timeout={BUSY_MS}")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn
