"""R4.10: недельная сводка и подсказки про неизученные шаблоны."""

from __future__ import annotations

import asyncio
import sqlite3
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

import cardbot.nudges as nudges_module
from cardbot.cards.themes import THEMES
from cardbot.config import Settings
from cardbot.nudges import (
    HINT_GAP,
    Nudges,
    carousels_word,
    hint_text,
    run_nudges,
    send_nudges,
    send_renewals,
    weekly_text,
)
from cardbot.service import App


class FakeBot:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[tuple[int, str]] = []
        self.kwargs: list[dict] = []
        self.fail = fail

    async def send_message(self, user_id: int, text: str, **kwargs) -> None:
        if self.fail:
            raise RuntimeError("network is down")
        self.sent.append((user_id, text))
        self.kwargs.append(kwargs)


def _app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def test_plural_forms():
    assert carousels_word(1) == "карусель"
    assert carousels_word(3) == "карусели"
    assert carousels_word(11) == "каруселей"
    assert carousels_word(21) == "карусель"


def test_weekly_text_has_numbers_or_a_calm_zero():
    text = weekly_text(3, 42, "free")
    assert "3 карусели" in text and "осталось 42" in text
    assert "PRO" in weekly_text(1, 100, "pro")
    assert "не было" in weekly_text(0, 0, "free")


def test_weekly_summary_goes_once_and_counts_the_week(tmp_path):
    app = _app(tmp_path)
    for _ in range(3):
        app.quota.consume(7)
    bot = FakeBot()
    sent = asyncio.run(send_nudges(bot, app))
    assert sent >= 1
    weekly = [text for _, text in bot.sent if text.startswith("📊")]
    assert len(weekly) == 1 and "3 карусели" in weekly[0]
    # Повторный проход: сводки больше нет.
    asyncio.run(send_nudges(bot, app))
    assert len([text for _, text in bot.sent if text.startswith("📊")]) == 1


