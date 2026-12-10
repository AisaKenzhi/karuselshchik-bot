from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from cardbot.library import Library
from cardbot.reminders import reminder_text, send_reminders

NOW = datetime(2026, 11, 29, 12, tzinfo=UTC)


def _item(lib: Library, user_id: int, moment: datetime) -> int:
    return lib.add(user_id, "Заголовок карусели", "minimal", ["file-1"], now=moment)


class _FakeBot:
    def __init__(self, fail_for: int | None = None) -> None:
        self.sent: list[tuple[int, str]] = []
        self.fail_for = fail_for

    async def send_message(self, user_id: int, text: str, reply_markup=None) -> None:
        if user_id == self.fail_for:
            raise RuntimeError("bot was blocked by the user")
        self.sent.append((user_id, text))


def test_reminder_text_is_short_and_names_the_carousel():
    text = reminder_text("Очень длинный заголовок " * 10)
    assert text.startswith("«Очень длинный заголовок")
    assert len(text.splitlines()[0]) < 100


def test_send_reminders_once_per_item(tmp_path):
    lib = Library(tmp_path / "bot.db")
    app = SimpleNamespace(library=lib)
    _item(lib, 1, NOW - timedelta(hours=30))
    bot = _FakeBot()

    assert asyncio.run(send_reminders(bot, app, age_hours=24)) == 1
    assert len(bot.sent) == 1
    assert asyncio.run(send_reminders(bot, app, age_hours=24)) == 0


def test_failed_reminder_is_not_retried_forever(tmp_path):
    lib = Library(tmp_path / "bot.db")
    app = SimpleNamespace(library=lib)
    _item(lib, 7, NOW - timedelta(hours=30))
    bot = _FakeBot(fail_for=7)

    assert asyncio.run(send_reminders(bot, app, age_hours=24)) == 0
    assert lib.due_reminders(age_hours=24) == []
