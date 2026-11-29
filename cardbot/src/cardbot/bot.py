"""Telegram-хендлеры: карусель из текста, кружок с субтитрами, инлайн, квоты."""

from __future__ import annotations

import asyncio
import html
import logging
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQuery,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .cards.themes import THEMES
from .circle.render import VideoNoteError, VideoTooLong, build_video_note
from .circle.subs import Cue, Word
from .circle.transcribe import TranscriberUnavailable
from .inline import build_inline_results
from .service import CIRCLE_ACCENT, App, build_carousel, build_circle, cleanup
from .sources import SourceError, fetch_article, find_url, words_to_text
from .textsplit import TextTooShort

router = Router()
log = logging.getLogger(__name__)

MAX_SOURCE_CHARS = 8000


class Flow(StatesGroup):
    text = State()
    theme = State()
    video = State()


def menu_keyboard(app: App) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📸 Карусель из текста", callback_data="menu:carousel")
    builder.button(text="🎬 Кружок с субтитрами", callback_data="menu:circle")
    builder.button(text="💎 PRO", callback_data="menu:pro")
    builder.adjust(1)
    return builder.as_markup()


def themes_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, theme in THEMES.items():
        builder.button(text=theme.label, callback_data=f"theme:{key}")
    builder.button(text="✖️ Отмена", callback_data="menu:cancel")
    builder.adjust(3, 1)
    return builder.as_markup()


def frames_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Кольцо", callback_data="frame:ring")
    builder.button(text="Неон", callback_data="frame:neon")
    builder.button(text="Стикер", callback_data="frame:sticker")
    builder.button(text="Без рамки", callback_data="frame:none")
    builder.button(text="🏠 Меню", callback_data="menu:home")
    builder.adjust(4, 1)
    return builder.as_markup()


def after_carousel_keyboard(app: App) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔁 Другая тема", callback_data="menu:carousel")
    builder.button(text="🎬 Сделать кружок", callback_data="menu:circle")
    builder.row(
        InlineKeyboardButton(
            text="📤 В инлайн-режиме",
            url=f"https://t.me/{app.settings.bot_username}?start=inline",
        )
    )
    builder.adjust(2, 1)
    return builder.as_markup()


def _quota_line(quota) -> str:
    if quota.plan == "pro":
        return f"PRO: {quota.used} из {quota.limit} сегодня."
    return f"Бесплатно: осталось {quota.remaining} из {quota.limit} на сегодня (UTC)."


async def _refuse_quota(message: Message, quota, app: App) -> None:
    await message.answer(
        "Лимит на сегодня закончился: "
        f"{quota.limit} генераций в сутки. Счётчик обнулится в 00:00 UTC.\n\n"
        "PRO снимает лимит: пришли /pro, если у тебя есть код.",
        reply_markup=menu_keyboard(app),
    )


@router.message(CommandStart())
async def on_start(message: Message, app: App, state: FSMContext) -> None:
    await state.clear()
    payload = (message.text or "").split(maxsplit=1)
    if len(payload) == 2 and payload[1].strip() == "inline":
        await message.answer(
            "Инлайн: в любом чате набери "
            f"<code>@{html.escape(app.settings.bot_username)}</code> — "
            "и выбери свою карусель из последних. Ничего искать не нужно.",
            parse_mode="HTML",
            reply_markup=menu_keyboard(app),
        )
        return
    quota = app.quota.peek(message.from_user.id)
    await message.answer(
        "Привет. Я делаю две вещи за 10 секунд:\n\n"
        "📸 Карусель — пришли заметку, получишь 5–7 карточек 1080×1350 "
        "в одном из трёх шаблонов.\n"
        "🎬 Кружок — пришли видео, получишь кружок с крупными субтитрами и рамкой.\n\n"
        f"{_quota_line(quota)}\n"
        "Подписки на каналы не прошу — просто пользуйся.",
        reply_markup=menu_keyboard(app),
    )


