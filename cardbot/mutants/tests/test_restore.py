from __future__ import annotations

import gzip
import sqlite3
from pathlib import Path

import pytest

from cardbot.backup import backup_database
from cardbot.quota import QuotaStore
from cardbot.restore import RestoreError, check, latest_backup, restore, unpack


def _db_with_user(path: Path, user_id: int = 7) -> Path:
    store = QuotaStore(path, free_limit=5, pro_limit=200)
    store.touch(user_id, "ivan")
    store.consume(user_id, now=None)
    return path


def test_unpack_check_and_restore_roundtrip(tmp_path):
    database = _db_with_user(tmp_path / "d" / "cardbot.sqlite3")
    snapshot = backup_database(database, tmp_path / "d" / "backups")
    database.unlink()

    restore(snapshot, database, force=True)

    store = QuotaStore(database, free_limit=5, pro_limit=200)
    assert store.username(7) == "ivan"
    assert store.used_today(7) == 1


def test_restore_refuses_to_overwrite_without_force(tmp_path):
    database = _db_with_user(tmp_path / "d" / "cardbot.sqlite3")
    snapshot = backup_database(database, tmp_path / "d" / "backups")

    with pytest.raises(RestoreError):
        restore(snapshot, database)

    store = QuotaStore(database, free_limit=5, pro_limit=200)
    assert store.username(7) == "ivan"


def test_unpack_reports_broken_gzip(tmp_path):
    broken = tmp_path / "broken.sqlite3.gz"
    broken.write_bytes(b"not gzip at all")

    with pytest.raises(RestoreError):
        unpack(broken, tmp_path / "out.sqlite3")

    assert not (tmp_path / "out.sqlite3").exists()


def test_check_rejects_a_non_database(tmp_path):
    fake = tmp_path / "fake.sqlite3"
    fake.write_bytes(b"hello" * 100)

    with pytest.raises(RestoreError):
        check(fake)


def test_unpack_missing_snapshot(tmp_path):
    with pytest.raises(RestoreError):
        unpack(tmp_path / "nope.gz", tmp_path / "out.sqlite3")


def test_latest_backup_picks_newest_file(tmp_path):
    folder = tmp_path / "backups"
    folder.mkdir()
    (folder / "cardbot-20260101-000000.sqlite3.gz").write_bytes(b"")
    (folder / "cardbot-20260202-000000.sqlite3.gz").write_bytes(b"")
    (folder / "notes.txt").write_text("ignore me")

    assert latest_backup(folder).name == "cardbot-20260202-000000.sqlite3.gz"
    assert latest_backup(tmp_path / "missing") is None


def test_restore_removes_stale_wal(tmp_path):
    database = _db_with_user(tmp_path / "d" / "cardbot.sqlite3")
    snapshot = backup_database(database, tmp_path / "d" / "backups")
    wal = database.with_suffix(database.suffix + "-wal")
    wal.write_bytes(b"stale")

    restore(snapshot, database, force=True)

    assert not wal.exists()
    with sqlite3.connect(database) as conn:
        assert conn.execute("PRAGMA integrity_check").fetchone() == ("ok",)


def test_snapshot_is_gzip(tmp_path):
    database = _db_with_user(tmp_path / "d" / "cardbot.sqlite3")

    snapshot = backup_database(database, tmp_path / "d" / "backups")

    with gzip.open(snapshot, "rb") as handle:
        assert handle.read(16).startswith(b"SQLite format 3")
