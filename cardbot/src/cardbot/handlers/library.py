"""Личная библиотека, поиск, выдача и удаление каруселей."""

from __future__ import annotations

import asyncio
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

from aiogram import F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InputMediaDocument,
    InputMediaPhoto,
    Message,
)

from ..ab import cta_variant, metric_taken
from ..cards.themes import THEMES
from ..i18n import t
from ..service import (
    App,
)
from ..share import encode_share_text
from .helpers import DOC_PREFIX, _quota_line, _zip_item
from .keyboards import history_keyboard, menu_keyboard, search_keyboard
from .runtime import _lang, router


@router.message(Command("share"))
async def on_share(message: Message, app: App) -> None:
    parts = (message.text or "").split(maxsplit=1)
    text = parts[1] if len(parts) > 1 else ""
    if not text.strip() and message.reply_to_message is not None:
        reply = message.reply_to_message
        text = reply.text or reply.caption or ""
    if not text.strip():
        await message.answer(
            t(_lang(app, message.from_user), "bot.napishi_tekst_posle")

        )
        return
    payload = encode_share_text(text)
    if payload is None:
        await message.answer(
            t(_lang(app, message.from_user), "bot.tekst_dlya_ssylki")

        )
        return
    link = f"https://t.me/{app.settings.bot_username}?start={payload}"
    await message.answer(t(_lang(app, message.from_user), "bot.ssylka_otkryvaet_bota", link=link))


@router.message(Command("history"))
async def on_history(message: Message, app: App) -> None:
    items = app.library.recent(message.from_user.id, 20)
    if not items:
        await message.answer(
            t(_lang(app, message.from_user), "bot.istoriya_pusta_pokazhi"),
            reply_markup=menu_keyboard(app),
        )
        return
    await message.answer(
        t(_lang(app, message.from_user), "bot.poslednie_karuseli_pereslat"),
        reply_markup=history_keyboard(items),
    )


@router.message(Command("week"))
async def on_week(message: Message, app: App) -> None:
    user_id = message.from_user.id
    since = (datetime.now(UTC) - timedelta(days=7)).date().isoformat()
    made = app.library.made_since(user_id, since)
    quota = app.quota.peek(user_id)
    used_themes = {item.theme for item in made}
    fresh = [THEMES[key].name for key in THEMES if key not in used_themes][:3]
    lines = [f"За последние 7 дней каруселей: {len(made)}."]
    if made:
        titles = ", ".join(item.title[:30] for item in made[:3])
        lines.append(f"Последние: {titles}.")
    lines.append(_quota_line(quota))
    if fresh:
        lines.append("Не пробовал темы: " + ", ".join(fresh) + ".")
    await message.answer("\n".join(lines))


@router.message(Command("find"))
async def on_find(message: Message, app: App) -> None:
    parts = (message.text or "").split(maxsplit=1)
    query = parts[1].strip() if len(parts) > 1 else ""
    if not query:
        await message.answer(
            t(_lang(app, message.from_user), "bot.napishi_slovo_posle"),
            reply_markup=menu_keyboard(app),
        )
        return
    items = app.library.search(message.from_user.id, query, 10)
    if not items:
        await message.answer(t(_lang(app, message.from_user), "bot.po_nichego_ne", query=query))
        return
    await message.answer(
        t(_lang(app, message.from_user), "bot.nashl_po_pereslat", query=query),
        reply_markup=search_keyboard(items),
    )


@router.callback_query(F.data.startswith("deli:"))
async def on_history_delete(callback: CallbackQuery, app: App) -> None:
    tail = (callback.data or "").split(":", 1)[1]
    if not tail.isdigit():
        await callback.answer(t(_lang(app, callback.from_user), "bot.knopka_ustarela"))
        return
    item_id = int(tail)
    item = app.library.get(item_id, callback.from_user.id)
    if item is None:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eta_karusel_uzhe"),
            show_alert=True,
        )
        return
    if item.dir:
        folder = Path(item.dir)
        shutil.rmtree(folder, ignore_errors=True)
        (folder.parent / f"{folder.name}.zip").unlink(missing_ok=True)
        (folder.parent / f"{folder.name}.pdf").unlink(missing_ok=True)
    app.library.remove(item.id)
    await callback.answer(t(_lang(app, callback.from_user), "bot.udaleno"))
    if callback.message is not None:
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except TelegramBadRequest:
            pass


@router.callback_query(F.data.startswith("hist:"))
async def on_history_action(callback: CallbackQuery, app: App) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3 or not parts[2].isdigit():
        await callback.answer(t(_lang(app, callback.from_user), "bot.knopka_ustarela"))
        return
    action, item_id = parts[1], int(parts[2])
    item = app.library.get(item_id, callback.from_user.id)
    if item is None:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eta_karusel_uzhe"),
            show_alert=True,
        )
        return
    if action == "s":
        media = [
            InputMediaDocument(media=file_id.removeprefix(DOC_PREFIX))
            if file_id.startswith(DOC_PREFIX)
            else InputMediaPhoto(media=file_id)
            for file_id in item.file_ids
        ]
        await callback.message.answer_media_group(media)
    else:
        archive = await asyncio.to_thread(_zip_item, item)
        if archive is None:
            await callback.answer(
                t(_lang(app, callback.from_user), "bot.fayly_karuseli_uzhe"),
                show_alert=True,
            )
            return
        await callback.message.answer_document(
            FSInputFile(archive, filename=f"carousel-{item.id}.zip")
        )
    app.library.mark_claimed(item.id, callback.from_user.id)
    app.metrics.bump_day(metric_taken(cta_variant(callback.from_user.id)))
    await callback.answer(t(_lang(app, callback.from_user), "bot.otpravlyayu"))
