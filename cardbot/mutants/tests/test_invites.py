"""R4.12: три активных друга — месяц PRO, один раз; лидерборд в админке."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from cardbot import admin
from cardbot.config import Settings
from cardbot.service import BONUS_DAYS, BONUS_INVITES, App


def _app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def _invite(app: App, owner: int, friend: int) -> None:
    code = app.referrals.ensure_code(owner, 7).code
    assert app.referrals.activate(code, friend) is not None


def _active(app: App, monkeypatch, ids: set[int]) -> None:
    monkeypatch.setattr(app.library, "count", lambda user_id: 1 if user_id in ids else 0)


def test_leaderboard_orders_by_activated_codes(tmp_path, monkeypatch):
    app = _app(tmp_path)
    for friend in (101, 102, 103):
        _invite(app, 7, friend)
    _invite(app, 8, 201)
    assert app.referrals.top() == [(7, 3), (8, 1)]
    _active(app, monkeypatch, {101, 102, 103})
    assert app.confirmed_invites(7) == 3
    assert app.referrals.inviter_of(101) == 7


def test_three_active_friends_give_one_month_pro_once(tmp_path, monkeypatch):
    app = _app(tmp_path)
    for friend in (101, 102, 103):
        _invite(app, 7, friend)
    _active(app, monkeypatch, {101, 102})
    assert app.reward_inviter(103) is None  # третий ещё не собрал карусель
    assert app.quota.plan(7) == "free"

    monkeypatch.setattr(app.library, "count", lambda user_id: 1)
    assert app.reward_inviter(103) == 7
    assert app.quota.plan(7) == "pro"
    until = app.quota.plan_until(7)
    assert until is not None
    assert until - datetime.now(UTC) > timedelta(days=BONUS_DAYS - 1)

    # Второй раз бонус не выдаётся, даже когда придут новые друзья.
    _invite(app, 7, 104)
    assert app.reward_inviter(104) is None
    assert app.referrals.bonus(7) is not None


def test_inactive_invites_do_not_count(tmp_path, monkeypatch):
    app = _app(tmp_path)
    for friend in (101, 102, 103):
        _invite(app, 7, friend)
    _active(app, monkeypatch, set())
    assert app.confirmed_invites(7) == 0
    assert app.reward_inviter(101) is None
    assert app.referrals.bonus(7) is None
    assert app.quota.plan(7) == "free"


def test_bonus_is_recorded_in_the_audit_log(tmp_path, monkeypatch):
    app = _app(tmp_path)
    for friend in (101, 102, 103):
        _invite(app, 7, friend)
    monkeypatch.setattr(app.library, "count", lambda user_id: 1)
    app.reward_inviter(103)
    entries = app.audit.recent()
    assert any(entry.action == "invite_bonus" for entry in entries)


def test_admin_invites_screen_shows_the_leaderboard(tmp_path, monkeypatch):
    app = _app(tmp_path)
    for friend in (101, 102):
        _invite(app, 7, friend)
    _active(app, monkeypatch, {101, 102})
    screen = admin.invites(app)
    assert screen.text.startswith("🏆 Приглашения")
    assert "7 — 2 активировали" in screen.text
    assert f"PRO на {BONUS_DAYS} дней" in screen.text
    assert "активных 2 · бонус нет" in screen.text
    assert BONUS_INVITES == 3
