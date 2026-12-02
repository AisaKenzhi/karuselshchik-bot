"""R4.10: недельная сводка и подсказки про шаблоны, которые не пробовали.

Сводка — раз в неделю активным: сколько сделал за неделю и сколько осталось
на сегодня. Подсказка — не чаще раза в 72 часа и только про незнакомый шаблон.
Оба сообщения отмечаются в базе до отправки, поэтому сбой сети или перезапуск
бота не превращаются в очередь повторов.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from aiogram import Bot

from .cards.themes import THEMES
from .db import open_db

if TYPE_CHECKING:
    from .service import App

log = logging.getLogger(__name__)

DEFAULT_INTERVAL = 6 * 3600.0
WEEK_DAYS = 7
HINT_GAP = timedelta(hours=72)


def _plural(count: int, one: str, few: str, many: str) -> str:
    """Русское склонение: 1 карусель, 2 карусели, 5 каруселей, 11 каруселей.

    Это правило языка, а не частный случай: форму «одна» берут числа с последней
    цифрой 1, кроме 11; форму «две» — с последней цифрой 2–4, кроме 12–14;
    всё остальное — «пять».
    """
    tail = abs(int(count)) % 100
    if 11 <= tail <= 14:
        return many
    last = tail % 10
    if last == 1:
        return one
    if 2 <= last <= 4:
        return few
    return many


def carousels_word(count: int) -> str:
    return _plural(count, "карусель", "карусели", "каруселей")


def weekly_text(made: int, remaining: int, plan: str) -> str:
    if made == 0:
        body = "📊 Неделя: новых каруселей не было. Всё в порядке — начнём, когда захочешь."
    else:
        body = (
            f"📊 Неделя: ты собрал {made} {carousels_word(made)}. "
            f"На сегодня осталось {remaining}."
        )
    if plan == "pro":
        return body + "\nPRO действует, лимит большой — можно не экономить."
    return body + "\nОдно сообщение с текстом — и карусель готова за минуту."


def hint_text(theme_label: str) -> str:
    return (
        f"💡 Ты ещё не пробовал шаблон «{theme_label}». "
        "Пришли любую заметку — соберу на нём, посмотришь, как смотрится."
    )


class Nudges:
    """Отметки: когда ушла недельная сводка и какая подсказка была последней."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS nudges ("
                " user_id INTEGER PRIMARY KEY,"
                " weekly_at TEXT,"
                " hint_theme TEXT,"
                " hint_at TEXT)"
            )

    def _row(self, user_id: int) -> tuple[str | None, str | None, str | None]:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT weekly_at, hint_theme, hint_at FROM nudges WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return (None, None, None)
        return (row["weekly_at"], row["hint_theme"], row["hint_at"])

    def weekly_due(self, user_id: int, *, now: datetime | None = None) -> bool:
        moment = now or datetime.now(UTC)
        weekly_at, _, _ = self._row(user_id)
        if not weekly_at:
            return True
        try:
            last = datetime.fromisoformat(weekly_at)
        except ValueError:
            return True
        if last.tzinfo is None:
            last = last.replace(tzinfo=UTC)
        return moment - last >= timedelta(days=WEEK_DAYS)

    def mark_weekly(self, user_id: int, *, now: datetime | None = None) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, weekly_at) VALUES(?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET weekly_at = excluded.weekly_at",
                (user_id, moment),
            )

    def next_hint(
        self, user_id: int, used: set[str], *, now: datetime | None = None
    ) -> str | None:
        """Незнакомый шаблон по кругу; None — все изучены или недавно была подсказка."""
        moment = now or datetime.now(UTC)
        _, last_theme, hint_at = self._row(user_id)
        if hint_at:
            try:
                last = datetime.fromisoformat(hint_at)
                if last.tzinfo is None:
                    last = last.replace(tzinfo=UTC)
                if moment - last < HINT_GAP:
                    return None
            except ValueError:
                pass
        fresh = [key for key in THEMES if key not in used]
        if not fresh:
            return None
        if last_theme in fresh:
            start = fresh.index(last_theme) + 1
            fresh = fresh[start:] + fresh[:start]
        return fresh[0]

    def mark_hint(
        self, user_id: int, theme: str, *, now: datetime | None = None
    ) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO nudges(user_id, hint_theme, hint_at) VALUES(?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET hint_theme = excluded.hint_theme,"
                " hint_at = excluded.hint_at",
                (user_id, theme, moment),
            )


async def send_nudges(bot: Bot, app: App, *, now: datetime | None = None) -> int:
    """Один проход: сводка недели, иначе подсказка. Возвращает число сообщений."""
    moment = now or datetime.now(UTC)
    since = (moment - timedelta(days=WEEK_DAYS - 1)).date().isoformat()
    sent = 0
    for user_id in app.quota.activity(since):
        if app.quota.is_banned(user_id):
            continue
        made = app.quota.week_usage(user_id, now=moment)
        if app.nudges.weekly_due(user_id, now=moment):
            remaining = app.quota.peek(user_id, now=moment).remaining
            app.nudges.mark_weekly(user_id, now=moment)
            try:
                await bot.send_message(
                    user_id, weekly_text(made, remaining, app.quota.plan(user_id))
                )
            except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть, лимиты
                log.info("weekly summary skipped for %s: %s", user_id, exc)
                continue
            sent += 1
            continue
        used = {item.theme for item in app.library.made_since(user_id, "")}
        theme = app.nudges.next_hint(user_id, used, now=moment)
        if theme is None:
            continue
        app.nudges.mark_hint(user_id, theme, now=moment)
        try:
            await bot.send_message(user_id, hint_text(THEMES[theme].name))
        except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть, лимиты
            log.info("theme hint skipped for %s: %s", user_id, exc)
            continue
        sent += 1
    return sent


async def run_nudges(
    bot: Bot, app: App, *, interval: float = DEFAULT_INTERVAL
) -> None:
    while True:
        try:
            await send_nudges(bot, app)
        except Exception:  # noqa: BLE001 - фоновая задача не должна умирать
            log.exception("nudges pass failed")
        await asyncio.sleep(interval)
