from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

from cardbot.bot import addressed_to_bot, in_group, on_start, quota_key


def _chat(kind: str, chat_id: int = -100):
    return SimpleNamespace(type=kind, id=chat_id)


class _Message:
    def __init__(self, text: str, *, chat=None, reply=None) -> None:
        self.text = text
        self.caption = None
        self.chat = chat or _chat("private", 42)
        self.from_user = SimpleNamespace(id=7, language_code="ru")
        self.reply_to_message = reply
        self.answers: list[str] = []

    async def answer(self, text: str, reply_markup=None) -> None:
        self.answers.append(text)


class _State:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state = None

    async def clear(self) -> None:
        self.data.clear()

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


def _app():
    import tempfile

    settings = SimpleNamespace(
        bot_username="karuselshchik_bot",
        required_channel="",
        admins=set(),
        db_path=Path(tempfile.mkdtemp()) / "test.sqlite3",
    )
    quota = SimpleNamespace(
        peek=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=0, limit=5, remaining=5
        ),
    )
    return SimpleNamespace(
        settings=settings,
        quota=quota,
        metrics=SimpleNamespace(bump_day=lambda kind: None),
        languages=None,
    )


def test_group_detection_and_shared_quota_key():
    private = _Message("/start")
    group = _Message("/start", chat=_chat("supergroup", -100200))

    assert not in_group(private)
    assert quota_key(private) == 7
    assert in_group(group)
    assert quota_key(group) == -100200


def test_group_message_needs_mention_or_reply():
    plain = _Message("просто болтаю", chat=_chat("group"))
    mentioned = _Message("/start@karuselshchik_bot", chat=_chat("group"))
    reply = _Message(
        "сделай",
        chat=_chat("group"),
        reply=SimpleNamespace(from_user=SimpleNamespace(username="karuselshchik_bot")),
    )

    assert not addressed_to_bot(plain, "karuselshchik_bot")
    assert addressed_to_bot(mentioned, "karuselshchik_bot")
    assert addressed_to_bot(reply, "karuselshchik_bot")
    assert addressed_to_bot(_Message("/start"), "karuselshchik_bot")


def test_group_start_without_mention_stays_silent():
    message = _Message("/start", chat=_chat("group"))
    state = _State()

    asyncio.run(on_start(message, _app(), state, None))

    assert message.answers == []
    assert state.state is None


def test_group_start_with_mention_answers():
    message = _Message("/start@karuselshchik_bot", chat=_chat("group"))
    state = _State()

    asyncio.run(on_start(message, _app(), state, None))

    assert message.answers
    assert "карусел" in message.answers[0].lower() or "темы" in message.answers[0].lower()
