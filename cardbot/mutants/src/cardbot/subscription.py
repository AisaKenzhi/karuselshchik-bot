"""Обязательная подписка на канал: бесплатные генерации только подписчикам."""

from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramAPIError

log = logging.getLogger(__name__)

NOT_MEMBER = frozenset({ChatMemberStatus.LEFT, ChatMemberStatus.KICKED})
from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_x_is_subscribed__mutmut: MutantDict = {}  # type: ignore # mutmut generated


@_mutmut_mutated(mutants_x_is_subscribed__mutmut)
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


async def x_is_subscribed__mutmut_orig(bot: Bot, channel: str, user_id: int) -> bool | None:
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


async def x_is_subscribed__mutmut_1(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_2(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return False
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_3(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = None
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_4(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=None, user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_5(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=None)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_6(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_7(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", )
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_8(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning(None, user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_9(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", None, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_10(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, None, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_11(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, None)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_12(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning(user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_13(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_14(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_15(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("subscription check failed for %s in @%s: %s", user_id, channel, )
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_16(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("XXsubscription check failed for %s in @%s: %sXX", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_17(bot: Bot, channel: str, user_id: int) -> bool | None:
    """True — подписан, False — нет, None — проверить не удалось.

    None не блокирует: если Telegram не отдал статус (бот не добавлен в канал,
    сеть), честнее пустить человека к его лимиту, чем запереть бота целиком.
    """
    if not channel:
        return True
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel}", user_id=user_id)
    except TelegramAPIError as exc:
        log.warning("SUBSCRIPTION CHECK FAILED FOR %S IN @%S: %S", user_id, channel, exc)
        return None
    return member.status not in NOT_MEMBER


async def x_is_subscribed__mutmut_18(bot: Bot, channel: str, user_id: int) -> bool | None:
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
    return member.status in NOT_MEMBER

mutants_x_is_subscribed__mutmut['_mutmut_orig'] = x_is_subscribed__mutmut_orig # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_1'] = x_is_subscribed__mutmut_1 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_2'] = x_is_subscribed__mutmut_2 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_3'] = x_is_subscribed__mutmut_3 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_4'] = x_is_subscribed__mutmut_4 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_5'] = x_is_subscribed__mutmut_5 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_6'] = x_is_subscribed__mutmut_6 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_7'] = x_is_subscribed__mutmut_7 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_8'] = x_is_subscribed__mutmut_8 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_9'] = x_is_subscribed__mutmut_9 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_10'] = x_is_subscribed__mutmut_10 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_11'] = x_is_subscribed__mutmut_11 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_12'] = x_is_subscribed__mutmut_12 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_13'] = x_is_subscribed__mutmut_13 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_14'] = x_is_subscribed__mutmut_14 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_15'] = x_is_subscribed__mutmut_15 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_16'] = x_is_subscribed__mutmut_16 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_17'] = x_is_subscribed__mutmut_17 # type: ignore # mutmut generated
mutants_x_is_subscribed__mutmut['x_is_subscribed__mutmut_18'] = x_is_subscribed__mutmut_18 # type: ignore # mutmut generated
