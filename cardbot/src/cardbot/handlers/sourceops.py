"""Приём и нормализация исходного текста для карусели."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable
from pathlib import Path

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
)

from .. import ocr
from ..cards.formats import DEFAULT_FORMAT
from ..factcheck import numbers_warning
from ..i18n import t
from ..metrics import (
    DEMO,
    MATERIAL,
)
from ..ocr import OcrError
from ..service import (
    App,
    cleanup,
)
from ..textsplit import (
    MIN_SHORT_CHARS,
)
from .helpers import _quota_line, _refuse_quota, _require_subscription
from .keyboards import themes_keyboard
from .runtime import MAX_SOURCE_CHARS, Flow, _lang, in_group, log


async def _timed_source(app: App, fetch: Awaitable[str]) -> str:
    """Загрузка статьи со замером — цифры попадают на экран «Скорость»."""
    started = time.perf_counter()
    try:
        return await fetch
    finally:
        app.metrics.timing("source", (time.perf_counter() - started) * 1000)


IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


async def _ocr_upload(
    message: Message, app: App, bot: Bot, file_id: str, suffix: str
) -> str:
    """Скачивает картинку во временную папку и отдаёт её tesseract."""
    work = app.work_dir(message.from_user.id, "ocr")
    source = work / f"shot{suffix}"
    try:
        await bot.download(file_id, destination=source)
        return ocr.recognize(source)
    finally:
        cleanup(work)


ALBUM_WINDOW = 1.2


def _album_buffers(app: App) -> dict[str, list]:
    return app.extra.setdefault("albums", {})


def _collect_album(message: Message, app: App, state: FSMContext, bot: Bot, group: str) -> None:
    """Копит подписи альбома: Telegram присылает каждое фото отдельным апдейтом."""
    buffers = _album_buffers(app)
    buffers.setdefault(group, []).append(message)
    tasks = app.extra.setdefault("album_tasks", {})
    if group in tasks:
        return

    async def flush() -> None:
        await asyncio.sleep(ALBUM_WINDOW)
        messages = buffers.pop(group, [])
        tasks.pop(group, None)
        messages.sort(key=lambda item: item.message_id)
        captions = [(item.caption or "").strip() for item in messages]
        text = "\n\n".join(dict.fromkeys(part for part in captions if part))
        if not text:
            shots = [item for item in messages if getattr(item, "photo", None)]
            parts: list[str] = []
            if shots and ocr.available():
                await message.answer(t(_lang(app, message.from_user), "bot.chitayu_tekst_so2"))
                for item in shots:
                    try:
                        part = await _ocr_upload(
                            item, app, bot, item.photo[-1].file_id, ".jpg"
                        )
                    except (OcrError, OSError) as exc:
                        log.info("ocr failed in album: %s", exc)
                        continue
                    if len(part) >= MIN_SHORT_CHARS:
                        parts.append(part)
            text = "\n\n".join(dict.fromkeys(parts))
        if not text:
            await message.answer(
                t(_lang(app, message.from_user), "bot.v_albome_net")

            )
            return
        await _accept_source_text(messages[0], app, state, text, bot)

    tasks[group] = asyncio.create_task(flush())


async def _accept_source_text(
    message: Message,
    app: App,
    state: FSMContext,
    text: str,
    bot: Bot | None = None,
    cover: Path | None = None,
    demo: bool = False,
    user=None,
) -> None:
    user = user or message.from_user
    lang = _lang(app, user)
    if len(text) < MIN_SHORT_CHARS:
        await message.answer(
            t(lang, "too_short", chars=len(text), min=MIN_SHORT_CHARS)
            + t(lang, "too_short_hint")
        )
        return
    if len(text) > MAX_SOURCE_CHARS:
        await message.answer(
            t(lang, "too_long", chars=len(text), max=MAX_SOURCE_CHARS)
        )
        return
    if not demo:
        guard = getattr(app, "spam", None)
        reason = guard.check(user.id, text) if guard is not None else None
        if reason:
            await message.answer(t(lang, f"spam.{reason}"))
    if bot is not None and not await _require_subscription(message, app, bot, user=user):
        return
    quota_id = message.chat.id if in_group(message) else user.id
    quota = app.quota.peek(quota_id)
    if demo:
        app.metrics.bump_day(DEMO)
        note = (
            "Это пример на встроенном тексте — лимит не тратится и в статистику "
            "не идёт. Дальше можно прислать своё сообщением.\n\n"
        )
    else:
        if not quota.allowed:
            await _refuse_quota(message, quota, app)
            return
        quota = app.quota.consume(quota_id)
        app.metrics.bump_day(MATERIAL)
        note = ""
    from ..workspace import brand_owner

    kit = app.brand.active_kit(*brand_owner(app.teams, user.id))
    kit_fmt = kit.fmt if kit is not None and kit.fmt else DEFAULT_FORMAT
    pinned = kit.template if kit is not None else None
    await state.update_data(
        text=text, format=kit_fmt, cover=str(cover) if cover else None, pinned=pinned
    )
    await state.set_state(Flow.theme)
    await message.answer(
        note
        + numbers_warning(text)
        + t(lang, "theme.prompt", chars=len(text))
        + _quota_line(quota, lang=lang)
        + t(lang, "theme.formats"),
        reply_markup=themes_keyboard(kit_fmt, pinned),
    )
