from __future__ import annotations

import asyncio
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest

from cardbot.bot import Flow, TouchUsers, admin_screen, on_admin_callback, on_admin_input
from cardbot.config import Settings
from cardbot.quota import PRO
from cardbot.service import App


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            admin_ids="999",
            pro_days=30,
        )
    )


async def _answer(*args, **kwargs):
    return SimpleNamespace()


async def _edit(*args, **kwargs):
    return SimpleNamespace()


def _callback(action: str) -> SimpleNamespace:
    return SimpleNamespace(
        data=action,
        from_user=SimpleNamespace(id=999),
        answer=_answer,
        message=SimpleNamespace(answer=_answer, edit_text=_edit),
    )


class _State:
    def __init__(self) -> None:
        self.state = None
        self.data: dict = {}

    async def set_state(self, value) -> None:
        self.state = value

    async def get_data(self) -> dict:
        return dict(self.data)

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def clear(self) -> None:
        self.state = None
        self.data.clear()


class _Bot:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.sent: list[tuple[int, str]] = []

    async def send_message(self, user_id: int, text: str):
        if self.fail:
            from aiogram.exceptions import TelegramBadRequest

            raise TelegramBadRequest(method=None, message="bot was blocked by the user")
        self.sent.append((user_id, text))
        return SimpleNamespace()


def _message(text: str, admin_id: int = 999) -> SimpleNamespace:
    sent: list[str] = []

    async def answer(value: str, **kwargs):
        sent.append(value)
        return SimpleNamespace()

    return SimpleNamespace(
        text=text,
        from_user=SimpleNamespace(id=admin_id, username="boss", is_bot=False),
        sent=sent,
        answer=answer,
    )


def test_ban_action_blocks_and_writes_journal(app):
    screen, note = admin_screen(app, ["adm", "do", "ban", "10"], actor=999)

    assert app.quota.is_banned(10)
    assert "забанен" in (note or "")
    assert screen.text
    assert app.audit.recent(1)[0].action == "ban"


def test_unban_action_restores_access_and_writes_journal(app):
    app.quota.ban(10, "спам")

    admin_screen(app, ["adm", "do", "unban", "10"], actor=999)

    assert not app.quota.is_banned(10)
    assert app.audit.recent(1)[0].action == "unban"


def test_comp_gives_three_days_pro_and_resets_the_day(app):
    app.quota.consume(10)
    assert app.quota.used_today(10) == 1

    admin_screen(app, ["adm", "do", "comp", "10"], actor=999)

    assert app.quota.plan(10) == PRO
    assert app.quota.used_today(10) == 0
    until = app.quota.plan_until(10)
    assert until is not None
    assert until > datetime.now(UTC) + timedelta(days=2)
    assert app.audit.recent(1)[0].action == "comp"


def test_speed_screen_shows_p50_and_p95(app):
    for ms in (120, 140, 400):
        app.metrics.timing("render", ms)

    screen, note = admin_screen(app, ["adm", "speed"])

    assert note is None
    assert "рендер карусели" in screen.text
    assert "p50 140 мс" in screen.text
    assert "p95 400 мс" in screen.text
    assert "adm:speed" in _buttons(screen)


def test_forget_asks_first_and_erases_only_after_yes(app):
    app.quota.consume(10)

    screen, note = admin_screen(app, ["adm", "do", "forget", "10"], actor=999)

    assert note is None
    assert "Стереть данные 10" in screen.text
    assert "adm:do:forget:10:yes" in _buttons(screen)
    assert "adm:user:10" in _buttons(screen)
    assert app.quota.users_total() == 1
    assert app.audit.recent(1) == []

    screen, note = admin_screen(app, ["adm", "do", "forget", "10", "yes"], actor=999)

    assert note == "Данные 10 стёрты"
    assert app.quota.users_total() == 0
    assert app.audit.recent(1)[0].action == "forget"


def test_ban_button_switches_to_unban_on_the_card(app):
    screen = app_card(app)
    assert "adm:do:ban:10" in _buttons(screen)

    app.quota.ban(10)

    screen = app_card(app)
    assert "adm:do:unban:10" in _buttons(screen)
    assert "🚫 Забанен" in screen.text


