"""R2.8: три варианта заголовка кнопками и свой заголовок до 80 символов."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import (
    Flow,
    on_title_next,
    on_title_own,
    on_title_text,
    title_keyboard,
    title_prompt,
)
from cardbot.handlers import titles as botmod
from cardbot.textsplit import TITLE_LIMIT, build_deck, custom_title, title_variants

TEXT = (
    "Почему твои карусели не дочитывают до конца\n\n"
    "Первая причина — первый слайд не даёт повода остаться, и читатель уходит. "
    "Вторая причина в том, что текст на карточках слишком длинный. "
    "Третья причина — нет финального призыва, и человек просто закрывает ленту."
)


class FakeState:
    def __init__(self, data: dict | None = None) -> None:
        self.data = dict(data or {})
        self.state = None

    async def get_data(self) -> dict:
        return dict(self.data)

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


class FakeMessage:
    def __init__(self) -> None:
        self.texts: list[str] = []
        self.text = ""
        self.from_user = SimpleNamespace(id=7)

    async def edit_text(self, text: str, reply_markup=None) -> None:
        self.texts.append(text)

    async def answer(self, text: str, **kwargs) -> None:
        self.texts.append(text)


class FakeCallback:
    def __init__(self) -> None:
        self.data = ""
        self.from_user = SimpleNamespace(id=7)
        self.message = FakeMessage()
        self.answers: list[str] = []

    async def answer(self, text: str = "", **kwargs) -> None:
        self.answers.append(text)


def test_three_distinct_title_variants():
    variants = title_variants(TEXT)
    assert len(variants) == 3
    assert len(set(variants)) == 3
    assert variants[0] == build_deck(TEXT).title


def test_dry_variant_changes_first_card_title():
    variants = title_variants(TEXT)
    deck = build_deck(TEXT, title=variants[1])
    assert deck.title == variants[1]
    assert deck.slides[0].title == variants[1]


def test_custom_title_short_is_kept_as_is():
    title, truncated = custom_title("  Свой   заголовок\nв две строки ")
    assert title == "Свой заголовок в две строки"
    assert truncated is False


def test_custom_title_is_cut_at_eighty_with_ellipsis():
    long_text = "слово " * 30
    title, truncated = custom_title(long_text)
    assert truncated is True
    assert len(title) <= TITLE_LIMIT
    assert title.endswith("…")


def test_title_keyboard_has_this_next_and_own():
    callbacks = [
        button.callback_data
        for row in title_keyboard().inline_keyboard
        for button in row
        if button.callback_data
    ]
    assert callbacks == ["title:take", "title:next", "title:own"]


def test_title_prompt_marks_current_variant():
    variants = ["Первый", "Второй", "Третий"]
    assert "▶ 1. Первый" in title_prompt(variants, 0)
    assert "▶ 3. Третий" in title_prompt(variants, 2)


def test_next_button_cycles_through_variants():
    state = FakeState({"title_variants": ["Первый", "Второй", "Третий"], "title_index": 0})
    callback = FakeCallback()

    asyncio.run(on_title_next(callback, state, object()))
    assert state.data["title_index"] == 1
    assert "▶ 2. Второй" in callback.message.texts[-1]

    asyncio.run(on_title_next(callback, state, object()))
    asyncio.run(on_title_next(callback, state, object()))
    assert state.data["title_index"] == 0


def test_own_button_asks_for_a_title_under_eighty():
    state = FakeState({"title_variants": ["Первый"]})
    callback = FakeCallback()

    asyncio.run(on_title_own(callback, state, object()))
    assert state.state == Flow.title
    assert "80" in callback.message.texts[-1]


def test_custom_title_is_truncated_and_rendered(monkeypatch):
    calls = []

    async def fake_render(message, app, state, user_id, data, title):
        calls.append(title)

    monkeypatch.setattr(botmod, "_render_carousel", fake_render)
    message = FakeMessage()
    message.text = "Очень длинный свой заголовок " * 6
    state = FakeState({"text": TEXT})

    asyncio.run(on_title_text(message, object(), state))
    assert calls and len(calls[0]) <= TITLE_LIMIT
    assert calls[0].endswith("…")
    assert any("80" in text for text in message.texts)
