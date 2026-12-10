from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import GetChatMember

from cardbot.bot import _require_subscription
from cardbot.config import Settings
from cardbot.service import App
from cardbot.subscription import is_subscribed


class FakeMember:
    def __init__(self, status: str) -> None:
        self.status = status


class FakeBot:
    def __init__(self, status: str = "", error: Exception | None = None) -> None:
        self.status = status
        self.error = error
        self.calls: list[tuple[str, int]] = []

    async def get_chat_member(self, chat_id: str, user_id: int) -> FakeMember:
        self.calls.append((chat_id, user_id))
        if self.error is not None:
            raise self.error
        return FakeMember(self.status)


class FakeMessage:
    def __init__(self, user_id: int = 7) -> None:
        self.from_user = SimpleNamespace(id=user_id)
        self.sent: list[str] = []
        self.markups: list[object] = []

    async def answer(self, text: str, **kwargs) -> None:
        self.sent.append(text)
        self.markups.append(kwargs.get("reply_markup"))


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def test_member_and_admin_are_subscribed():
    for status in (ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR):
        assert asyncio.run(is_subscribed(FakeBot(status), "kenzhiraw", 7)) is True


def test_left_and_kicked_are_not_subscribed():
    for status in (ChatMemberStatus.LEFT, ChatMemberStatus.KICKED):
        assert asyncio.run(is_subscribed(FakeBot(status), "kenzhiraw", 7)) is False


def test_check_failure_is_unknown_not_blocking(app):
    error = TelegramBadRequest(
        method=GetChatMember(chat_id="@kenzhiraw", user_id=7), message="chat not found"
    )
    bot = FakeBot(error=error)
    assert asyncio.run(is_subscribed(bot, "kenzhiraw", 7)) is None
    assert asyncio.run(_require_subscription(FakeMessage(), app, bot)) is True


def test_empty_channel_switches_the_gate_off(tmp_path):
    app = App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", required_channel="")
    )
    message, bot = FakeMessage(), FakeBot(ChatMemberStatus.LEFT)
    assert asyncio.run(_require_subscription(message, app, bot)) is True
    assert bot.calls == []


def test_pro_user_is_not_asked_to_subscribe(app):
    app.quota.set_plan(7, "pro")
    message, bot = FakeMessage(), FakeBot(ChatMemberStatus.LEFT)
    assert asyncio.run(_require_subscription(message, app, bot)) is True
    assert bot.calls == []


def test_free_non_subscriber_sees_the_channel_link(app):
    message = FakeMessage()
    bot = FakeBot(ChatMemberStatus.LEFT)
    assert asyncio.run(_require_subscription(message, app, bot)) is False
    assert bot.calls == [("@kenzhiraw", 7)]
    assert "https://t.me/kenzhiraw" in message.sent[-1]
    assert "не подписан" not in message.sent[-1].lower()


def test_free_subscriber_passes(app):
    message = FakeMessage()
    bot = FakeBot(ChatMemberStatus.MEMBER)
    assert asyncio.run(_require_subscription(message, app, bot)) is True
    assert message.sent == []


def test_empty_channel_means_subscribed():
    """Канал не настроен — проверка подписки отключена, все считаются подписанными.

    Мутационный выживший R10.10: инверсия этой ветки не ломала ни один тест."""
    from cardbot.subscription import is_subscribed

    async def run():
        return await is_subscribed(None, "", 7)

    assert asyncio.run(run()) is True
