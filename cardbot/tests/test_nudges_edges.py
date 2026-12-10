"""Краевые случаи сводок, подсказок и напоминаний о продлении PRO."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from cardbot.cards.themes import THEMES
from cardbot.config import Settings
from cardbot.db import open_db
from cardbot.nudges import HINT_GAP, Nudges, run_nudges, send_nudges, send_renewals
from cardbot.service import App

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def _app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


class Bot:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.sent: list[tuple[int, str, object]] = []

    async def send_message(self, user_id: int, text: str, **kwargs) -> None:
        if self.fail:
            raise RuntimeError("user blocked the bot")
        self.sent.append((user_id, text, kwargs.get("reply_markup")))


def _set_nudges(store: Nudges, user_id: int, **values: str) -> None:
    with open_db(store.path) as conn:
        conn.execute(
            "INSERT INTO nudges(user_id) VALUES(?) ON CONFLICT(user_id) DO NOTHING",
            (user_id,),
        )
        for key, value in values.items():
            conn.execute(f"UPDATE nudges SET {key} = ? WHERE user_id = ?", (value, user_id))


def test_plural_five_uses_many_form():
    from cardbot.nudges import carousels_word

    assert carousels_word(5) == "каруселей"
    assert carousels_word(0) == "каруселей"


def test_weekly_due_repairs_broken_timestamp_and_accepts_naive(tmp_path):
    store = Nudges(tmp_path / "n.db")
    _set_nudges(store, 1, weekly_at="not-a-date")
    assert store.weekly_due(1, now=NOW)

    naive = NOW.replace(tzinfo=None) - timedelta(days=8)
    store.mark_weekly(2, now=naive)
    assert store.weekly_due(2, now=NOW)
    assert not store.weekly_due(2, now=NOW - timedelta(days=2))


def test_renewal_due_repairs_broken_timestamp_and_normalizes_naive_input(tmp_path):
    store = Nudges(tmp_path / "n.db")
    naive_until = (NOW + timedelta(days=2)).replace(tzinfo=None)
    assert store.renewal_due(1, naive_until, now=NOW)

    store.mark_renewal(1, now=NOW)
    _set_nudges(store, 1, renew_at="broken")
    assert store.renewal_due(1, NOW + timedelta(days=2), now=NOW)

    naive_mark = NOW.replace(tzinfo=None)
    store.mark_renewal(2, now=naive_mark)
    assert not store.renewal_due(2, NOW + timedelta(days=2), now=NOW + timedelta(hours=2))


def test_next_hint_survives_broken_timestamp_and_naive_marks(tmp_path):
    store = Nudges(tmp_path / "n.db")
    store.mark_hint(1, "minimal", now=NOW)
    _set_nudges(store, 1, hint_at="broken")
    assert store.next_hint(1, {"minimal"}, now=NOW) is not None

    naive = NOW.replace(tzinfo=None)
    store.mark_hint(2, "minimal", now=naive)
    assert store.next_hint(2, set(), now=NOW + timedelta(hours=1)) is None


def test_send_nudges_stops_when_every_theme_is_known(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.nudges.mark_weekly(7, now=NOW)
    app.library.made_since = lambda user_id, since: [
        SimpleNamespace(theme=key) for key in THEMES
    ]
    bot = Bot()

    assert asyncio.run(send_nudges(bot, app, now=NOW + timedelta(minutes=1))) == 0
    assert bot.sent == []


def test_failed_hint_is_marked_once_and_not_looped(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.nudges.mark_weekly(7, now=NOW)
    app.library.made_since = lambda user_id, since: [SimpleNamespace(theme="minimal")]

    assert asyncio.run(send_nudges(Bot(fail=True), app, now=NOW + HINT_GAP)) == 0

    good = Bot()
    asyncio.run(send_nudges(good, app, now=NOW + HINT_GAP + timedelta(hours=1)))
    assert all(not text.startswith("💡") for _, text, _ in good.sent)


def test_send_renewals_sends_keyboard_once_and_then_waits(tmp_path):
    app = _app(tmp_path)
    until = NOW + timedelta(days=2)
    app.quota.set_plan(7, "pro", until=until)
    bot = Bot()

    assert asyncio.run(send_renewals(bot, app, now=NOW)) == 1
    user_id, text, markup = bot.sent[0]
    assert user_id == 7
    assert "PRO истекает" in text
    callbacks = [button.callback_data for row in markup.inline_keyboard for button in row]
    assert callbacks == ["menu:pro", "pro:renewstop"]

    assert asyncio.run(send_renewals(bot, app, now=NOW + timedelta(hours=2))) == 0
    assert len(bot.sent) == 1


def test_send_renewals_skips_banned_broken_dates_and_failed_sends(tmp_path):
    app = _app(tmp_path)
    until = NOW + timedelta(days=1)
    app.quota.set_plan(1, "pro", until=until)
    app.quota.ban(1)
    app.quota.set_plan(2, "pro", until=until)
    app.quota.set_plan(3, "pro", until=until)
    with open_db(app.settings.db_path) as conn:
        conn.execute("UPDATE users SET plan_until = 'broken' WHERE user_id = 2")

    sent = asyncio.run(send_renewals(Bot(fail=True), app, now=NOW))

    assert sent == 0
    assert app.nudges.renewal_due(1, until, now=NOW)
    assert app.nudges.renewal_due(2, until, now=NOW)
    assert not app.nudges.renewal_due(3, until, now=NOW + timedelta(hours=1))


def test_nudges_background_loop_survives_both_passes_failing(monkeypatch):
    calls = {"nudges": 0, "renewals": 0, "sleeps": 0}

    async def broken_nudges(bot, app):
        calls["nudges"] += 1
        raise RuntimeError("nudges broken")

    async def broken_renewals(bot, app):
        calls["renewals"] += 1
        raise RuntimeError("renewals broken")

    async def fake_sleep(seconds):
        calls["sleeps"] += 1
        raise asyncio.CancelledError

    monkeypatch.setattr("cardbot.nudges.send_nudges", broken_nudges)
    monkeypatch.setattr("cardbot.nudges.send_renewals", broken_renewals)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    try:
        asyncio.run(run_nudges(object(), object(), interval=0.01))
    except asyncio.CancelledError:
        pass
    else:  # pragma: no cover
        raise AssertionError("цикл должен отменяться")

    assert calls == {"nudges": 1, "renewals": 1, "sleeps": 1}
