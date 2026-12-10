from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import Flow, _collect_album
from cardbot.handlers import sourceops as botmod


class _Message:
    def __init__(self, message_id: int, caption: str | None) -> None:
        self.message_id = message_id
        self.caption = caption
        self.from_user = SimpleNamespace(id=1, language_code="ru")
        self.answers: list[str] = []

    async def answer(self, text: str, reply_markup=None) -> None:
        self.answers.append(text)


class _State:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state = None

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


def _app() -> SimpleNamespace:
    quota = SimpleNamespace(
        peek=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=0, limit=5, remaining=5
        ),
        consume=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=1, limit=5, remaining=4
        ),
    )
    metrics = SimpleNamespace(bump_day=lambda kind: None)
    return SimpleNamespace(
        extra={},
        quota=quota,
        metrics=metrics,
        settings=SimpleNamespace(locale="ru"),
        languages=None,
        teams=SimpleNamespace(active_team=lambda user_id: None),
        brand=SimpleNamespace(active_kit=lambda kind, owner_id: None),
    )


def test_album_captions_are_joined_in_message_order(monkeypatch):
    monkeypatch.setattr(botmod, "ALBUM_WINDOW", 0.01)
    app = _app()
    state = _State()
    first = _Message(1, "Первая часть про кофе и утро.")
    second = _Message(2, "Вторая часть: зерно, вода, время.")

    async def run() -> None:
        _collect_album(second, app, state, None, "g1")
        _collect_album(first, app, state, None, "g1")
        await asyncio.sleep(0.05)

    asyncio.run(run())

    assert state.data["text"] == (
        "Первая часть про кофе и утро.\n\nВторая часть: зерно, вода, время."
    )
    assert state.state == Flow.theme
    assert app.extra["albums"] == {}
    assert app.extra["album_tasks"] == {}


def test_repeated_caption_is_kept_once(monkeypatch):
    monkeypatch.setattr(botmod, "ALBUM_WINDOW", 0.01)
    app = _app()
    state = _State()
    caption = "Одна и та же подпись под тремя фото альбома."

    async def run() -> None:
        for message_id in (1, 2, 3):
            _collect_album(_Message(message_id, caption), app, state, None, "g2")
        await asyncio.sleep(0.05)

    asyncio.run(run())

    assert state.data["text"] == caption


def test_album_without_captions_asks_for_text(monkeypatch):
    monkeypatch.setattr(botmod, "ALBUM_WINDOW", 0.01)
    app = _app()
    state = _State()
    message = _Message(1, None)

    async def run() -> None:
        _collect_album(message, app, state, None, "g3")
        await asyncio.sleep(0.05)

    asyncio.run(run())

    assert "нет ни подписи" in message.answers[0]
    assert state.data == {}
