"""Соединение sqlite, которое закрывается само на выходе из `with`.

Штатный `with sqlite3.connect(...) as conn` только коммитит транзакцию:
сам файл остаётся открытым до сборки мусора. На длинной серии запросов это
упирается в лимит дескрипторов и в блокировки базы, поэтому все хранилища
создают соединения через ClosingConnection.
"""

from __future__ import annotations

import sqlite3


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc, tb):
        try:
            return super().__exit__(exc_type, exc, tb)
        finally:
            self.close()
