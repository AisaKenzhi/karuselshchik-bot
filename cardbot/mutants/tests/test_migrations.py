from __future__ import annotations

import sqlite3
from pathlib import Path

from cardbot.migrations import SCHEMA_VERSION, current, upgrade


def _tables(path: Path) -> set[str]:
    with sqlite3.connect(path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return {row[0] for row in rows}


def test_upgrade_creates_audit_table(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    upgrade(database)
    assert "audit" in _tables(database)


def test_upgrade_from_version_one_adds_audit_table(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute("PRAGMA user_version = 1")
    assert current(database) == 1
    assert upgrade(database) == SCHEMA_VERSION
    assert current(database) == SCHEMA_VERSION
    assert "audit" in _tables(database)


def test_audit_table_accepts_a_row(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    upgrade(database)
    with sqlite3.connect(database) as conn:
        conn.execute(
            "INSERT INTO audit (ts, admin_id, action, target, detail)"
            " VALUES ('2026-11-30T00:00:00+00:00', 1, 'pro', 20, '30 дней')"
        )
        row = conn.execute("SELECT admin_id, action, target FROM audit").fetchone()
    assert row == (1, "pro", 20)


def test_upgrade_adds_user_names_to_old_users_table(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute(
            "CREATE TABLE users (user_id INTEGER PRIMARY KEY, plan TEXT NOT NULL,"
            " plan_until TEXT)"
        )
        conn.execute("INSERT INTO users (user_id, plan) VALUES (5, 'free')")
        conn.execute("PRAGMA user_version = 2")
    upgrade(database)
    with sqlite3.connect(database) as conn:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
        assert {"username", "first_seen"} <= columns
        assert conn.execute("SELECT plan FROM users WHERE user_id = 5").fetchone() == ("free",)


def test_upgrade_keeps_existing_data(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute("CREATE TABLE usage (user_id INTEGER PRIMARY KEY, day TEXT)")
        conn.execute("INSERT INTO usage (user_id, day) VALUES (7, '2026-11-29')")
        conn.execute("PRAGMA user_version = 1")
    upgrade(database)
    with sqlite3.connect(database) as conn:
        assert conn.execute("SELECT user_id FROM usage").fetchone() == (7,)
