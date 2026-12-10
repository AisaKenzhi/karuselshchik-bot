from __future__ import annotations

import asyncio
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from cardbot.backup import backup_database, prune_backups, run_backups


def _db(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE usage (user_id INTEGER PRIMARY KEY, day TEXT)")
        conn.execute("INSERT INTO usage (user_id, day) VALUES (7, '2026-11-30')")
    return path


NOW = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def test_backup_creates_a_compressed_snapshot(tmp_path):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"

    snapshot = backup_database(database, folder, now=NOW)

    assert snapshot.name == "cardbot-20261130-120000.sqlite3.gz"
    assert snapshot.exists()
    assert b"SQLite format 3" in __import__("gzip").decompress(snapshot.read_bytes())


def test_snapshot_holds_current_data(tmp_path):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    snapshot = backup_database(database, tmp_path / "backups", now=NOW)
    raw = tmp_path / "restored.sqlite3"
    raw.write_bytes(__import__("gzip").decompress(snapshot.read_bytes()))

    with sqlite3.connect(raw) as conn:
        assert conn.execute("SELECT user_id FROM usage").fetchone() == (7,)


def test_missing_database_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        backup_database(tmp_path / "nope.sqlite3", tmp_path / "backups")


def test_keeps_only_the_requested_number(tmp_path):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"
    for hour in range(5):
        backup_database(database, folder, keep=3, now=NOW + timedelta(hours=hour))

    left = sorted(folder.glob("cardbot-*.sqlite3.gz"))

    assert len(left) == 3
    assert left[-1].name == "cardbot-20261130-160000.sqlite3.gz"


def test_prune_rejects_zero(tmp_path):
    with pytest.raises(ValueError):
        prune_backups(tmp_path, keep=0)


def test_prune_on_missing_folder_returns_empty(tmp_path):
    assert prune_backups(tmp_path / "missing", keep=2) == []


def test_temporary_file_is_removed(tmp_path):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"

    backup_database(database, folder, now=NOW)

    assert list(folder.glob(".*tmp")) == []


def test_background_loop_writes_and_survives_errors(tmp_path, monkeypatch):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"
    calls: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        calls.append(seconds)
        raise asyncio.CancelledError

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(run_backups(database, folder, interval=123, keep=2))

    assert calls == [123]
    assert len(list(folder.glob("cardbot-*.sqlite3.gz"))) == 1


def test_background_loop_logs_a_failed_backup(tmp_path, monkeypatch, caplog):
    folder = tmp_path / "backups"
    calls: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        calls.append(seconds)
        raise asyncio.CancelledError

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(run_backups(tmp_path / "nope.sqlite3", folder, interval=1))

    assert calls == [1]
    assert list(folder.glob("cardbot-*.sqlite3.gz")) == []


def test_background_loop_uploads_offsite_copy_when_configured(tmp_path, monkeypatch):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"
    calls: list[tuple[str, object]] = []

    monkeypatch.setattr(
        "cardbot.offsite.target_from_env",
        lambda remote: calls.append(("target", remote)) or "remote-target",
    )
    monkeypatch.setattr(
        "cardbot.offsite.upload_backup",
        lambda path, target, key: calls.append(("upload", target)),
    )
    monkeypatch.setattr(
        "cardbot.offsite.prune_remote",
        lambda target: calls.append(("prune", target)),
    )

    async def fake_sleep(seconds: float) -> None:
        raise asyncio.CancelledError

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(
            run_backups(
                database,
                folder,
                interval=1,
                offsite_remote="crypt:backups",
                offsite_key="key",
            )
        )

    assert calls == [
        ("target", "crypt:backups"),
        ("upload", "remote-target"),
        ("prune", "remote-target"),
    ]


def test_offsite_network_failure_does_not_kill_backup_loop(tmp_path, monkeypatch):
    database = _db(tmp_path / "d" / "cardbot.sqlite3")
    folder = tmp_path / "backups"

    monkeypatch.setattr("cardbot.offsite.target_from_env", lambda remote: "remote-target")

    def broken_upload(path, target, key):
        raise OSError("network is down")

    monkeypatch.setattr("cardbot.offsite.upload_backup", broken_upload)

    async def fake_sleep(seconds: float) -> None:
        raise asyncio.CancelledError

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(
            run_backups(
                database,
                folder,
                interval=1,
                offsite_remote="crypt:backups",
                offsite_key="key",
            )
        )

    assert list(folder.glob("cardbot-*.sqlite3.gz")), "локальная копия обязана остаться"
