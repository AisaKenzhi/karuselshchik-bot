"""R2.9: переделать одну карточку, не трогая остальные."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from cardbot.bot import _redo_card
from cardbot.cards.render import render_deck, render_slide
from cardbot.config import Settings
from cardbot.library import Library
from cardbot.service import App
from cardbot.textsplit import build_deck, deck_to_dict

TEXT = (
    "Как перестать откладывать утренние дела\n\n"
    "Первое правило — начать с самого мелкого шага, чтобы тело не успело испугаться. "
    "Второе правило — убрать телефон в другую комнату на первые двадцать минут. "
    "Третье правило — записать результат, чтобы завтра было с чем сравнить."
)


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            min_source_chars=180,
            required_channel="",
        )
    )


def test_render_one_card_keeps_neighbours_identical(tmp_path: Path):
    deck = build_deck(TEXT)
    paths = render_deck(deck, tmp_path / "deck", theme="minimal")
    before = {path.name: path.read_bytes() for path in paths}

    render_slide(deck, tmp_path / "deck", 2, theme="minimal", body_size=None)

    assert paths[0].read_bytes() == before["card_01.png"]
    assert paths[2].read_bytes() == before["card_03.png"]
    with Image.open(paths[1]) as image:
        assert image.size == (1080, 1350)


def test_cached_carousel_still_lands_in_work_dir(tmp_path: Path):
    from cardbot.service import build_carousel

    first = tmp_path / "one"
    second = tmp_path / "two"
    for out in (first, second):
        result = build_carousel(
            TEXT, out_dir=out, theme="minimal", cache_dir=tmp_path / "cache"
        )
        assert all(path.exists() and path.parent == out for path in result.paths)


def test_library_replace_file_id_keeps_the_rest(tmp_path: Path):
    library = Library(tmp_path / "lib.sqlite3")
    item_id = library.add(7, "Карусель", "minimal", ("a", "b", "c"))

    assert library.replace_file_id(item_id, 7, 1, "new")
    assert library.get(item_id, 7).file_ids == ("a", "new", "c")
    assert not library.replace_file_id(item_id, 7, 5, "x")
    assert not library.replace_file_id(item_id, 9, 1, "x")


class FakeRedoMessage:
    def __init__(self) -> None:
        self.from_user = SimpleNamespace(id=7)
        self.texts: list[str] = []
        self.photos: list[Path] = []

    async def answer(self, text: str, **kwargs) -> None:
        self.texts.append(text)

    async def answer_photo(self, photo, **kwargs):
        self.photos.append(Path(photo.path))
        return SimpleNamespace(document=None, photo=[SimpleNamespace(file_id="fresh")])


def test_redo_card_updates_one_file_id_and_keeps_others(app, tmp_path: Path):
    deck = build_deck(TEXT)
    folder = tmp_path / "cards"
    render_deck(deck, folder, theme="minimal")
    layout = deck_to_dict(deck)
    layout["size"] = [1080, 1350]
    layout["body_size"] = None
    (folder / "deck.json").write_text(json.dumps(layout, ensure_ascii=False), encoding="utf-8")

    item_id = app.library.add(
        7, deck.title, "minimal", ("one", "two", "three"), dir=str(folder)
    )
    message = FakeRedoMessage()
    data = {"redo_item": item_id, "redo_total": 3, "redo_index": 2}

    asyncio.run(_redo_card(message, app, data, 2, "Новый текст второй карточки"))

    stored = app.library.get(item_id, 7)
    assert stored.file_ids == ("one", "fresh", "three")
    assert message.photos and message.photos[0].name == "card_02.png"
    assert "Карточка 2 переделана" in message.texts[-1]
    saved = json.loads((folder / "deck.json").read_text(encoding="utf-8"))
    assert saved["slides"][1]["body"] == "Новый текст второй карточки"
    assert saved["slides"][0]["title"] == deck.slides[0].title


def test_cover_redo_accepts_new_title(app, tmp_path: Path):
    deck = build_deck(TEXT)
    folder = tmp_path / "cards"
    render_deck(deck, folder, theme="minimal")
    layout = deck_to_dict(deck)
    layout["size"] = [1080, 1350]
    layout["body_size"] = None
    (folder / "deck.json").write_text(json.dumps(layout), encoding="utf-8")
    item_id = app.library.add(7, deck.title, "minimal", ("a", "b", "c"), dir=str(folder))

    message = FakeRedoMessage()
    asyncio.run(
        _redo_card(message, app, {"redo_item": item_id}, 1, "Свой свежий заголовок")
    )

    saved = json.loads((folder / "deck.json").read_text(encoding="utf-8"))
    assert saved["slides"][0]["title"] == "Свой свежий заголовок"
