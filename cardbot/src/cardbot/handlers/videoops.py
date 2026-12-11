"""Выдача видео-карусели: кнопка после выдачи слайдов → mp4 в ответ."""
from __future__ import annotations

import asyncio
import time
from pathlib import Path

from aiogram import F
from aiogram.types import BufferedInputFile, CallbackQuery

from ..cards.video import build_video, video_duration
from ..i18n import t
from .runtime import App, _lang, log, router


@router.callback_query(F.data.regexp(r"^video:(\d+)$").as_("match"))
async def on_video_carousel(callback: CallbackQuery, app: App, match) -> None:
    user_id = callback.from_user.id
    lang = _lang(app, callback.from_user)
    item_id = int(match.group(1))
    item = app.library.get(item_id, user_id)
    if item is None or not item.dir or not Path(item.dir).is_dir():
        await callback.answer(t(lang, "bot.video_net_dannyh"), show_alert=True)
        return
    cards = sorted(Path(item.dir).glob("card_*.png"))
    if len(cards) < 2:
        await callback.answer(t(lang, "bot.video_net_dannyh"), show_alert=True)
        return
    await callback.answer()
    status = await callback.message.answer(t(lang, "bot.video_sobirayu"))
    out_path = Path(item.dir) / "carousel.mp4"
    try:
        started = time.perf_counter()
        async with app.guard.heavy(user_id):
            await asyncio.to_thread(build_video, cards, out_path)
        app.metrics.timing("video", (time.perf_counter() - started) * 1000)
    except Exception:  # noqa: BLE001 - ffmpeg может упасть по-разному, пользователю важен отказ
        log.warning("video build failed", exc_info=True)
        await status.edit_text(t(lang, "bot.video_ne_sobral"))
        return
    await status.delete()
    await callback.message.answer_video(
        BufferedInputFile(out_path.read_bytes(), filename="carousel.mp4"),
        caption=t(
            lang, "bot.video_gotovo",
            cards=len(cards), seconds=int(video_duration(len(cards))),
        ),
    )
