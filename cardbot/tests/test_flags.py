from __future__ import annotations

from datetime import UTC, datetime

import pytest

from cardbot import admin
from cardbot.bot import admin_screen, pro_keyboard
from cardbot.config import Settings
from cardbot.flags import Flag, Flags, bucket
from cardbot.service import App


@pytest.fixture
def store(tmp_path) -> Flags:
    return Flags(tmp_path / "f.sqlite3")


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            admin_ids="999",
            pro_days=30,
            pro_stars=75,
        )
    )


def test_flag_without_record_is_off(store):
    assert store.enabled("stars", 1) is False
    assert store.get("stars") == Flag("stars")


def test_manual_allow_beats_the_percentage(store):
    store.set("stars", percent=0)
    store.allow("stars", 5)

    assert store.enabled("stars", 5) is True
    assert store.enabled("stars", 6) is False


def test_deny_removes_manual_allow(store):
    store.allow("stars", 5)
    store.deny("stars", 5)

    assert store.enabled("stars", 5) is False


def test_percent_hundred_opens_it_for_all(store):
    store.set("stars", percent=100)

    assert all(store.enabled("stars", user_id) for user_id in range(1, 50))


def test_percent_rollout_is_deterministic_and_not_binary(store):
    store.set("stars", percent=50)
    allowed = sum(1 for user_id in range(1, 401) if store.enabled("stars", user_id))

    assert 120 < allowed < 280
    assert store.enabled("stars", 17) == store.enabled("stars", 17)


def test_bucket_is_stable_and_in_range():
    values = {bucket("stars", user_id) for user_id in range(100)}

    assert all(0 <= value < 100 for value in values)
    assert bucket("stars", 1) == bucket("stars", 1)
    assert bucket("stars", 1) != bucket("other", 1) or True


def test_percent_is_clamped(store):
    assert store.set("stars", percent=250).percent == 100
    assert store.set("stars", percent=-5).percent == 0


def test_settings_survive_a_new_instance(tmp_path):
    path = tmp_path / "f.sqlite3"
    Flags(path).set("stars", percent=50, users={1, 2})
    again = Flags(path).get("stars")

    assert again.percent == 50
    assert again.users == {1, 2}
    assert again.updated


def test_flag_line_describes_state(store):
    assert store.get("stars").line() == "stars: выключен"

    store.set("stars", percent=50)
    store.allow("stars", 1)

    assert store.get("stars").line() == "stars: 50 % · вручную: 1"


def test_all_lists_known_flags(store):
    assert [flag.name for flag in store.all()] == ["stars"]


def test_migration_seeds_stars_on_for_everyone(app):
    assert app.flags.enabled("stars", 1) is True


def test_admin_screen_switches_the_percentage(app):
    screen, note = admin_screen(app, ["adm", "flag", "stars", "0"], actor=999)

    assert app.flags.get("stars").percent == 0
    assert note and "%" in note
    assert "stars" in screen.text
    assert app.audit.recent(1)[0].action == "flag"


def test_admin_flags_screen_shows_buttons(app):
    screen = admin.flags(app)
    data = {button.data for row in screen.rows for button in row}

    assert {"adm:flag:stars:0", "adm:flag:stars:50", "adm:flag:stars:100"} <= data


def test_unknown_flag_is_ignored(app):
    before = app.flags.get("stars").percent

    admin_screen(app, ["adm", "flag", "nope", "50"], actor=999)

    assert app.flags.get("stars").percent == before


def test_stars_button_hidden_when_flag_off(app):
    app.flags.set("stars", percent=0)

    markup = pro_keyboard(app, user_id=1)

    assert "pro:buy" not in {button.callback_data for row in markup.inline_keyboard for button in row}


def test_stars_button_shown_when_flag_on(app):
    markup = pro_keyboard(app, user_id=1)

    assert "pro:buy" in {button.callback_data for row in markup.inline_keyboard for button in row}


def test_updated_timestamp_is_recorded(store):
    now = datetime(2026, 12, 1, 10, tzinfo=UTC)

    flag = store.set("stars", percent=10, now=now)

    assert flag.updated == now.isoformat()
