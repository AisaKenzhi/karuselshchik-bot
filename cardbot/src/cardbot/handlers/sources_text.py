"""Текстовые и фотографические источники карусели."""

from __future__ import annotations

from pathlib import Path

from aiogram import Bot, F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
)

from ..i18n import t
from ..ocr import OcrError
from ..service import (
    App,
)
from ..sources import (
    SourceError,
    fetch_article,
    fetch_cover,
    fetch_post,
    find_url,
    is_telegram_post,
    save_cover,
)
from ..textsplit import (
    MIN_SHORT_CHARS,
)
from .helpers import _refuse_quota, _require_subscription
from .runtime import Flow, _lang, log, quota_key, router
from .sourceops import _accept_source_text, _collect_album, _ocr_upload, _timed_source


@router.message(Flow.text, F.text | F.caption)
async def on_source_text(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    group = getattr(message, "media_group_id", None)
    if group:
        _collect_album(message, app, state, bot, group)
        return
    raw = (message.text or message.caption or "").strip()
    url = find_url(raw)
    text = raw
    status: Message | None = None
    if url and len(raw) < app.settings.min_source_chars * 2:
        post = is_telegram_post(url)
        status = await message.answer(
            "⏳ Читаю пост в Telegram…" if post else "⏳ Читаю статью по ссылке…"
        )
        cover: Path | None = None
        try:
            text = await _timed_source(app, fetch_post(url) if post else fetch_article(url))
            if not post:
                data = await fetch_cover(url)
                if data:
                    cover = save_cover(app.settings.data_dir / "covers", data)
        except SourceError as exc:
            await status.edit_text(
                t(_lang(app, message.from_user), "bot.ssylku_ne_poluchilos", exc=exc)

            )
            return
        read_key = "bot.post_prochitan" if post else "bot.statya_prochitana"
        await status.edit_text(
            t(_lang(app, message.from_user), read_key, chars=len(text))
        )
        await _accept_source_text(message, app, state, text, bot, cover=cover)
        return
    await _accept_source_text(message, app, state, text, bot)


@router.message(Flow.text, F.photo)
async def on_source_photo(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    group = getattr(message, "media_group_id", None)
    if group:
        _collect_album(message, app, state, bot, group)
        return
    if not await _require_subscription(message, app, bot):
        return
    quota = app.quota.peek(quota_key(message))
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return
    status = await message.answer(t(_lang(app, message.from_user), "bot.chitayu_tekst_so"))
    try:
        text = await _ocr_upload(message, app, bot, message.photo[-1].file_id, ".jpg")
    except (OcrError, OSError) as exc:
        log.info("ocr failed: %s", exc)
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.ne_poluchilos_prochitat")

        )
        return
    if len(text) < MIN_SHORT_CHARS:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.na_skrinshote_pochti")
        )
        return
    await status.edit_text(
        t(_lang(app, message.from_user), "bot.so_skrinshota_prochital2", words=len(text.split())),
    )
    await _accept_source_text(message, app, state, text, bot)
