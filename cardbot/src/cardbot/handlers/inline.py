"""Инлайн-режим, fallback и ошибки бота."""

from __future__ import annotations

import asyncio

from aiogram import Bot
from aiogram.types import (
    ErrorEvent,
    FSInputFile,
    InlineQuery,
    InputMediaPhoto,
    Message,
)

from ..i18n import t
from ..inline import build_inline_results, build_text_results
from ..metrics import (
    ERROR,
)
from ..plans import Plan
from ..service import (
    App,
    BlockedTheme,
    build_carousel,
    cleanup,
)
from ..textsplit import (
    TextTooShort,
)
from ..workspace import brand_owner
from .helpers import DOC_PREFIX
from .keyboards import menu_keyboard
from .runtime import _blocked_check, _lang, log, router


async def _publish_cards(bot: Bot, user_id: int, paths) -> list[str]:
    """Грузит карточки тихим альбомом в личку: инлайну нужны file_id, не файлы."""
    try:
        if len(paths) == 1:
            single = await bot.send_photo(
                user_id, FSInputFile(paths[0]), disable_notification=True
            )
            return [single.photo[-1].file_id]
        sent = await bot.send_media_group(
            user_id,
            [InputMediaPhoto(media=FSInputFile(path)) for path in paths],
            disable_notification=True,
        )
    except Exception as exc:  # noqa: BLE001 - нет диалога с ботом, лимиты, сеть
        log.info("inline publish skipped: %s", exc)
        return []
    return [item.photo[-1].file_id for item in sent if item.photo]


@router.inline_query()
async def on_inline(query: InlineQuery, app: App, bot: Bot) -> None:
    text = (query.query or "").strip()
    if len(text) >= app.settings.min_source_chars:
        out_dir = app.work_dir(query.from_user.id, "inline")
        result = None
        try:
            result = await asyncio.to_thread(
                build_carousel,
                text,
                out_dir=out_dir,
                theme="minimal",
                handle=app.handle,
                with_watermark=app.quota.plan(query.from_user.id) != Plan.PRO,
                min_chars=app.settings.min_source_chars,
                max_cards=min(app.settings.max_cards, 5),
                size=(app.settings.card_width, app.settings.card_height),
                accent=app.brand.accent_text_for(*brand_owner(app.teams, query.from_user.id)),
                logo=app.brand.logo_for(*brand_owner(app.teams, query.from_user.id)),
                blocked_check=_blocked_check(app),
            )
        except BlockedTheme:
            await query.answer(
                results=[], switch_pm_text="Эта тема сейчас недоступна", cache_time=1
            )
            return
        except TextTooShort:
            result = None
        if result is not None:
            file_ids = await _publish_cards(bot, query.from_user.id, result.paths)
            cleanup(out_dir)
            if file_ids:
                await query.answer(
                    build_text_results(
                        file_ids,
                        bot_username=app.settings.bot_username,
                        title=result.deck.title,
                        total=len(result.paths),
                    ),
                    cache_time=0,
                    is_personal=True,
                )
                return
        else:
            cleanup(out_dir)
    items = [
        item
        for item in app.library.recent(query.from_user.id, limit=25)
        if not any(file_id.startswith(DOC_PREFIX) for file_id in item.file_ids)
    ]
    results = build_inline_results(
        items, bot_username=app.settings.bot_username, query=query.query
    )
    await query.answer(results, cache_time=5, is_personal=True)


@router.message()
async def fallback(message: Message, app: App) -> None:
    await message.answer(
        t(_lang(app, message.from_user), "bot.prishli_tekst_karusel"),
        reply_markup=menu_keyboard(app),
    )


def _update_kind(update) -> str:
    """Только вид апдейта — ни текстов, ни id людей в ленте быть не должно."""
    for name in ("message", "edited_message", "callback_query", "inline_query", "channel_post"):
        if getattr(update, name, None) is not None:
            return name
    return "update"


async def on_bot_error(event: ErrorEvent, app: App) -> bool:
    """Одна точка логирования ошибок: пишем, считаем, не молчим в чате."""
    log.exception("handler failed: %s", event.exception, exc_info=event.exception)
    app.metrics.bump(ERROR)
    app.errors.record(event.exception, where=_update_kind(event.update))
    app.error_spike.record()
    message = getattr(event.update, "message", None)
    if message is not None:
        try:
            await message.answer(
                t(_lang(app, message.from_user), "bot.chtoto_slomalos_na")

            )
        except Exception:  # noqa: BLE001 - уведомление уже после сбоя
            log.warning("could not notify user about the error")
    return True
