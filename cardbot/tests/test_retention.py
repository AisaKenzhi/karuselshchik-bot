"""Автоочистка: старые карусели, папки-сироты и лишние бэкапы уходят сами."""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta

from cardbot.config import Settings
from cardbot.library import Library
from cardbot.retention import purge_all, purge_library, purge_orphans


def _settings(tmp_path) -> Settings:
    return Settings(data_dir=tmp_path / "data", bot_username="carouselbot")


def _carousel(library: Library, root, user_id: int, created: datetime) -> tuple[int, object]:
    folder = root / str(user_id) / f"c{user_id}{created:%d%H%M}"
    folder.mkdir(parents=True)
    (folder / "1.png").write_bytes(b"png")
    item_id = library.add(
        user_id, "заметка", "dark", ["file"], dir=str(folder), now=created
    )
    return item_id, folder


def test_old_carousels_are_deleted_with_files(tmp_path):
    settings = _settings(tmp_path)
    library = Library(settings.db_path)
    old_id, old_folder = _carousel(
        library, settings.library_dir, 5, datetime.now(UTC) - timedelta(days=45)
    )
    fresh_id, fresh_folder = _carousel(
        library, settings.library_dir, 5, datetime.now(UTC) - timedelta(days=2)
    )

    removed = purge_library(library, settings.library_dir, ttl_days=30)

    assert removed == [old_id]
    assert not old_folder.exists()
    assert fresh_folder.exists()
    assert library.get(fresh_id, 5) is not None


def test_ttl_must_be_at_least_a_day(tmp_path):
    library = Library(tmp_path / "db.sqlite3")
    try:
        purge_library(library, tmp_path, ttl_days=0)
    except ValueError as exc:
        assert "ttl_days" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("ожидали ValueError")


def test_orphan_folders_older_than_ttl_are_removed(tmp_path):
    root = tmp_path / "library"
    orphan = root / "7" / "deadbeef"
    orphan.mkdir(parents=True)
    (orphan / "1.png").write_bytes(b"png")
    stamp = (datetime.now(UTC) - timedelta(days=40)).timestamp()
    os.utime(orphan, (stamp, stamp))
    fresh = root / "7" / "fresh"
    fresh.mkdir()
    (fresh / "1.png").write_bytes(b"png")

    removed = purge_orphans(root, set(), ttl_days=30)

    assert removed == [orphan]
    assert not orphan.exists()
    assert fresh.exists()


def test_purge_all_trims_library_work_and_backups(tmp_path):
    settings = _settings(tmp_path)
    library = Library(settings.db_path)
    old_id, old_folder = _carousel(
        library, settings.library_dir, 9, datetime.now(UTC) - timedelta(days=90)
    )

    work = settings.work_dir / "leftover"
    work.mkdir(parents=True)
    stamp = (datetime.now(UTC) - timedelta(days=2)).timestamp()
    os.utime(work, (stamp, stamp))

    backups = settings.data_dir / "backups"
    backups.mkdir(parents=True)
    for index in range(10):
        (backups / f"cardbot-2026010{index}-000000.sqlite3.gz").write_bytes(b"gz")

    counts = purge_all(library, settings)

    assert counts["library"] == 1
    assert counts["work"] == 1
    assert len(list(backups.iterdir())) == settings.backup_keep
    assert not old_folder.exists()
    assert library.get(old_id, 9) is None
