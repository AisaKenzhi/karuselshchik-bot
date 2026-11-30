from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace

from cardbot.bot import on_find, on_history_delete
from cardbot.library import Library

NOW = datetime(2026, 11, 29, 12, tzinfo=UTC)


def _item(lib: Library, user_id: int, title: str, *, dir: str | None = None) -> int:
    return lib.add(user_id, title, "minimal", ["file-1"], dir=dir, now=NOW)


class _Message:
    def __init__(self, user_id: int, text: str = "") -> None:
        self.from_user = SimpleNamespace(id=user_id)
        self.text = text
        self.answers: list[tuple[str, object]] = []
        self.markup_edits: list[object] = []

    async def answer(self, text: str, reply_markup=None) -> None:
        self.answers.append((text, reply_markup))

    async def edit_reply_markup(self, reply_markup=None) -> None:
        self.markup_edits.append(reply_markup)


def test_search_is_case_insensitive_for_cyrillic(tmp_path):
    lib = Library(tmp_path / "bot.db")
    hits = _item(lib, 1, "Как сварить КОФЕ дома")
    _item(lib, 1, "Про чай")
    _item(lib, 2, "Кофе для соседа")

    found = lib.search(1, "кофе")

    assert [item.id for item in found] == [hits]


def test_search_skips_blank_query_and_respects_limit(tmp_path):
    lib = Library(tmp_path / "bot.db")
    for _ in range(3):
        _item(lib, 1, "Кофе")

    assert lib.search(1, "   ") == []
    assert len(lib.search(1, "кофе", limit=2)) == 2


def test_find_lists_only_matches_for_the_caller(tmp_path):
    lib = Library(tmp_path / "bot.db")
    _item(lib, 1, "Кофе утром")
    _item(lib, 2, "Кофе вечером")
    app = SimpleNamespace(library=lib)
    message = _Message(1, "/find кофе")

    asyncio.run(on_find(message, app))

    assert len(message.answers) == 1
    callbacks = [
        button.callback_data
        for row in message.answers[0][1].inline_keyboard
        for button in row
    ]
    assert callbacks == ["hist:s:1", "deli:1"]


def test_find_without_query_explains_usage(tmp_path):
    lib = Library(tmp_path / "bot.db")
    app = SimpleNamespace(library=lib)
    message = _Message(1, "/find")

    asyncio.run(on_find(message, app))

    assert "Напиши слово" in message.answers[0][0]


def test_delete_removes_row_and_files(tmp_path):
    lib = Library(tmp_path / "bot.db")
    folder = tmp_path / "cards" / "one"
    folder.mkdir(parents=True)
    (folder / "01.png").write_bytes(b"png")
    (folder.parent / "one.zip").write_bytes(b"zip")
    item_id = _item(lib, 1, "Кофе", dir=str(folder))
    app = SimpleNamespace(library=lib)
    callback = SimpleNamespace(
        data=f"deli:{item_id}",
        from_user=SimpleNamespace(id=1),
        message=_Message(1),
        answers=[],
    )
    async def answer(text="", show_alert=False):
        callback.answers.append(text)

    callback.answer = answer

    asyncio.run(on_history_delete(callback, app))

    assert lib.get(item_id, 1) is None
    assert not folder.exists()
    assert not (folder.parent / "one.zip").exists()
    assert callback.answers == ["Удалено"]


def test_delete_never_touches_another_users_item(tmp_path):
    lib = Library(tmp_path / "bot.db")
    item_id = _item(lib, 2, "Кофе")
    app = SimpleNamespace(library=lib)
    callback = SimpleNamespace(
        data=f"deli:{item_id}",
        from_user=SimpleNamespace(id=1),
        message=_Message(1),
        answers=[],
    )
    async def answer(text="", show_alert=False):
        callback.answers.append(text)

    callback.answer = answer

    asyncio.run(on_history_delete(callback, app))

    assert lib.get(item_id, 2) is not None
    assert callback.answers == ["Эта карусель уже удалена."]