@router.message(Command("help"))
async def on_help(message: Message, app: App) -> None:
    await message.answer(
        "Как пользоваться:\n"
        "1. «Карусель из текста» → пришли заметку, голосовое или ссылку на статью "
        "(от 180 символов) → выбери шаблон.\n"
        "2. «Кружок с субтитрами» → пришли видео до 60 секунд → выбери рамку.\n"
        "3. В любом чате: @"
        f"{app.settings.bot_username} → свои карусели.\n\n"
        "Команды: /limit — остаток на сегодня, /pro — активировать PRO, /cancel — отмена.",
        reply_markup=menu_keyboard(app),
    )


@router.message(Command("cancel"))
async def on_cancel(message: Message, app: App, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменил.", reply_markup=menu_keyboard(app))


@router.message(Command("limit"))
async def on_limit(message: Message, app: App) -> None:
    quota = app.quota.peek(message.from_user.id)
    await message.answer(
        f"Тариф: {quota.plan}\n{_quota_line(quota)}", reply_markup=menu_keyboard(app)
    )


@router.message(Command("pro"))
async def on_pro(message: Message, app: App) -> None:
    parts = (message.text or "").split(maxsplit=1)
    code = parts[1].strip() if len(parts) > 1 else ""
    if not code:
        quota = app.quota.peek(message.from_user.id)
        await message.answer(
            "PRO: без лимита на генерации и без подписи на карточках.\n"
            f"{_quota_line(quota)}\n\n"
            "Если у тебя есть код — пришли /pro КОД.",
            reply_markup=menu_keyboard(app),
        )
        return
    expected = app.settings.pro_code
    if not expected or code != expected:
        await message.answer("Код не подошёл. Пришли /pro и попробуй ещё раз.")
        return
    app.quota.set_plan(message.from_user.id, "pro")
    await message.answer(
        "PRO включён: лимит на генерации снят, подпись на карточках больше не ставится.",
        reply_markup=menu_keyboard(app),
    )


@router.callback_query(F.data == "menu:home")
async def on_home(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(
        "Что делаем?", reply_markup=menu_keyboard(app)
    )
    await callback.answer()


@router.callback_query(F.data == "menu:cancel")
async def on_cancel_cb(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Отменил.", reply_markup=menu_keyboard(app))
    await callback.answer()


@router.callback_query(F.data == "menu:carousel")
async def on_carousel_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Flow.text)
    await callback.message.edit_text(
        "Пришли текст: заметку, пост, расшифровку голосового — или ссылку на статью.\n\n"
        "От 180 символов. Я достану заголовок и разложу суть на 5–7 карточек."
    )
    await callback.answer()


@router.callback_query(F.data == "menu:circle")
async def on_circle_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Flow.video)
    await callback.message.edit_text(
        "Пришли видео или кружок до 60 секунд.\n\n"
        "Распознаю речь, наложу крупные субтитры (караоке-подсветка) и рамку."
    )
    await callback.answer()


@router.callback_query(F.data == "menu:pro")
async def on_pro_menu(callback: CallbackQuery, app: App) -> None:
    quota = app.quota.peek(callback.from_user.id)
    await callback.message.edit_text(
        "PRO: снятый лимит на генерации.\n"
        f"{_quota_line(quota)}\n\n"
        "Код выдаётся за подписку на канал или покупку — пришли /pro КОД.\n"
        "Без кода бесплатные "
        f"{app.settings.free_daily_limit} действий в день остаются доступны.",
        reply_markup=menu_keyboard(app),
    )
    await callback.answer()


@router.message(Flow.text, F.text | F.caption)
async def on_source_text(message: Message, app: App, state: FSMContext) -> None:
    raw = (message.text or message.caption or "").strip()
    url = find_url(raw)
    text = raw
    status: Message | None = None
    if url and len(raw) < app.settings.min_source_chars * 2:
        status = await message.answer("⏳ Читаю статью по ссылке…")
        try:
            text = await fetch_article(url)
        except SourceError as exc:
            await status.edit_text(
                f"Ссылку не получилось прочитать: {exc}\n\n"
                "Пришли текст заметки сообщением — соберу карусель из него."
            )
            return
        await status.edit_text(
            f"Статья прочитана: {len(text)} символов. Дальше — как с обычным текстом."
        )
    await _accept_source_text(message, app, state, text)


async def _accept_source_text(
    message: Message, app: App, state: FSMContext, text: str
) -> None:
    if len(text) < app.settings.min_source_chars:
        await message.answer(
            f"Мало текста: {len(text)} из {app.settings.min_source_chars} символов. "
            "Добавь пару предложений или пришли более длинную заметку."
        )
        return
    if len(text) > MAX_SOURCE_CHARS:
        await message.answer(
            f"Слишком много: {len(text)} символов. Пришли до {MAX_SOURCE_CHARS} — "
            "остальное уйдёт в следующую карусель."
        )
        return
    quota = app.quota.peek(message.from_user.id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return
    quota = app.quota.consume(message.from_user.id)
    await state.update_data(text=text)
    await state.set_state(Flow.theme)
    await message.answer(
        f"Текст принят: {len(text)} символов. Выбери шаблон:\n"
        f"{_quota_line(quota)}",
        reply_markup=themes_keyboard(),
    )


@router.message(Flow.text, F.voice | F.audio)
async def on_source_voice(
    message: Message, app: App, state: FSMContext, bot: Bot
) -> None:
    media = message.voice or message.audio
    duration = getattr(media, "duration", 0) or 0
    if duration > app.settings.max_voice_seconds:
        await message.answer(
            f"Голосовое длинное: {duration} с. Нужно до "
            f"{int(app.settings.max_voice_seconds)} секунд — иначе заметка не влезет "
            "в одну карусель."
        )
        return
    quota = app.quota.peek(message.from_user.id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return

    work = app.work_dir(message.from_user.id, "voice")
    source = work / "source.oga"
    status = await message.answer("⏳ Скачиваю и слушаю голосовое…")
    await bot.download(media.file_id, destination=source)
    try:
        words = await asyncio.to_thread(app.make_transcriber().words, source)
    except TranscriberUnavailable as exc:
        await status.edit_text(
            "Распознавание речи не подключено на сервере: "
            f"{exc}\nПришли заметку текстом — карусель соберу из него."
        )
        cleanup(work)
        return
    finally:
        cleanup(work)

    words = words if isinstance(words, tuple) else tuple(words)
    text = words_to_text(words)
    if text:
        await status.edit_text(f"Расслышал: {len(text)} символов.")
        await _accept_source_text(message, app, state, text)
    else:
        await status.edit_text(
            "Речь не расслышал. Пришли голосовое ближе к микрофону "
            "или просто текстом."
        )


@router.callback_query(F.data.startswith("theme:"))
async def on_theme(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    theme = callback.data.split(":", 1)[1]
    data = await state.get_data()
    text = data.get("text")
    if not text:
        await callback.message.edit_text(
            "Текст потерялся. Пришли его ещё раз.", reply_markup=menu_keyboard(app)
        )
        await callback.answer()
        return

    quota = app.quota.peek(callback.from_user.id)
    await callback.answer("Делаю карточки…")
    out_dir = app.work_dir(callback.from_user.id, "cards")
    try:
        result = await asyncio.to_thread(
            build_carousel,
            text,
            out_dir=out_dir,
            theme=theme,
            handle=app.handle,
            with_watermark=app.quota.plan(callback.from_user.id) != "pro",
            min_chars=app.settings.min_source_chars,
            max_cards=app.settings.max_cards,
            size=(app.settings.card_width, app.settings.card_height),
        )
    except TextTooShort as exc:
        await callback.message.answer(
            f"Не хватило материала: {exc.reason}. Пришли заметку подробнее."
        )
        cleanup(out_dir)
        return

    try:
        sent = await callback.message.answer_media_group(
            [InputMediaPhoto(media=FSInputFile(path)) for path in result.paths]
        )
        file_ids = tuple(
            item.photo[-1].file_id for item in sent if item.photo
        )
        if file_ids:
            app.library.add(
                callback.from_user.id, result.deck.title, theme, file_ids
            )
        await callback.message.answer(
            f"Готово: {len(result.paths)} карточек 1080×1350, шаблон «{THEMES[theme].name}».\n"
            f"{_quota_line(quota)}\n\n"
            f"В инлайне: @{app.settings.bot_username} в любом чате отдаст эту карусель.",
            reply_markup=after_carousel_keyboard(app),
        )
    finally:
        cleanup(out_dir)
    await state.clear()


@router.message(Flow.video, F.video | F.video_note)
async def on_video(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    media = message.video_note or message.video
    if media.duration and media.duration > app.settings.max_circle_seconds:
        await message.answer(
            f"Слишком длинное видео: {media.duration} с. Нужно до "
            f"{int(app.settings.max_circle_seconds)} секунд."
        )
        return
    quota = app.quota.peek(message.from_user.id)
    if not quota.allowed:
        await _refuse_quota(message, quota, app)
        return

    status = await message.answer("⏳ Скачиваю и слушаю речь…")
    work = app.work_dir(message.from_user.id, "circle")
    source = work / "source.mp4"
    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    await bot.download(media.file_id, destination=source)

    quota = app.quota.consume(message.from_user.id)
    if not quota.allowed:
        cleanup(work)
        await _refuse_quota(message, quota, app)
        return

    try:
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
        )
    except TranscriberUnavailable as exc:
        await status.edit_text(
            "Распознавание речи не подключено на сервере: "
            f"{exc}\nКружок без субтитров не делаю — в этом весь смысл."
        )
        cleanup(work)
        return
    except VideoTooLong as exc:
        await status.edit_text(
            f"Видео {exc.duration:.0f} с — дольше лимита {exc.limit:.0f} с."
        )
        cleanup(work)
        return
    except VideoNoteError as exc:
        log.warning("circle failed: %s", exc)
        await status.edit_text("Не смог собрать кружок: файл не читается. Пришли другой.")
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
        f"Готово: {len(result.cues)} фраз субтитров. Подпись {app.handle} — в кадре."
    )
    await _send_note(message, app, result.path)
    await message.answer(
        "Рамку можно поменять:", reply_markup=frames_keyboard()
    )


@router.callback_query(F.data.startswith("frame:"))
async def on_frame(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    frame = callback.data.split(":", 1)[1]
    data = await state.get_data()
    raw = data.get("cues") or []
    if not raw:
        await callback.message.answer("Видео уже не в памяти — пришли его заново.")
        await callback.answer()
        return
    cues = tuple(
        Cue(start, end, tuple(Word(text, ws, we) for text, ws, we in words))
        for start, end, words in raw
    )
    work = app.work_dir(callback.from_user.id, "circle")
    source = work / "source.mp4"
    if not source.exists():
        await callback.message.answer("Исходник удалён — пришли видео заново.")
        await callback.answer()
        return
    await callback.answer("Пересобираю…")

    out = work / f"circle-{frame}.mp4"
    try:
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
    except VideoNoteError as exc:
        log.warning("frame rerender failed: %s", exc)
        await callback.message.answer("Не получилось пересобрать, пришли видео заново.")
        return
    await _send_note(callback.message, app, out)


async def _send_note(message: Message, app: App, path: Path) -> None:
    info = app.media_info(path)
    await message.answer_video_note(
        FSInputFile(path),
        duration=int(round(info["duration"])),
        length=app.settings.circle_size,
    )


@router.inline_query()
async def on_inline(query: InlineQuery, app: App) -> None:
    items = app.library.recent(query.from_user.id, limit=25)
    results = build_inline_results(
        items, bot_username=app.settings.bot_username, query=query.query
    )
    await query.answer(results, cache_time=5, is_personal=True)


@router.message()
async def fallback(message: Message, app: App) -> None:
    await message.answer(
        "Пришли текст (карусель) или видео (кружок) — или выбери в меню.",
        reply_markup=menu_keyboard(app),
    )
