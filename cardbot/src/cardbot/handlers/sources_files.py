"""Документы, голосовые и аудио как источники карусели."""

from __future__ import annotations

import asyncio
from pathlib import Path

from aiogram import Bot, F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
)

from ..circle.transcribe import TranscriberUnavailable
from ..i18n import t
from ..ocr import OcrError
from ..service import (
    App,
    cleanup,
)
from ..sources import (
    is_subtitle_file,
    parse_subtitles,
    words_to_text,
)
from ..textsplit import (
    MIN_SHORT_CHARS,
)
from .helpers import _oversized, _refuse_quota, _require_subscription
from .runtime import Flow, _lang, log, router
from .sourceops import IMAGE_SUFFIXES, _accept_source_text, _ocr_upload


@router.message(Flow.text, F.document)
async def on_source_document(
    message: Message, app: App, state: FSMContext, bot: Bot
) -> None:
    document = message.document
    name = document.file_name or ""
    suffix = Path(name).suffix.lower()
    mime = getattr(document, "mime_type", None) or ""
    if suffix in IMAGE_SUFFIXES or mime.startswith("image/"):
        if _oversized(document, app.settings):
            await message.answer(
                t(_lang(app, message.from_user), "bot.fayl_bolshe_mb3", app=app)

            )
            return
        if not await _require_subscription(message, app, bot):
            return
        quota = app.quota.peek(message.from_user.id)
        if not quota.allowed:
            await _refuse_quota(message, quota, app)
            return
        status = await message.answer(t(_lang(app, message.from_user), "bot.chitayu_tekst_so"))
        try:
            text = await _ocr_upload(
                message, app, bot, document.file_id, suffix or ".png"
            )
        except (OcrError, OSError) as exc:
            log.info("ocr failed: %s", exc)
            await status.edit_text(
                t(_lang(app, message.from_user), "bot.ne_poluchilos_prochitat2")
            )
            return
        if len(text) < MIN_SHORT_CHARS:
            await status.edit_text(
                t(_lang(app, message.from_user), "bot.na_kartinke_pochti")
            )
            return
        await status.edit_text(
            t(
                _lang(app, message.from_user),
                "bot.so_skrinshota_prochital",
                words=len(text.split()),
            ),
        )
        await _accept_source_text(message, app, state, text, bot)
        return
    if not is_subtitle_file(name):
        await message.answer(
            t(_lang(app, message.from_user), "bot.prinimayu_tekst_faylom")

        )
        return
    if _oversized(document, app.settings):
        await message.answer(
            t(_lang(app, message.from_user), "bot.fayl_bolshe_mb2", app=app)

        )
        return
    if not await _require_subscription(message, app, bot):
        return
    quota = app.quota.peek(message.from_user.id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return

    work = app.work_dir(message.from_user.id, "doc")
    source = work / f"source{suffix}"
    status = await message.answer(t(_lang(app, message.from_user), "bot.chitayu_fayl"))
    try:
        await bot.download(document.file_id, destination=source)
        data = source.read_bytes()
    except OSError:
        cleanup(work)
        await status.edit_text(t(_lang(app, message.from_user), "bot.fayl_ne_skachalsya"))
        return
    finally:
        cleanup(work)

    for encoding in ("utf-8-sig", "cp1251", "latin-1"):
        try:
            raw = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    text = parse_subtitles(raw) if suffix in {".srt", ".vtt"} else raw.strip()
    if not text:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.v_fayle_ne")
        )
        return
    await status.edit_text(
        t(_lang(app, message.from_user), "bot.iz_fayla_dostal", words=len(text.split())),
    )
    await _accept_source_text(message, app, state, text, bot)


@router.message(Flow.text, F.voice | F.audio)
async def on_source_voice(
    message: Message, app: App, state: FSMContext, bot: Bot
) -> None:
    media = message.voice or message.audio
    duration = getattr(media, "duration", 0) or 0
    if duration > app.settings.max_voice_seconds:
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.golosovoe_dlinnoe_s",
                duration=duration,
                limit_seconds=int(app.settings.max_voice_seconds),
            )

        )
        return
    if _oversized(media, app.settings):
        await message.answer(
            t(_lang(app, message.from_user), "bot.fayl_bolshe_mb", app=app)

        )
        return
    if not await _require_subscription(message, app, bot):
        return
    quota = app.quota.peek(message.from_user.id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return

    work = app.work_dir(message.from_user.id, "voice")
    source = work / "source.oga"
    status = await message.answer(t(_lang(app, message.from_user), "bot.skachivayu_i_slushayu"))
    await bot.download(media.file_id, destination=source)
    try:
        words = await asyncio.to_thread(app.make_transcriber().words, source)
    except TranscriberUnavailable as exc:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.raspoznavanie_rechi_ne2", exc=exc)

        )
        cleanup(work)
        return
    finally:
        cleanup(work)

    words = words if isinstance(words, tuple) else tuple(words)
    text = words_to_text(words)
    if text:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.rasslyshal_simvolov", chars=len(text)),
        )
        await _accept_source_text(message, app, state, text, bot)
    else:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.rech_ne_rasslyshal")

        )
