"""Видео и генерация кружка."""

from __future__ import annotations

import asyncio
import time

from aiogram import Bot, F
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
)

from ..circle.render import VideoNoteError, VideoTooLong
from ..circle.subs import SUB_STYLES
from ..circle.transcribe import TranscriberUnavailable
from ..i18n import t
from ..limits import Overloaded
from ..metrics import (
    CIRCLE,
    MATERIAL,
)
from ..prefs import Prefs
from ..service import (
    CIRCLE_ACCENT,
    App,
    build_circle,
    cleanup,
)
from .frame import _send_note
from .helpers import _oversized, _queue_hint, _refuse_quota, _require_subscription
from .keyboards import frames_keyboard
from .runtime import Flow, _circle_audio_args, _lang, log, quota_key, router


@router.message(Flow.video, F.video | F.video_note)
async def on_video(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    media = message.video_note or message.video
    mime = (getattr(media, "mime_type", "") or "").lower()
    if not message.video_note and mime and not mime.startswith("video/"):
        await message.answer(t(_lang(app, message.from_user), "bot.eto_ne_video"))
        return
    if _oversized(media, app.settings):
        await message.answer(
            t(_lang(app, message.from_user), "bot.video_bolshe_mb", app=app)

        )
        return
    if media.duration and media.duration > app.settings.max_circle_seconds:
        # R5.4: длинное видео не отвергаем — предлагаем нарезку на кружки
        cap = app.settings.max_circle_seconds * 10  # больше 10 минут всё равно не тянем
        if media.duration <= cap:
            from aiogram.utils.keyboard import InlineKeyboardBuilder

            from ..circle.clip import split_plan

            plan = split_plan(float(media.duration), app.settings.max_circle_seconds)
            await state.update_data(
                split_file_id=media.file_id, split_duration=float(media.duration)
            )
            builder = InlineKeyboardBuilder()
            builder.button(
                text=f"✂️ Нарезать на {len(plan)} кружка", callback_data="circle:split"
            )
            builder.button(text="Отмена", callback_data="menu:home")
            builder.adjust(1)
            await message.answer(
                t(
                    _lang(app, message.from_user),
                    "bot.video_s_dlinnee",
                    media=media,
                    parts=len(plan),
                ),
                reply_markup=builder.as_markup(),
            )
            return
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.slishkom_dlinnoe_video",
                media=media,
                limit_seconds=int(app.settings.max_circle_seconds),
            )

        )
        return
    if not await _require_subscription(message, app, bot):
        return
    user_id = message.from_user.id
    wait = app.guard.check_rate(user_id)
    if wait:
        await message.answer(
            t(_lang(app, message.from_user), "bot.slishkom_chasto_podozhdi", wait=wait),
        )
        return
    if app.guard.busy(user_id):
        await message.answer(t(_lang(app, message.from_user), "bot.tvoy_kruzhok_esch"))
        return
    quota = app.quota.peek(user_id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return

    status = await message.answer(t(_lang(app, message.from_user), "bot.skachivayu_video"))
    work = app.work_dir(user_id, "circle")
    source = work / "source.mp4"
    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    await bot.download(media.file_id, destination=source)

    try:
        async with app.guard.heavy(user_id):
            quota = app.quota.consume(quota_key(message))
            app.metrics.bump_day(MATERIAL)
            if not quota.allowed:
                cleanup(work)
                await _refuse_quota(message, quota, app)
                return
            await status.edit_text(t(_lang(app, message.from_user), "bot.raspoznayu_rech"))
            started = time.perf_counter()
            result = await asyncio.to_thread(
                build_circle,
                source,
                out_dir=work,
                transcriber=app.make_transcriber(),
                frame="ring",
                handle=app.handle,
                accent=CIRCLE_ACCENT,
                size=app.settings.circle_size,
                max_seconds=app.settings.max_circle_seconds,
                work_dir=app.settings.work_dir,
                style=SUB_STYLES[
                    Prefs(app.settings.db_path).sub_style(user_id)
                ],
                **_circle_audio_args(app, user_id),
            )
            app.metrics.timing("circle", (time.perf_counter() - started) * 1000)
    except Overloaded as exc:
        cleanup(work)
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.ochered_na_kruzhki", hint=_queue_hint(exc))
        )
        return
    except TimeoutError:
        cleanup(work)
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.ne_uspel_obrabotat")
        )
        return
    except TranscriberUnavailable as exc:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.raspoznavanie_rechi_ne", exc=exc)

        )
        cleanup(work)
        return
    except VideoTooLong as exc:
        await status.edit_text(
            t(_lang(app, message.from_user), "bot.video_s_dolshe", exc=exc)
        )
        cleanup(work)
        return
    except VideoNoteError as exc:
        log.warning("circle failed: %s", exc)
        await status.edit_text(t(_lang(app, message.from_user), "bot.ne_smog_sobrat"))
        cleanup(work)
        return

    words = []
    for cue in result.cues:
        words.append(
            [cue.start, cue.end, [[w.text, w.start, w.end] for w in cue.words]]
        )
    await state.update_data(cues=words)
    await state.set_state(Flow.video)

    await status.edit_text(
        t(
            _lang(app, message.from_user),
            "bot.gotovo_fraz_subtitrov",
            phrases=len(result.cues),
            app=app,
        ),
    )
    await _send_note(message, app, result.path)
    app.metrics.bump(CIRCLE)
    await message.answer(
        t(_lang(app, message.from_user), "bot.ramku_mozhno_pomenyat"),
        reply_markup=frames_keyboard(with_again=True)
    )
