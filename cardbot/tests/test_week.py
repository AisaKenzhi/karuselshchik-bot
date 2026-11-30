from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from cardbot.bot import on_week
from cardbot.library import Library


class _Message:
    def __init__(self) -> None:
        self.from_user = SimpleNamespace(id=1, language_code="ru")
        self.answers: list[str] = []

    async def answer(self, text: str, reply_markup=None) -> None:
        self.answers.append(text)


def test_made_since_filters_by_date(tmp_path):
    lib = Library(tmp_path / "bot.db")
    now = datetime.now(UTC)
    lib.add(1, "Свежая", "minimal", ["f1"], now=now)
    lib.add(1, "Старая", "neon", ["f2"], now=now - timedelta(days=10))
    lib.add(2, "Чужая", "minimal", ["f3"], now=now)

    since = (now - timedelta(days=7)).date().isoformat()
    found = lib.made_since(1, since)

    assert [item.title for item in found] == ["Свежая"]


def test_week_report_counts_and_suggests_themes(tmp_path):
    lib = Library(tmp_path / "bot.db")
    now = datetime.now(UTC)
    lib.add(1, "Про кофе", "minimal", ["f1"], now=now)
    lib.add(1, "Про чай", "minimal", ["f2"], now=now)
    quota = SimpleNamespace(
        peek=lambda user_id: SimpleNamespace(
            plan="free", used=2, limit=5, remaining=3
        )
    )
    app = SimpleNamespace(library=lib, quota=quota)
    message = _Message()

    asyncio.run(on_week(message, app))

    text = message.answers[0]
    assert "каруселей: 2" in text
    assert "Про кофе" in text
    assert "Не пробовал темы:" in text
    assert "Неон" in text or "неон" in text
