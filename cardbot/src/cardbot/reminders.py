"""Мягкое напоминание: карусель сделана сутки назад, а файлы так и не забрали.

Пишет один раз на карусель. Отметка reminded ставится до отправки, поэтому сбой
сети не превращается в очередь повторов, а перезапуск бота не дублирует сообщения.
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

if TYPE_CHECKING:
    from .service import App

log = logging.getLogger(__name__)

DEFAULT_INTERVAL = 1800.0
DEFAULT_AGE_HOURS = 24


def reminder_text(title: str) -> str:
    short = title[:60] + ("…" if len(title) > 60 else "")
    return (
        f"«{short}» так и лежит у меня в истории.\n"
        "Если собирался выложить — вот она, файлы никуда не делись. "
        "Не нужна — просто не отвечай."
    )


def reminder_keyboard(item_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📤 Переслать ещё раз", callback_data=f"hist:s:{item_id}"
                )
            ]
        ]
    )


async def send_reminders(bot: Bot, app: App, *, age_hours: int = DEFAULT_AGE_HOURS) -> int:
    """Один проход: возвращает, сколько напоминаний ушло."""
    sent = 0
    for item in app.library.due_reminders(age_hours=age_hours):
        app.library.mark_reminded(item.id)
        try:
            await bot.send_message(
                item.user_id,
                reminder_text(item.title),
                reply_markup=reminder_keyboard(item.id),
            )
        except Exception as exc:  # noqa: BLE001 - заблокировал бота, сеть, лимиты
            log.info("reminder skipped for %s: %s", item.user_id, exc)
            continue
        sent += 1
    return sent


async def run_reminders(
    bot: Bot,
    app: App,
    *,
    interval: float = DEFAULT_INTERVAL,
    age_hours: int = DEFAULT_AGE_HOURS,
) -> None:
    while True:
        try:
            await send_reminders(bot, app, age_hours=age_hours)
        except Exception:  # noqa: BLE001 - фоновая задача не должна умирать
            log.exception("reminder pass failed")
        await asyncio.sleep(interval)
