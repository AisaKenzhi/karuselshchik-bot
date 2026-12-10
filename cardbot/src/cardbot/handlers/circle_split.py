"""Нарезка длинного видео на серию кружков."""

from __future__ import annotations

import asyncio
import time

from aiogram import Bot, F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
)

from ..circle.render import VideoNoteError
from ..circle.transcribe import TranscriberUnavailable
from ..i18n import t
from ..limits import Overloaded
from ..metrics import (
    MATERIAL,
)
from ..service import (
    CIRCLE_ACCENT,
    App,
    cleanup,
)
from .helpers import _queue_hint, _refuse_quota
from .runtime import _lang, log, quota_key, router


@router.callback_query(F.data == "circle:split")
async def on_circle_split(callback: CallbackQuery, app: App, state: FSMContext, bot: Bot) -> None:
    """R5.4: нарезка подтверждена — транскрибация один раз, рендер по сегментам."""
    data = await state.get_data()
    file_id = data.get("split_file_id")
    duration = float(data.get("split_duration") or 0)
    if not file_id or duration <= 0:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.video_uzhe_ne"),
            show_alert=True,
        )
        return
    user_id = callback.from_user.id
    if app.guard.busy(user_id):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.tvoy_kruzhok_esch"),
            show_alert=True,
        )
        return

    from ..circle.clip import split_plan
    from ..service import build_circle_segments

    plan = split_plan(duration, app.settings.max_circle_seconds)
    total = len(plan)
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.narezayu_na_kruzhka", total=total),
    )
    await callback.answer()
    work = app.work_dir(user_id, "circle-split")
    source = work / "source.mp4"
    await bot.download(file_id, destination=source)

    try:
        async with app.guard.heavy(user_id):
            # квота за весь объём сразу: честно сказать «не хватит» до работы
            peeked = app.quota.peek(user_id)
            if not peeked.allowed:
                cleanup(work)
                await _refuse_quota(callback.message, peeked, app)
                return
            await callback.message.edit_text(
                t(_lang(app, callback.from_user), "bot.raspoznayu_rech_odin", total=total)
            )
            started = time.perf_counter()
            results = await asyncio.to_thread(
                build_circle_segments,
                source,
                plan,
                out_dir=work,
                transcriber=app.make_transcriber(),
                frame="ring",
                handle=app.handle,
                accent=CIRCLE_ACCENT,
                size=app.settings.circle_size,
                work_dir=app.settings.work_dir,
            )
            app.metrics.timing("circle", (time.perf_counter() - started) * 1000)
    except Overloaded as exc:
        cleanup(work)
        await callback.message.edit_text(
            t(_lang(app, callback.from_user), "bot.ochered_na_kruzhki2", hint=_queue_hint(exc))
        )
        return
    except (VideoNoteError, TranscriberUnavailable) as exc:
        log.warning("circle split failed: %s", exc)
        cleanup(work)
        await callback.message.edit_text(t(_lang(app, callback.from_user), "bot.ne_smog_narezat"))
        return

    sent = 0
    for index, result in enumerate(results):
        quota = app.quota.consume(quota_key(callback))
        if not quota.allowed:
            await callback.message.answer(
                t(
                    _lang(app, callback.from_user),
                    "bot.limit_ischerpan_na",
                    position=index + 1,
                    sent=sent,
                    total=total,
                )
            )
            break
        await bot.send_video_note(
            callback.message.chat.id,
            video_note=FSInputFile(result.video),
        )
        sent += 1
        app.metrics.bump_day(MATERIAL)
    if sent == total:
        await callback.message.edit_text(
            t(_lang(app, callback.from_user), "bot.gotovo_kruzhka_iz", total=total)
        )
    cleanup(work)
    await state.update_data(split_file_id=None, split_duration=None)
