from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import on_users
from cardbot.config import Settings
from cardbot.service import App


class FakeMessage:
    def __init__(self, text: str, user_id: int = 1) -> None:
        self.text = text
        self.from_user = SimpleNamespace(id=user_id)
        self.sent: list[tuple[str, object]] = []

    async def answer(self, text: str, reply_markup=None):
        self.sent.append((text, reply_markup))
        return SimpleNamespace()


def _app(tmp_path, admins: set[int]) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            admin_ids=",".join(str(a) for a in admins),
        )
    )


def _callbacks(markup) -> list[str]:
    return [
        button.callback_data
        for row in markup.inline_keyboard
        for button in row
        if button.callback_data
    ]


def test_users_command_is_admin_only(tmp_path):
    message = FakeMessage("/users ivan", user_id=7)
    asyncio.run(on_users(message, _app(tmp_path, {1})))

    assert "админа" in message.sent[-1][0]
    assert message.sent[-1][1] is None


def test_users_command_without_query_opens_the_list(tmp_path):
    message = FakeMessage("/users", user_id=1)
    asyncio.run(on_users(message, _app(tmp_path, {1})))

    text, markup = message.sent[-1]
    assert "Пользователи" in text
    assert "adm:overview" in _callbacks(markup)


def test_users_command_searches_by_nick_and_logs_it(tmp_path):
    app = _app(tmp_path, {1})
    app.quota.touch(42, "ivan")
    message = FakeMessage("/users ivan", user_id=1)

    asyncio.run(on_users(message, app))

    text, markup = message.sent[-1]
    assert "@ivan" in text
    assert "adm:user:42" in _callbacks(markup)
    assert app.audit.recent(1)[0].action == "find"


def test_users_command_reports_empty_search(tmp_path):
    message = FakeMessage("/users nobody", user_id=1)
    asyncio.run(on_users(message, _app(tmp_path, {1})))

    assert "никого не нашёл" in message.sent[-1][0]
