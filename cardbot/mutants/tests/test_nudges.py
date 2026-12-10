"""R4.10: недельная сводка и подсказки про неизученные шаблоны."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from cardbot.cards.themes import THEMES
from cardbot.config import Settings
from cardbot.nudges import (
    HINT_GAP,
    Nudges,
    carousels_word,
    hint_text,
    send_nudges,
    weekly_text,
)
from cardbot.service import App


class FakeBot:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[tuple[int, str]] = []
        self.fail = fail

    async def send_message(self, user_id: int, text: str, **kwargs) -> None:
        if self.fail:
            raise RuntimeError("network is down")
        self.sent.append((user_id, text))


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
