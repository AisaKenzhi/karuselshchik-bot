from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import Flow, on_share, on_start
from cardbot.share import MAX_START_PAYLOAD, decode_share_text, encode_share_text


class _Message:
    def __init__(self, text: str = "") -> None:
        self.from_user = SimpleNamespace(id=1, language_code="ru")
        self.text = text
        self.caption = None
        self.reply_to_message = None
        self.answers: list[str] = []

    async def answer(self, text: str, reply_markup=None, parse_mode=None) -> None:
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


def _app() -> SimpleNamespace:
    quota = SimpleNamespace(
        peek=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=0, limit=5, remaining=5
        ),
        consume=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=1, limit=5, remaining=4
        ),
    )
    settings = SimpleNamespace(
        bot_username="karuselshchik_bot",
        required_channel="",
        min_source_chars=40,
        max_upload_mb=20,
        admins=set(),
    )
    return SimpleNamespace(
        settings=settings,
        quota=quota,
        metrics=SimpleNamespace(bump_day=lambda kind: None),
        languages=None,
        referrals=None,
        payments=None,
        teams=SimpleNamespace(active_team=lambda user_id: None),
        brand=SimpleNamespace(active_kit=lambda kind, owner_id: None),
    )


def test_short_text_roundtrip_fits_payload():
    payload = encode_share_text("Coffee tastes better with very fresh beans.")

    assert payload is not None and len(payload) <= MAX_START_PAYLOAD
    assert decode_share_text(payload) == "Coffee tastes better with very fresh beans."


def test_long_text_has_no_payload():
    assert encode_share_text("к" * 200) is None
    assert encode_share_text("   ") is None


def test_broken_payload_decodes_to_none():
    assert decode_share_text("text_$$$$") is None
    assert decode_share_text("text__w") is None  # валидный base64, но не UTF-8
    assert decode_share_text("other_abc") is None


def test_start_with_text_payload_opens_theme_step():
    text = "Coffee tastes better with very fresh beans."
    payload = encode_share_text(text)
    message = _Message(f"/start {payload}")
    state = _State()

    asyncio.run(on_start(message, _app(), state, None))

    assert state.state == Flow.theme
    assert state.data["text"] == text


def test_start_with_broken_text_payload_explains():
    message = _Message("/start text_!!!!")
    state = _State()

    asyncio.run(on_start(message, _app(), state, None))

    assert state.state is None
    assert "не больше" in message.answers[0]


def test_share_builds_link_for_short_text():
    message = _Message("/share Coffee, water, time and patience.")
    asyncio.run(on_share(message, _app()))

    assert "https://t.me/karuselshchik_bot?start=text_" in message.answers[0]


def test_share_refuses_long_text():
    message = _Message("/share " + "кофе " * 60)
    asyncio.run(on_share(message, _app()))

    assert "64 символов" in message.answers[0]
