from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from types import SimpleNamespace

from aiogram.types import InputMediaDocument, InputMediaPhoto

from cardbot import healthcheck
from cardbot.bot import DOC_PREFIX, _media_for, _remembered_id
from cardbot.service import purge_work


def test_purge_work_removes_only_old_entries(tmp_path: Path):
    root = tmp_path / "work"
    root.mkdir()
    old = root / "1-circle"
    old.mkdir()
    fresh = root / "2-circle"
    fresh.mkdir()
    stray = root / "notes.txt"
    stray.write_text("x", encoding="utf-8")
    moment = time.time()
    for path in (old, stray):
        os.utime(path, (moment - 8 * 3600, moment - 8 * 3600))
    os.utime(fresh, (moment, moment))

    removed = purge_work(root, ttl_hours=6, now=moment)

    assert sorted(path.name for path in removed) == ["1-circle", "notes.txt"]
    assert not old.exists()
    assert not stray.exists()
    assert fresh.exists()


def test_purge_work_ignores_missing_root(tmp_path: Path):
    assert purge_work(tmp_path / "nope", ttl_hours=1) == []


def _database(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / "cardbot.sqlite3"
    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS t (id INTEGER)")
    return path


def test_healthcheck_passes_on_a_healthy_directory(tmp_path: Path, monkeypatch):
    root = tmp_path / "data"
    _database(root)
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: "/usr/bin/ffmpeg")
    assert healthcheck.check(root) == []


def test_healthcheck_reports_missing_database(tmp_path: Path, monkeypatch):
    root = tmp_path / "data"
    root.mkdir()
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: "/usr/bin/ffmpeg")
    assert any("нет базы" in problem for problem in healthcheck.check(root))


def test_healthcheck_reports_missing_ffmpeg(tmp_path: Path, monkeypatch):
    root = tmp_path / "data"
    _database(root)
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: None)
    problems = healthcheck.check(root)
    assert any("ffmpeg" in problem for problem in problems)


def test_healthcheck_reports_low_disk_space(tmp_path: Path, monkeypatch):
    root = tmp_path / "data"
    _database(root)
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: "/usr/bin/ffmpeg")

    def fake_usage(path):
        return SimpleNamespace(total=1, used=1, free=1024)

    monkeypatch.setattr(healthcheck.shutil, "disk_usage", fake_usage)
    assert any("мало места" in problem for problem in healthcheck.check(root))


def test_album_is_photos_by_default_and_documents_on_demand(tmp_path: Path):
    first = tmp_path / "1.png"
    second = tmp_path / "2.png"
    for path in (first, second):
        path.write_bytes(b"\x89PNG\r\n")

    photos = _media_for((first, second), as_documents=False)
    documents = _media_for((first, second), as_documents=True)

    assert all(isinstance(item, InputMediaPhoto) for item in photos)
    assert all(isinstance(item, InputMediaDocument) for item in documents)


def test_remembered_id_marks_documents():
    photo = SimpleNamespace(photo=[SimpleNamespace(file_id="AgAC-photo")])
    document = SimpleNamespace(photo=None, document=SimpleNamespace(file_id="BQAC-doc"))
    assert _remembered_id(photo) == "AgAC-photo"
    assert _remembered_id(document) == f"{DOC_PREFIX}BQAC-doc"
