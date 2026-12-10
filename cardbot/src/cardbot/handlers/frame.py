"""Выбор рамки кружка и отправка результата."""

from __future__ import annotations

import asyncio
from pathlib import Path

from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    Message,
)

from ..circle.render import VideoNoteError, build_video_note
from ..circle.subs import Cue, Word
from ..i18n import t
from ..limits import Overloaded
from ..service import (
    CIRCLE_ACCENT,
    App,
)
from .runtime import _lang, log, router


@router.callback_query(F.data.startswith("frame:"))
async def on_frame(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    frame = callback.data.split(":", 1)[1]
    data = await state.get_data()
    raw = data.get("cues") or []
    if not raw:
        await callback.message.answer(t(_lang(app, callback.from_user), "bot.video_uzhe_ne2"))
        await callback.answer()
        return
    cues = tuple(
        Cue(start, end, tuple(Word(text, ws, we) for text, ws, we in words))
        for start, end, words in raw
    )
    work = app.work_dir(callback.from_user.id, "circle")
    source = work / "source.mp4"
    if not source.exists():
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.ishodnik_udaln_prishli"),
        )
        await callback.answer()
        return
    await callback.answer(t(_lang(app, callback.from_user), "bot.peresobirayu"))

    out = work / f"circle-{frame}.mp4"
    try:
        async with app.guard.heavy(callback.from_user.id):
            await asyncio.to_thread(
                build_video_note,
                source,
                out,
                cues,
                frame=frame,
                accent=CIRCLE_ACCENT,
                handle=app.handle,
                size=app.settings.circle_size,
                max_seconds=app.settings.max_circle_seconds,
                work_dir=app.settings.work_dir,
            )
    except Overloaded:
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.ochered_zanyata_nazhmi"),
        )
        return
    except TimeoutError:
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.peresborka_ne_ulozhilas"),
        )
        return
    except VideoNoteError as exc:
        log.warning("frame rerender failed: %s", exc)
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.ne_poluchilos_peresobrat"),
        )
        return
    await _send_note(callback.message, app, out)


async def _send_note(message: Message, app: App, path: Path) -> None:
    info = app.media_info(path)
    await message.answer_video_note(
        FSInputFile(path),
        duration=int(round(info["duration"])),
        length=app.settings.circle_size,
    )
