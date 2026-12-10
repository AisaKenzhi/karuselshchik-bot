"""R6.6: экраны команд и китов в боте — создание, вход по ссылке, оплата."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.config import Settings
from cardbot.handlers.kits import editable_owner, kits_keyboard, kits_text
from cardbot.handlers.teamops import (
    join_team_by_payload,
    on_team_invite,
    on_team_limit,
    on_team_name,
    on_team_switch,
    settle_team_payment,
    team_keyboard,
    team_text,
)
from cardbot.service import App


class FakeState:
    def __init__(self) -> None:
        self.state = None
        self.cleared = False

    async def set_state(self, state) -> None:
        self.state = state

    async def clear(self) -> None:
        self.cleared = True


class FakeMessage:
    def __init__(self, user_id: int = 7, text: str = "") -> None:
        self.text = text
        self.texts: list[str] = []
        self.from_user = SimpleNamespace(id=user_id, language_code="ru")
        self.successful_payment = None

    async def answer(self, text: str, **kwargs) -> None:
        self.texts.append(text)


class FakeCallback:
    def __init__(self, user_id: int = 7, data: str = "") -> None:
        self.data = data
        self.from_user = SimpleNamespace(id=user_id, language_code="ru")
        self.message = FakeMessage(user_id)
        self.answers: list[str] = []
        self.alerts: list[str] = []

    async def answer(self, text: str = "", **kwargs) -> None:
        (self.alerts if kwargs.get("show_alert") else self.answers).append(text)


def _app(tmp_path) -> App:
    settings = Settings(data_dir=tmp_path / "data", bot_username="carouselbot")
    settings.ensure_dirs()
    return App.from_settings(settings)


def run(coro):
    return asyncio.run(coro)


def test_team_text_empty_invites_creation(tmp_path):
    app = _app(tmp_path)
    text = team_text(app, 7)
    assert "Команд пока нет" in text
    assert "личное" in text


def test_create_team_via_fsm_and_screen_updates(tmp_path):
    app = _app(tmp_path)
    message = FakeMessage(7, "  Студия  ")
    state = FakeState()

    run(on_team_name(message, app, state))

    teams = app.teams.teams_of(7)
    assert len(teams) == 1 and teams[0].name == "Студия"
    assert state.cleared
    assert app.teams.active_team(7).team_id == teams[0].team_id  # активна сразу
    text = team_text(app, 7)
    assert "«Студия»" in text and "владелец" in text
    bad = FakeMessage(7, "   ")
    run(on_team_name(bad, app, FakeState()))
    assert len(app.teams.teams_of(7)) == 1  # пустое имя отклонено


def test_join_by_deep_link_activates_team(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(1, "Команда")
    token = app.teams.invite_token(team_id)
    message = FakeMessage(9)

    handled = run(join_team_by_payload(message, app, f"team_{token}"))

    assert handled
    assert app.teams.role_of(team_id, 9) == "member"
    assert app.teams.active_team(9).team_id == team_id
    assert any("Добро пожаловать" in text for text in message.texts)
    dead = FakeMessage(10)
    assert run(join_team_by_payload(dead, app, "team_несуществующий"))
    assert any("не работает" in text for text in dead.texts)
    assert not run(join_team_by_payload(FakeMessage(10), app, "ref_abc"))


def test_switch_workspace_and_foreign_team_rejected(tmp_path):
    app = _app(tmp_path)
    own = app.teams.create(7, "Своя")
    alien = app.teams.create(1, "Чужая")

    callback = FakeCallback(7, f"teamsw:{alien}")
    run(on_team_switch(callback, app))
    assert callback.alerts  # чужая команда не активируется
    assert app.teams.active_team(7) is None

    callback = FakeCallback(7, f"teamsw:{own}")
    run(on_team_switch(callback, app))
    assert app.teams.active_team(7).team_id == own
    callback = FakeCallback(7, "teamsw:0")
    run(on_team_switch(callback, app))
    assert app.teams.active_team(7) is None  # вернулись в личное


def test_invite_link_shown_for_active_team(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(7, "Команда")
    app.teams.set_active(7, team_id)
    callback = FakeCallback(7, "team:invite")

    run(on_team_invite(callback, app))

    token = app.teams.invite_token(team_id)
    assert any(f"start=team_{token}" in text for text in callback.message.texts)


def test_limit_button_owner_only_and_cycles(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(1, "Команда")
    app.teams.join(app.teams.invite_token(team_id), 7)
    app.teams.set_active(7, team_id)

    member = FakeCallback(7, "team:limit")
    run(on_team_limit(member, app))
    assert member.alerts  # участнику нельзя
    assert app.teams.get(team_id).day_limit == 100

    app.teams.set_active(1, team_id)
    owner = FakeCallback(1, "team:limit")
    run(on_team_limit(owner, app))
    assert app.teams.get(team_id).day_limit == 200  # 100 → следующий пресет


def test_settle_team_payment_extends_team_pro(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(7, "Команда")
    app.teams.set_active(7, team_id)
    message = FakeMessage(7)
    message.successful_payment = SimpleNamespace(
        telegram_payment_charge_id="charge-1", total_amount=300
    )

    run(settle_team_payment(message, app, (7, team_id, 30)))

    assert app.teams.is_pro(team_id)
    assert app.quota.plan(7) == "pro" or str(app.quota.plan(7)) == "Plan.PRO"
    assert any("Оплата принята" in text for text in message.texts)
    # повторный чек не продлевает дважды
    first_until = app.teams.get(team_id).pro_until
    run(settle_team_payment(message, app, (7, team_id, 30)))
    assert app.teams.get(team_id).pro_until == first_until

    stranger = FakeMessage(8)
    stranger.successful_payment = SimpleNamespace(
        telegram_payment_charge_id="charge-2", total_amount=300
    )
    other = app.teams.create(1, "Чужая")
    run(settle_team_payment(stranger, app, (8, other, 30)))
    assert not app.teams.is_pro(other)  # посторонний не оплачивает чужую команду


def test_team_keyboard_shows_owner_controls(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(7, "Команда")
    app.teams.set_active(7, team_id)

    callbacks = {
        button.callback_data
        for row in team_keyboard(app, 7).as_markup().inline_keyboard
        for button in row
    }
    assert {"team:invite", "team:pro", "team:limit", "team:leave", "teamsw:0"} <= callbacks


def test_editable_owner_rules(tmp_path):
    app = _app(tmp_path)
    assert editable_owner(app, 7) == ("user", 7)  # личное пространство
    team_id = app.teams.create(1, "Команда")
    app.teams.join(app.teams.invite_token(team_id), 7)
    app.teams.set_active(7, team_id)
    assert editable_owner(app, 7) is None  # участник не редактирует бренд команды
    app.teams.set_active(1, team_id)
    assert editable_owner(app, 1) == ("team", team_id)  # владелец — да


def test_kits_screen_lists_and_marks_active(tmp_path):
    app = _app(tmp_path)
    first = app.brand.create_kit("user", 7, "Первый")
    app.brand.create_kit("user", 7, "Второй")

    text = kits_text(app, 7)
    assert "«Первый»" in text and "«Второй»" in text
    assert "✅ «Первый»" in text  # первый активен автоматически
    markup = kits_keyboard(app, 7)
    callbacks = [
        button.callback_data for row in markup.inline_keyboard for button in row
    ]
    assert f"kitact:{first}" in callbacks
    assert "kit:new" in callbacks


def test_member_sees_locked_kits_screen(tmp_path):
    app = _app(tmp_path)
    team_id = app.teams.create(1, "Команда")
    app.teams.join(app.teams.invite_token(team_id), 7)
    app.teams.set_active(7, team_id)

    assert "владелец команды" in kits_text(app, 7)
