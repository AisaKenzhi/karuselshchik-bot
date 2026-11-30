"""Обязательная подписка на канал: бесплатные генерации только подписчикам."""

from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramAPIError

log = logging.getLogger(__name__)

NOT_MEMBER = frozenset({ChatMemberStatus.LEFT, ChatMemberStatus.KICKED})


async def is_subscribed(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER
