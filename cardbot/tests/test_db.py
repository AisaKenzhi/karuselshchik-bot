"""Общее соединение sqlite: WAL, busy_timeout, synchronous и серия операций подряд."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

import pytest

from cardbot.db import BUSY_MS, open_db
from cardbot.quota import PRO, QuotaStore


def test_open_db_sets_wal_busy_timeout_and_synchronous(tmp_path: Path) -> None:
    with open_db(tmp_path / "x.sqlite3") as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == BUSY_MS
        # PRAGMA synchronous: 1 = NORMAL
        assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1


def test_open_db_closes_connection_on_exit(tmp_path: Path) -> None:
    with open_db(tmp_path / "x.sqlite3") as conn:
        conn.execute("CREATE TABLE t (n INTEGER)")
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_quota_survives_a_thousand_writes_without_lock(tmp_path: Path) -> None:
    """Приёмка R8.10: 1000 списаний подряд идут без «database is locked»."""
    store = QuotaStore(tmp_path / "quota.sqlite3", free_limit=5, pro_limit=1000)
    store.set_plan(1, PRO)

    started = time.monotonic()
    for _ in range(1000):
        assert store.consume(1).allowed
    elapsed = time.monotonic() - started

    assert store.used_today(1) == 1000
    # Щедрый потолок: на медленной машине тест не должен падать из-за скорости.
    assert elapsed < 120, f"1000 списаний заняли {elapsed:.1f} с"
