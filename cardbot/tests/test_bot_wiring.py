from __future__ import annotations

import pytest

from cardbot.bot import (
    Flow,
    admin_screen,
    after_carousel_keyboard,
    frames_keyboard,
    menu_keyboard,
    router,
    themes_keyboard,
)
from cardbot.cards.formats import CARD_FORMATS
from cardbot.cards.themes import THEMES
from cardbot.config import Settings
from cardbot.quota import Quota
from cardbot.service import App


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def _callbacks(markup) -> list[str]:
    return [button.callback_data for row in markup.inline_keyboard for button in row
            if button.callback_data]


def test_menu_has_seven_entries(app):
    assert _callbacks(menu_keyboard(app)) == [
        "menu:carousel",
        "menu:circle",
        "menu:styles",
        "menu:pro",
        "menu:ref",
        "menu:lang",
        "menu:brand",
        "menu:team",
    ]


def test_menu_shows_admin_panel_only_to_admins(tmp_path):
    admin_app = App.from_settings(
        Settings(data_dir=tmp_path / "a", bot_username="carouselbot", admin_ids="42")
    )
    assert _callbacks(menu_keyboard(admin_app, 42))[-1] == "adm:overview"
    assert "adm:overview" not in _callbacks(menu_keyboard(admin_app, 7))
    assert "adm:overview" not in _callbacks(menu_keyboard(admin_app))


def test_theme_keyboard_covers_all_templates():
    callbacks = _callbacks(themes_keyboard())
    assert callbacks == (
        [f"theme:{key}" for key in THEMES]
        + [f"fmt:{key}" for key in CARD_FORMATS]
        + ["menu:cancel"]
    )


def test_theme_keyboard_marks_active_format():
    labels = [b.text for row in themes_keyboard("square").inline_keyboard for b in row]
    assert "✅ 1:1 · 1080×1080" in labels
    assert sum(text.startswith("✅") for text in labels) == 1


def test_frames_keyboard_offers_all_frames():
    assert _callbacks(frames_keyboard()) == [
        "frame:ring",
        "frame:neon",
        "frame:sticker",
        "frame:none",
        "menu:home",
    ]


def test_after_carousel_keyboard_links_to_bot(app):
    markup = after_carousel_keyboard(app)
    urls = [button.url for row in markup.inline_keyboard for button in row if button.url]
    assert urls == [
        "https://t.me/carouselbot?start=inline",
        "https://t.me/carouselbot?start=make",
    ]


def test_router_registers_critical_handlers():
    handlers = router.message.handlers + router.callback_query.handlers + router.inline_query.handlers
    assert len(handlers) >= 15


def test_states_are_declared():
    assert Flow.text.state == "Flow:text"
    assert Flow.video.state == "Flow:video"


def test_settings_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_USERNAME", "@mybot")
    monkeypatch.setenv("FREE_DAILY_LIMIT", "3")
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    settings = Settings.from_env()
    assert settings.bot_username == "mybot"
    assert settings.free_daily_limit == 3
    assert settings.data_dir == tmp_path


def test_settings_rejects_bad_limit(monkeypatch):
    monkeypatch.setenv("FREE_DAILY_LIMIT", "пять")
    with pytest.raises(ValueError):
        Settings.from_env()


def test_admin_screen_grants_pro_resets_day_and_erases_user(tmp_path):
    admin_app = App.from_settings(
        Settings(data_dir=tmp_path / "b", bot_username="carouselbot", admin_ids="42")
    )
    for _ in range(2):
        admin_app.quota.consume(5)
    assert admin_app.quota.used_today(5) == 2

    screen, note = admin_screen(admin_app, ["adm", "do", "pro", "5"])
    assert note.startswith("PRO до ")
    assert admin_app.quota.plan(5) == "pro"
    assert "💎 PRO" in screen.text

    _, note = admin_screen(admin_app, ["adm", "do", "reset", "5"])
    assert note == "Счётчик дня сброшен"
    assert admin_app.quota.used_today(5) == 0

    confirm, note = admin_screen(admin_app, ["adm", "do", "forget", "5"])
    assert note is None
    assert "Стереть данные 5" in confirm.text
    assert admin_app.quota.users_total() == 1

    _, note = admin_screen(admin_app, ["adm", "do", "forget", "5", "yes"])
    assert note == "Данные 5 стёрты"
    assert admin_app.quota.users_total() == 0


def test_admin_screen_rejects_unknown_action(tmp_path):
    admin_app = App.from_settings(
        Settings(data_dir=tmp_path / "c", bot_username="carouselbot", admin_ids="42")
    )
    with pytest.raises(ValueError):
        admin_screen(admin_app, ["adm", "do", "drop", "5"])
    with pytest.raises(ValueError):
        admin_screen(admin_app, ["adm", "nope"])


def test_quota_text_for_free_and_pro():
    from cardbot.bot import _quota_line

    free = _quota_line(Quota(True, 2, 5, "free", "2026-11-29"))
    pro = _quota_line(Quota(True, 7, 200, "pro", "2026-11-29"))
    assert "осталось 3 из 5" in free
    assert "PRO" in pro