def test_failed_send_is_not_retried_in_a_loop(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    broken = FakeBot(fail=True)
    asyncio.run(send_nudges(broken, app))
    assert broken.sent == []
    assert app.nudges.weekly_due(7) is False
    good = FakeBot()
    asyncio.run(send_nudges(good, app))
    assert not [text for _, text in good.sent if text.startswith("📊")]


def test_hint_skips_used_themes_and_waits_between_messages(tmp_path):
    store = Nudges(tmp_path / "db.sqlite3")
    now = datetime(2026, 12, 2, 12, tzinfo=UTC)
    used = {"minimal", "notes"}
    first = store.next_hint(7, used, now=now)
    assert first is not None and first not in used
    store.mark_hint(7, first, now=now)
    assert store.next_hint(7, used, now=now + HINT_GAP - timedelta(hours=1)) is None
    second = store.next_hint(7, used, now=now + HINT_GAP)
    assert second is not None and second not in used | {first}


def test_all_themes_used_means_no_hint(tmp_path):
    store = Nudges(tmp_path / "db.sqlite3")
    assert store.next_hint(7, set(THEMES)) is None


def test_hint_is_sent_with_the_theme_name(tmp_path, monkeypatch):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.nudges.mark_weekly(7)  # сводку не ждём — проверяем подсказку
    app.library.made_since = lambda user_id, since: [SimpleNamespace(theme="minimal")]
    bot = FakeBot()
    asyncio.run(send_nudges(bot, app))
    hints = [text for _, text in bot.sent if text.startswith("💡")]
    assert hints == [hint_text(THEMES["notes"].name)]


def test_banned_users_get_nothing(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.quota.ban(7, "спам")
    bot = FakeBot()
    assert asyncio.run(send_nudges(bot, app)) == 0
    assert bot.sent == []


def test_plural_many_covers_zero_five_and_teens():
    assert carousels_word(0) == "каруселей"
    assert carousels_word(5) == "каруселей"
    assert carousels_word(14) == "каруселей"


def _rewrite_nudge(store: Nudges, user_id: int, column: str, value: str) -> None:
    with sqlite3.connect(store.path) as conn:
        conn.execute(
            f"UPDATE nudges SET {column} = ? WHERE user_id = ?", (value, user_id)
        )


def test_weekly_due_repairs_bad_timestamp_and_treats_naive_as_utc(tmp_path):
    store = Nudges(tmp_path / "n.db")
    now = datetime(2026, 12, 2, 12, tzinfo=UTC)
    store.mark_weekly(7, now=now)

    _rewrite_nudge(store, 7, "weekly_at", "не дата")
    assert store.weekly_due(7, now=now) is True

    _rewrite_nudge(store, 7, "weekly_at", now.replace(tzinfo=None).isoformat())
    assert store.weekly_due(7, now=now + timedelta(days=1)) is False
    assert store.weekly_due(7, now=now + timedelta(days=7)) is True


def test_renewal_due_repairs_bad_timestamp_and_accepts_naive_deadline(tmp_path):
    store = Nudges(tmp_path / "n.db")
    now = datetime(2026, 12, 2, 12, tzinfo=UTC)
    naive_until = (now + timedelta(days=2)).replace(tzinfo=None)
    assert store.renewal_due(7, naive_until, now=now) is True

    store.mark_renewal(7, now=now)
    _rewrite_nudge(store, 7, "renew_at", "не дата")
    assert store.renewal_due(7, now + timedelta(days=2), now=now) is True

    _rewrite_nudge(store, 7, "renew_at", now.replace(tzinfo=None).isoformat())
    assert store.renewal_due(7, now + timedelta(days=2), now=now + timedelta(hours=12)) is False


def test_hint_with_corrupt_timestamp_is_not_stuck_forever(tmp_path):
    store = Nudges(tmp_path / "n.db")
    now = datetime(2026, 12, 2, 12, tzinfo=UTC)
    store.mark_hint(7, "minimal", now=now)
    _rewrite_nudge(store, 7, "hint_at", "битая дата")

    theme = store.next_hint(7, {"minimal"}, now=now)

    assert theme is not None and theme != "minimal"


def test_hint_is_not_retried_after_failed_send(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.nudges.mark_weekly(7)
    app.library.made_since = lambda user_id, since: [SimpleNamespace(theme="minimal")]

    broken = FakeBot(fail=True)
    assert asyncio.run(send_nudges(broken, app)) == 0

    good = FakeBot()
    assert asyncio.run(send_nudges(good, app)) == 0
    assert not [text for _, text in good.sent if text.startswith("💡")]


def test_no_fresh_theme_means_no_hint_pass(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(7)
    app.nudges.mark_weekly(7)
    app.library.made_since = lambda user_id, since: [
        SimpleNamespace(theme=key) for key in THEMES
    ]
    bot = FakeBot()

    assert asyncio.run(send_nudges(bot, app)) == 0
    assert bot.sent == []


def test_renewal_message_has_buttons_and_goes_once_per_day(tmp_path):
    app = _app(tmp_path)
    now = datetime(2026, 12, 10, 12, tzinfo=UTC)
    app.quota.extend_pro(7, 2, now=now)
    bot = FakeBot()

    assert asyncio.run(send_renewals(bot, app, now=now)) == 1

    user_id, text = bot.sent[0]
    assert user_id == 7
    assert text.startswith("⏳ PRO истекает")
    keyboard = bot.kwargs[0].get("reply_markup")
    callbacks = {
        button.callback_data
        for row in keyboard.inline_keyboard
        for button in row
    }
    assert callbacks == {"menu:pro", "pro:renewstop"}
    assert asyncio.run(send_renewals(bot, app, now=now + timedelta(hours=2))) == 0


def test_renewals_skip_banned_and_broken_dates(tmp_path):
    app = _app(tmp_path)
    now = datetime(2026, 12, 10, 12, tzinfo=UTC)
    app.quota.extend_pro(7, 2, now=now)
    app.quota.extend_pro(8, 2, now=now)
    app.quota.ban(7, "спам")
    with sqlite3.connect(app.settings.db_path) as conn:
        conn.execute("UPDATE users SET plan_until = 'битая дата' WHERE user_id = 8")

    assert asyncio.run(send_renewals(FakeBot(), app, now=now)) == 0


def test_failed_renewal_send_is_not_retried_in_a_loop(tmp_path):
    app = _app(tmp_path)
    now = datetime(2026, 12, 10, 12, tzinfo=UTC)
    app.quota.extend_pro(7, 2, now=now)

    assert asyncio.run(send_renewals(FakeBot(fail=True), app, now=now)) == 0
    assert asyncio.run(send_renewals(FakeBot(), app, now=now)) == 0


def test_run_nudges_survives_pass_errors_and_stops_on_cancellation(monkeypatch):
    calls: list[str] = []

    async def broken_nudges(bot, app) -> int:
        calls.append("nudges")
        raise RuntimeError("pass failed")

    async def broken_renewals(bot, app) -> int:
        calls.append("renewals")
        raise RuntimeError("pass failed")

    async def stop(interval: float) -> None:
        raise asyncio.CancelledError

    monkeypatch.setattr(nudges_module, "send_nudges", broken_nudges)
    monkeypatch.setattr(nudges_module, "send_renewals", broken_renewals)
    monkeypatch.setattr(nudges_module.asyncio, "sleep", stop)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(run_nudges(FakeBot(), SimpleNamespace(), interval=0))

    assert calls == ["nudges", "renewals"]