def test_card_has_message_and_date_buttons(app):
    data = _buttons(app_card(app))

    assert "adm:do:msg:10" in data
    assert "adm:do:until:10" in data


def test_message_prompt_sets_state(app):
    state = _State()

    asyncio.run(on_admin_callback(_callback("adm:do:msg:10"), app, state))

    assert state.state == Flow.admin_input.state
    assert state.data == {"target": 10, "mode": "msg"}


def test_date_prompt_sets_state(app):
    state = _State()

    asyncio.run(on_admin_callback(_callback("adm:do:until:10"), app, state))

    assert state.state == Flow.admin_input.state
    assert state.data == {"target": 10, "mode": "until"}


def test_admin_input_grants_pro_until_date(app):
    state = _State()
    state.data = {"target": 10, "mode": "until"}

    asyncio.run(on_admin_input(_message("31.12.2026"), app, state, _Bot()))

    assert app.quota.plan(10) == PRO
    assert app.quota.plan_until(10) == datetime(2027, 1, 1, tzinfo=UTC)
    assert app.audit.recent(1)[0].action == "pro_until"
    assert state.state is None


def test_admin_input_rejects_bad_date_and_keeps_state(app):
    state = _State()
    state.state = Flow.admin_input.state
    state.data = {"target": 10, "mode": "until"}

    asyncio.run(on_admin_input(_message("завтра"), app, state, _Bot()))

    assert app.quota.plan(10) != PRO
    assert state.state == Flow.admin_input.state


def test_admin_input_sends_message(app):
    state = _State()
    state.data = {"target": 10, "mode": "msg"}
    bot = _Bot()

    asyncio.run(on_admin_input(_message("Привет!"), app, state, bot))

    assert bot.sent == [(10, "Привет!")]
    assert app.audit.recent(1)[0].action == "dm"


def test_admin_input_survives_blocked_user(app):
    state = _State()
    state.data = {"target": 10, "mode": "msg"}
    message = _message("Привет!")

    asyncio.run(on_admin_input(message, app, state, _Bot(fail=True)))

    assert "Не доставлено" in message.sent[-1]


def test_middleware_drops_banned_user(app):
    app.quota.ban(10)
    event = SimpleNamespace(
        from_user=SimpleNamespace(id=10, username="ivan", is_bot=False),
        answer=_answer,
    )
    called = []

    async def handler(ev, data):
        called.append(1)

    asyncio.run(TouchUsers()(handler, event, {"app": app}))

    assert called == []


def test_middleware_lets_admin_through_even_if_banned(app):
    app.quota.ban(999)
    event = SimpleNamespace(
        from_user=SimpleNamespace(id=999, username="boss", is_bot=False),
        answer=_answer,
    )
    called = []

    async def handler(ev, data):
        called.append(1)

    asyncio.run(TouchUsers()(handler, event, {"app": app}))

    assert called == [1]


def test_middleware_records_nick(app):
    event = SimpleNamespace(
        from_user=SimpleNamespace(id=10, username="ivan", is_bot=False), answer=_answer
    )

    async def handler(ev, data):
        return "ok"

    assert asyncio.run(TouchUsers()(handler, event, {"app": app})) == "ok"
    assert app.quota.username(10) == "ivan"


def test_grant_until_covers_the_whole_day(app):
    app.quota.grant_until(10, date(2026, 12, 31))

    assert app.quota.plan(10) == PRO
    assert app.quota.plan_until(10) == datetime(2027, 1, 1, tzinfo=UTC)


def test_ban_reason_roundtrip(app):
    app.quota.ban(10, "спам в чате")

    assert app.quota.ban_reason(10) == "спам в чате"
    assert app.quota.banned_ids() == [10]


def test_unban_returns_false_for_clean_user(app):
    assert app.quota.unban(404) is False


def app_card(app):
    from cardbot import admin

    return admin.user_card(app, 10)


def _buttons(screen) -> set[str]:
    return {button.data for row in screen.rows for button in row}
