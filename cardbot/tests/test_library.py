from __future__ import annotations

import sqlite3
import zipfile
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from cardbot.bot import _purge_history, _zip_item, history_keyboard
from cardbot.library import Library

MOMENT = datetime(2026, 11, 29, tzinfo=UTC)


def _item(lib: Library, user_id: int, moment: datetime, *, dir: str | None = None) -> int:
    return lib.add(
        user_id,
        "Заголовок карусели",
        "minimal",
        ["file-1", "file-2"],
        dir=dir,
        now=moment,
    )


def test_old_database_gets_new_columns(tmp_path):
    db = tmp_path / "old.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        "CREATE TABLE items (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,"
        " title TEXT NOT NULL, theme TEXT NOT NULL, file_ids TEXT NOT NULL,"
        " created_at TEXT NOT NULL);"
    )
    conn.execute(
        "INSERT INTO items (user_id, title, theme, file_ids, created_at) "
        "VALUES (1, 'старая', 'dark', '[]', '2026-01-01T00:00:00+00:00')"
    )
    conn.commit()
    conn.close()

    lib = Library(db)
    kept = lib.recent(1)
    assert len(kept) == 1
    assert kept[0].claimed is False and kept[0].reminded is False and kept[0].dir is None
    lib.mark_claimed(kept[0].id, 1)
    assert lib.get(kept[0].id, 1).claimed is True


def test_older_than_keeps_only_the_last_items(tmp_path):
    lib = Library(tmp_path / "bot.db")
    ids = [_item(lib, 1, MOMENT) for _ in range(25)]
    assert [item.id for item in lib.older_than(1, 20)] == list(reversed(ids[:5]))
    assert len(lib.recent(1, 20)) == 20


def test_purge_history_removes_files_and_rows(tmp_path):
    lib = Library(tmp_path / "bot.db")
    app = SimpleNamespace(library=lib)
    folders = []
    for _ in range(22):
        folder = tmp_path / f"c{len(folders)}"
        folder.mkdir()
        (folder / "01.png").write_bytes(b"png")
        folders.append(folder)
        _item(lib, 1, MOMENT, dir=str(folder))

    _purge_history(app, 1, keep=20)

    assert len(lib.recent(1, 100)) == 20
    assert not folders[0].exists() and not folders[1].exists()
    assert folders[-1].exists()


def test_due_reminders_respects_age_and_claimed(tmp_path):
    lib = Library(tmp_path / "bot.db")
    now = datetime(2026, 11, 29, 12, tzinfo=UTC)
    old = _item(lib, 1, now - timedelta(hours=25))
    fresh = _item(lib, 1, now - timedelta(hours=1))
    claimed = _item(lib, 2, now - timedelta(hours=30))
    lib.mark_claimed(claimed, 2)

    due = lib.due_reminders(age_hours=24, now=now)
    assert [item.id for item in due] == [old]
    lib.mark_reminded(old)
    assert lib.due_reminders(age_hours=24, now=now) == []
    assert fresh != old


def test_zip_contains_all_cards(tmp_path):
    lib = Library(tmp_path / "bot.db")
    folder = tmp_path / "cards"
    folder.mkdir()
    for name in ("01.png", "02.png", "notes.txt"):
        (folder / name).write_bytes(b"x")
    item_id = _item(lib, 1, MOMENT, dir=str(folder))
    archive = _zip_item(lib.get(item_id, 1))
    assert archive is not None
    with zipfile.ZipFile(archive) as bundle:
        assert sorted(bundle.namelist()) == ["01.png", "02.png"]


def test_zip_without_files_returns_none(tmp_path):
    lib = Library(tmp_path / "bot.db")
    item_id = _item(lib, 1, MOMENT, dir=str(tmp_path / "gone"))
    assert _zip_item(lib.get(item_id, 1)) is None


def test_history_keyboard_has_send_and_zip(tmp_path):
    lib = Library(tmp_path / "bot.db")
    item_id = _item(lib, 1, MOMENT)
    markup = history_keyboard(lib.recent(1))
    data = [button.callback_data for row in markup.inline_keyboard for button in row]
    assert data == [f"hist:s:{item_id}", f"hist:z:{item_id}"]
