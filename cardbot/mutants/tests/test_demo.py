"""R4.2: первый /start — демо одним тапом, лимит не списывается."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import (
    DEMO_TEXT,
    on_demo,
    on_start,
    onboarding_keyboard,
)
from cardbot.config import Settings
from cardbot.metrics import DEMO, MATERIAL
from cardbot.service import App


class FakeState:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state = None
        self.cleared = False

    async def clear(self) -> None:
        self.cleared = True

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


class FakeMessage:
    def __init__(self, text: str = "/start", user_id: int = 7) -> None:
        self.text = text
        self.from_user = SimpleNamespace(id=user_id, language_code="ru")
        self.chat = SimpleNamespace(id=user_id)
        self.sent: list[tuple[str, object]] = []

    async def answer(self, text: str, reply_markup=None, **kwargs):
        self.sent.append((text, reply_markup))
        return SimpleNamespace(edit_text=self._edit, edit_reply_markup=self._edit)

    async def _edit(self, text: str, **kwargs):
        self.sent.append((text, None))


class FakeCallback:
    def __init__(self, user_id: int = 7) -> None:
        self.data = "demo:run"
        self.from_user = SimpleNamespace(id=user_id, language_code="ru")
        self.message = FakeMessage(user_id=user_id)
        self.answers: list[str] = []

    async def answer(self, text: str = "", **kwargs) -> None:
        self.answers.append(text)


def _app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def _buttons(markup) -> list[str]:
    return [
        button.callback_data
        for row in markup.inline_keyboard
        for button in row
        if button.callback_data
    ]


def _menu_message(sent):
    """Сообщение меню — то, у которого есть клавиатура (новости идут без неё)."""
    for text, markup in sent:
        if markup is not None:
            return text, markup
    raise AssertionError("нет сообщения с клавиатурой")


def test_onboarding_keyboard_adds_the_demo_button(tmp_path):
    app = _app(tmp_path)
    callbacks = _buttons(onboarding_keyboard(app, 7, "ru"))
    assert "demo:run" in callbacks
    assert "menu:carousel" in callbacks
    assert callbacks[-1] == "demo:run"


def test_first_start_offers_the_demo_and_second_does_not(tmp_path):
    app = _app(tmp_path)
    state = FakeState()
    first = FakeMessage()
    asyncio.run(on_start(first, app, state, None))
    text, markup = _menu_message(first.sent)
    assert "demo:run" in _buttons(markup)
    assert "лимит не тратится" in text

    second = FakeMessage()
    asyncio.run(on_start(second, app, state, None))
    text, markup = _menu_message(second.sent)
    assert "demo:run" not in _buttons(markup)


def test_demo_does_not_spend_the_limit(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    before = app.quota.peek(7)
    state = FakeState()
    callback = FakeCallback()
    asyncio.run(on_demo(callback, app, state, None))
    after = app.quota.peek(7)
    assert after.used == before.used
    assert state.data["text"] == DEMO_TEXT
    assert "лимит не тратится" in callback.message.sent[-1][0]
    assert app.metrics.daily()[DEMO] == 1
    assert MATERIAL not in app.metrics.daily()


def test_demo_works_when_the_limit_is_spent(tmp_path):
    app = _app(tmp_path)
    limit = app.settings.free_daily_limit
    for _ in range(limit):
        app.quota.consume(7)
    assert not app.quota.peek(7).allowed
    state = FakeState()
    callback = FakeCallback()
    asyncio.run(on_demo(callback, app, state, None))
    assert state.data["text"] == DEMO_TEXT
    assert "слишком" not in callback.message.sent[-1][0].lower()
