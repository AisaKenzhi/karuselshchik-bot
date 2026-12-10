"""Telegram-хендлеры: карусель из текста, кружок с субтитрами, инлайн, квоты."""

from __future__ import annotations

import asyncio
import html
import io
import json
import logging
import secrets
import shutil
import sqlite3
import time
import zipfile
from collections.abc import Awaitable
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from aiogram import BaseMiddleware, Bot, F, Router
from aiogram.enums import ChatAction
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    ErrorEvent,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQuery,
    InputMediaDocument,
    InputMediaPhoto,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from . import admin, broadcast, ocr
from .ab import cta_text, cta_variant, metric_rendered, metric_taken
from .brand import parse_color, usable_themes
from .cards.formats import CARD_FORMATS, DEFAULT_FORMAT, get_format, size_label
from .cards.previews import preview_paths
from .cards.render import CardRenderer, render_slide
from .cards.themes import DEFAULT_THEME, THEMES
from .circle.render import VideoNoteError, VideoTooLong, build_video_note
from .circle.subs import SUB_STYLES, Cue, Word
from .circle.transcribe import TranscriberUnavailable
from .export import users_csv
from .factcheck import numbers_warning
from .flags import KNOWN
from .gdpr import export_json, export_name
from .i18n import LANGUAGES, detect, normalize, t
from .inline import build_inline_results, build_text_results
from .limits import Overloaded
from .metrics import (
    CAROUSEL,
    CIRCLE,
    DEMO,
    ERROR,
    MATERIAL,
    QUOTA_REFUSED,
    RENDERED,
    START,
    THEME,
    format_stats,
)
from .ocr import OcrError
from .payments import STARS, pack_payload, parse_any_payload, price_for, pro_payload
from .plans import PRO_COMMAND, PaymentKind, Plan
from .prefs import Prefs
from .quota import _parse_day
from .service import (
    CIRCLE_ACCENT,
    App,
    BlockedTheme,
    build_carousel,
    build_circle,
    carousel_pdf,
    cleanup,
)
from .share import decode_share_text, encode_share_text
from .sources import (
    SourceError,
    fetch_article,
    fetch_cover,
    fetch_post,
    find_url,
    is_subtitle_file,
    is_telegram_post,
    parse_subtitles,
    save_cover,
    words_to_text,
)
from .subscription import is_subscribed
from .textsplit import (
    MIN_SHORT_CHARS,
    Deck,
    TextTooShort,
    custom_title,
    deck_from_dict,
    deck_to_dict,
    title_variants,
)
from .whatsnew import VERSION as NEWS_VERSION
from .whatsnew import SeenNews, news_line

router = Router()
log = logging.getLogger(__name__)

MAX_SOURCE_CHARS = 8000


class TouchUsers(BaseMiddleware):
    """Запоминает id, ник и первый день и не пускает забаненных."""

    async def __call__(self, handler, event, data):
        app = data.get("app")
        user = getattr(event, "from_user", None)
        if app is not None and user is not None and not user.is_bot:
            if app.quota.is_banned(user.id) and user.id not in app.settings.admins:
                if isinstance(event, Message):
                    await event.answer(t(_lang(app, event.from_user), "bot.dostup_k_botu"))
                else:
                    await event.answer(
                        t(_lang(app, event.from_user), "bot.dostup_k_botu"),
                        show_alert=True,
                    )
                return None
            try:
                app.quota.touch(user.id, user.username)
            except sqlite3.Error:
                log.debug("не удалось записать пользователя %s", user.id, exc_info=True)
        return await handler(event, data)


router.message.outer_middleware(TouchUsers())
router.callback_query.outer_middleware(TouchUsers())


class Flow(StatesGroup):
    text = State()
    theme = State()
    title = State()
    video = State()
    admin_input = State()
    broadcast_add = State()
    redo = State()
    brand_accent = State()
    brand_logo = State()


GROUP_TYPES = frozenset({"group", "supergroup"})


def _chat_type(message) -> str:
    chat = getattr(message, "chat", None)
    return (getattr(chat, "type", None) or "private")


def in_group(message) -> bool:
    return _chat_type(message) in GROUP_TYPES


def quota_key(message) -> int:
    """В группе лимит общий на чат, в личке — на человека."""
    if in_group(message):
        return message.chat.id
    return message.from_user.id


def addressed_to_bot(message, bot_username: str) -> bool:
    """В группе бот отзывается только на @упоминание или ответ на своё сообщение."""
    if not in_group(message):
        return True
    handle = bot_username.lstrip("@").lower()
    if "@" + handle in (message.text or message.caption or "").lower():
        return True
    reply = getattr(message, "reply_to_message", None)
    author = getattr(reply, "from_user", None) if reply is not None else None
    username = (getattr(author, "username", "") or "").lower()
    return bool(username) and username == handle


def _lang(app: App, user) -> str:
    """Язык пользователя: сохранённый выбор, иначе язык профиля Telegram."""
    languages = getattr(app, "languages", None)
    if languages is not None:
        saved = languages.get(user.id)
        if saved:
            return saved
    return detect(getattr(user, "language_code", None))


def _circle_audio_args(app: App, user_id: int) -> dict:
    """Музыка/тишина для кружка по настройке пользователя (R5.3)."""
    from .circle.music import ensure_music_loop

    mode = Prefs(app.settings.db_path).music(user_id)
    if mode == "mute":
        return {"mute": True}
    if mode == "on":
        return {"music": ensure_music_loop(app.settings.data_dir / "cache")}
    return {}


def _blocked_check(app: App):
    from .moderation import Moderation

    mod = Moderation(app.settings.db_path)
    return mod.is_blocked


def menu_keyboard(
    app: App, user_id: int | None = None, lang: str | None = None
) -> InlineKeyboardMarkup:
    selected = lang or "ru"
    builder = InlineKeyboardBuilder()
    builder.button(text=t(selected, "menu.carousel"), callback_data="menu:carousel")
    builder.button(text=t(selected, "menu.circle"), callback_data="menu:circle")
    builder.button(text=t(selected, "menu.styles"), callback_data="menu:styles")
    builder.button(text=t(selected, "menu.pro"), callback_data="menu:pro")
    builder.button(text=t(selected, "menu.ref"), callback_data="menu:ref")
    builder.button(text=t(selected, "menu.lang"), callback_data="menu:lang")
    builder.button(text=t(selected, "menu.brand"), callback_data="menu:brand")
    if user_id is not None and admin.is_admin(app, user_id):
        builder.button(
            text=t(selected, "menu.admin"), callback_data="adm:overview"
        )
    builder.adjust(1)
    return builder.as_markup()


def lang_keyboard(current: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code, name in LANGUAGES.items():
        mark = "✅ " if code == current else ""
        builder.button(text=f"{mark}{name}", callback_data=f"lang:{code}")
    builder.adjust(1)
    return builder.as_markup()


def themes_keyboard(fmt: str = DEFAULT_FORMAT) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, theme in THEMES.items():
        builder.button(text=theme.label, callback_data=f"theme:{key}")
    rows = [3] * (len(THEMES) // 3)
    if len(THEMES) % 3:
        rows.append(len(THEMES) % 3)
    for key, (label, _size) in CARD_FORMATS.items():
        mark = "✅ " if key == fmt else ""
        builder.button(text=f"{mark}{label}", callback_data=f"fmt:{key}")
    builder.button(text="✖️ Отмена", callback_data="menu:cancel")
    builder.adjust(*rows, len(CARD_FORMATS), 1)
    return builder.as_markup()


def title_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Этот", callback_data="title:take")
    builder.button(text="🔁 Другой", callback_data="title:next")
    builder.button(text="✏️ Свой", callback_data="title:own")
    builder.adjust(2, 1)
    return builder.as_markup()


def title_prompt(variants: list[str], index: int) -> str:
    """Текст экрана выбора заголовка: варианты пронумерованы, текущий помечен."""
    lines = ["Заголовок первой карточки:"]
    for number, variant in enumerate(variants, start=1):
        mark = "▶ " if number - 1 == index else "   "
        lines.append(f"{mark}{number}. {variant}")
    lines.append("")
    lines.append("«Этот» — взять его, «Другой» — следующий вариант, «Свой» — прислать свой.")
    return "\n".join(lines)


def frames_keyboard(*, with_again: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Кольцо", callback_data="frame:ring")
    builder.button(text="Неон", callback_data="frame:neon")
    builder.button(text="Стикер", callback_data="frame:sticker")
    builder.button(text="Без рамки", callback_data="frame:none")
    builder.button(text="🏠 Меню", callback_data="menu:home")
    if with_again:
        builder.button(text="🆕 Ещё одну", callback_data="again")
        builder.adjust(4, 1, 1)
    else:
        builder.adjust(4, 1)
    return builder.as_markup()


DOC_PREFIX = "doc:"


def _media_for(paths: tuple[Path, ...], *, as_documents: bool) -> list:
    """Без флага — фото (Telegram пережимает), с флагом — документы без пережима."""
    if as_documents:
        return [InputMediaDocument(media=FSInputFile(path)) for path in paths]
    return [InputMediaPhoto(media=FSInputFile(path)) for path in paths]


def _remembered_id(message) -> str:
    document = getattr(message, "document", None)
    if document is not None:
        return f"{DOC_PREFIX}{document.file_id}"
    return message.photo[-1].file_id


def after_carousel_keyboard(app: App, item_id: int | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🆕 Ещё одну", callback_data="again")
    builder.button(text="🔁 Другая тема", callback_data="menu:carousel")
    builder.button(text="✏️ Переделать карточку", callback_data="redo")
    builder.button(text="🎬 Сделать кружок", callback_data="menu:circle")
    if item_id is not None:
        builder.button(text="📢 В витрину", callback_data=f"showcase:offer:{item_id}")
    builder.row(
        InlineKeyboardButton(
            text="📤 В инлайн-режиме",
            url=f"https://t.me/{app.settings.bot_username}?start=inline",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🤝 Сделать так же",
            url=f"https://t.me/{app.settings.bot_username}?start=make",
        )
    )
    builder.adjust(2, 1, 1)
    return builder.as_markup()


def pro_keyboard(app: App, user_id: int | None = None) -> InlineKeyboardMarkup:
    settings = app.settings
    builder = InlineKeyboardBuilder()
    if user_id is None or app.flags.enabled("stars", user_id):
        price = price_for(settings, app.quota, user_id) if user_id else settings.pro_stars
        builder.button(
            text=f"⭐ PRO на {settings.pro_days} дней — {price} звёзд",
            callback_data="pro:buy",
        )
        builder.button(
            text=f"🎟 Пакет {settings.pack_size} генераций — {settings.pack_stars} звёзд",
            callback_data="pro:pack",
        )
    if user_id is not None and app.quota.trial_available(user_id):
        builder.button(
            text=f"🎁 {settings.trial_days} дня PRO бесплатно",
            callback_data="pro:trial",
        )
    builder.button(text="🏠 Меню", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def history_keyboard(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for number, item in enumerate(items, 1):
        title = item.title[:24] + ("…" if len(item.title) > 24 else "")
        builder.button(
            text=f"📤 {number}. {title}", callback_data=f"hist:s:{item.id}"
        )
        builder.button(text="🗜 ZIP", callback_data=f"hist:z:{item.id}")
    builder.adjust(2)
    return builder.as_markup()


def search_keyboard(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for number, item in enumerate(items, 1):
        title = item.title[:24] + ("…" if len(item.title) > 24 else "")
        builder.button(
            text=f"📤 {number}. {title}", callback_data=f"hist:s:{item.id}"
        )
        builder.button(text="🗑", callback_data=f"deli:{item.id}")
    builder.adjust(2)
    return builder.as_markup()


def _zip_item(item) -> Path | None:
    """Собирает ZIP из сохранённых png карусели; None — файлов уже нет."""
    if not item.dir:
        return None
    folder = Path(item.dir)
    pngs = sorted(folder.glob("*.png"))
    if not pngs:
        return None
    archive = folder.parent / f"{folder.name}.zip"
    pdf = folder.parent / f"{folder.name}.pdf"
    try:
        carousel_pdf(tuple(pngs), pdf)
    except (OSError, ValueError):
        pdf = None
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        for png in pngs:
            bundle.write(png, arcname=png.name)
        if pdf is not None and pdf.exists():
            bundle.write(pdf, arcname=f"{folder.name}.pdf")
    return archive


def _purge_history(app: App, user_id: int, keep: int = 20) -> None:
    """Оставляет последние keep каруселей, остальные убирает с диска."""
    for item in app.library.older_than(user_id, keep):
        if item.dir:
            folder = Path(item.dir)
            shutil.rmtree(folder, ignore_errors=True)
            archive = folder.parent / f"{folder.name}.zip"
            archive.unlink(missing_ok=True)
        app.library.remove(item.id)


def _quota_line(quota, until=None, lang: str = "ru") -> str:
    if quota.plan == Plan.PRO:
        tail = f" до {until:%d.%m.%Y}" if until else ""
        return t(lang, "quota.pro", until=tail, used=quota.used, limit=quota.limit)
    return t(lang, "quota.free", remaining=quota.remaining, limit=quota.limit)


async def _refuse_quota(message: Message, quota, app: App) -> None:
    lang = _lang(app, message.from_user)
    app.metrics.bump(QUOTA_REFUSED)
    await message.answer(
        t(lang, "refusal", limit=quota.limit),
        reply_markup=menu_keyboard(app, message.from_user.id, lang),
    )


def _subscription_line(app: App, lang: str = "ru") -> str:
    channel = app.settings.required_channel
    if not channel:
        return t(lang, "sub.none")
    return t(lang, "sub.line", url=f"https://t.me/{channel}")


def _oversized(media, settings) -> bool:
    """Больше ли файл лимита MAX_UPLOAD_MB — решаем до скачивания."""
    size = getattr(media, "file_size", 0) or 0
    return size > settings.max_upload_mb * 1024 * 1024


def _queue_hint(exc: Overloaded) -> str:
    return f" Сейчас ждут: {exc.waiting}." if exc.waiting else ""


async def _require_subscription(
    message: Message, app: App, bot: Bot, user=None
) -> bool:
    """True — можно генерировать; False — уже объяснил, куда подписаться."""
    channel = app.settings.required_channel
    user = user or message.from_user
    user_id = user.id
    if not channel or app.quota.plan(user_id) == Plan.PRO:
        return True
    if await is_subscribed(bot, channel, user_id) is not False:
        return True
    lang = _lang(app, user)
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "sub.button"), url=f"https://t.me/{channel}")
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "sub.check_button"), callback_data="sub:check")
    )
    await message.answer(
        t(lang, "sub.need", url=f"https://t.me/{channel}"),
        reply_markup=builder.as_markup(),
    )
    return False


@router.callback_query(F.data == "sub:check")
async def on_sub_check(callback: CallbackQuery, app: App, bot: Bot) -> None:
    lang = _lang(app, callback.from_user)
    channel = app.settings.required_channel
    if channel and await is_subscribed(bot, channel, callback.from_user.id) is False:
        await callback.answer(t(lang, "sub.missing"), show_alert=True)
        return
    await callback.answer(t(lang, "sub.seen"))
    await callback.message.answer(
        t(lang, "sub.ok"),
        reply_markup=menu_keyboard(app, callback.from_user.id, lang),
    )


DEMO_TEXT = (
    "Пять правил карусели, которую дочитывают до конца\n\n"
    "Первое правило — первый слайд обещает конкретную пользу, а не знакомит с автором. "
    "Второе — одна мысль на карточку, иначе читатель теряет нить. "
    "Третье — текст на карточке читается за три секунды, остальное уходит в подпись. "
    "Четвёртое — последняя карточка зовёт сделать одно простое действие. "
    "Пятое — вся карусель умещается в десять слайдов: длиннее дочитывают единицы."
)

DEMO_BUTTON = "👀 Сделать пример"


def onboarding_keyboard(
    app: App, user_id: int | None = None, lang: str | None = None
) -> InlineKeyboardMarkup:
    """Меню первого запуска с демо сверху: один тап — готовая карусель."""
    builder = InlineKeyboardBuilder.from_markup(menu_keyboard(app, user_id, lang))
    builder.row(InlineKeyboardButton(text=DEMO_BUTTON, callback_data="demo:run"))
    return builder.as_markup()


@router.callback_query(F.data == "demo:run")
async def on_demo(callback: CallbackQuery, app: App, state: FSMContext, bot: Bot) -> None:
    await callback.answer()
    await state.clear()
    await _accept_source_text(
        callback.message, app, state, DEMO_TEXT, bot, demo=True, user=callback.from_user
    )


async def _send_news_once(message: Message, app: App) -> None:
    seen = SeenNews(app.settings.db_path)
    if seen.fresh(message.from_user.id, NEWS_VERSION):
        seen.mark(message.from_user.id, NEWS_VERSION)
        await message.answer("🆕 " + news_line())


async def on_start(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    await state.clear()
    payload = (message.text or "").split(maxsplit=1)
    app.metrics.bump_day(START)
    arg = payload[1].strip() if len(payload) == 2 else ""
    if arg.startswith("sc_"):
        from .showcase import Showcase
        from .signing import derive_key, verify

        payload = verify(arg[3:], derive_key(app.settings.bot_token))
        if payload is None or not payload.startswith("showcase:"):
            await message.answer(
                t(_lang(app, message.from_user), "bot.ssylka_na_vitrinu"),
                reply_markup=menu_keyboard(app),
            )
            return
        item_id = int(payload.removeprefix("showcase:"))
        item = next(
            (it for it in Showcase(app.settings.db_path).latest(100) if it.item_id == item_id),
            None,
        )
        if item is None:
            await message.answer(
                t(
                    _lang(app, message.from_user),
                    "bot.etu_karusel_uzhe"), reply_markup=menu_keyboard(app,
                )
            )
            return
        await bot.send_media_group(
            message.chat.id,
            media=[InputMediaPhoto(media=fid) for fid in item.file_ids[:10]],
        )
        await message.answer(
            t(_lang(app, message.from_user), "bot.iz_vitriny_soberu", item=item),
            reply_markup=menu_keyboard(app),
        )
        return
    if arg.startswith("text_"):
        text = decode_share_text(arg)
        if text is None:
            await message.answer(
                t(_lang(app, message.from_user), "bot.v_ssylke_net"),
                reply_markup=menu_keyboard(app),
            )
            return
        await _accept_source_text(message, app, state, text, bot)
        return
    if len(payload) == 2 and payload[1].strip() == "inline":
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.inlayn_v_lyubom",
                bot_username=html.escape(app.settings.bot_username),
            ),
            parse_mode="HTML",
            reply_markup=menu_keyboard(app),
        )
        return
    if len(payload) == 2 and payload[1].strip().startswith("ref_"):
        activated = _activate_code(app, payload[1].strip()[4:], message.from_user.id)
        if activated is None:
            await message.answer(
                t(_lang(app, message.from_user), "bot.kod_uzhe_aktivirovan"),
                reply_markup=menu_keyboard(app),
            )
            return
        days, until = activated
        await message.answer(
            t(_lang(app, message.from_user), "bot.spasibo_chto_prishl", days=days, until=until),
            reply_markup=menu_keyboard(app),
        )
        return
    lang = _lang(app, message.from_user)
    first_time = (
        app.languages is not None
        and app.languages.get(message.from_user.id) is None
    )
    if first_time:
        app.languages.set(message.from_user.id, lang)
    quota = app.quota.peek(message.from_user.id)
    admin_line = (
        t(lang, "start.admin") if admin.is_admin(app, message.from_user.id) else ""
    )
    demo_line = (
        "\n\nПервым делом можно посмотреть, как это выглядит: один тап — "
        "готовая карусель на примере, лимит не тратится."
        if first_time
        else ""
    )
    markup = (
        onboarding_keyboard(app, message.from_user.id, lang)
        if first_time
        else menu_keyboard(app, message.from_user.id, lang)
    )
    await message.answer(
        f"{t(lang, 'start.body', themes=len(THEMES))}\n\n"
        f"{_quota_line(quota, lang=lang)}\n"
        f"{_subscription_line(app, lang)}"
        f"{admin_line}"
        f"{demo_line}",
        reply_markup=markup,
    )
    await _send_news_once(message, app)


@router.message(Command("stats"))
async def on_stats(message: Message, app: App) -> None:
    if message.from_user.id not in app.settings.admins:
        await message.answer(t(_lang(app, message.from_user), "bot.eto_komanda_admina"))
        return
    stats = app.metrics.snapshot()
    plans = app.quota.plan_counts()
    await message.answer(
        format_stats(
            stats,
            payments=app.payments.count(),
            pro=plans.get(Plan.PRO, 0),
            free=plans.get(Plan.FREE, 0),
        )
    )


def admin_keyboard(screen: admin.Screen) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=button.text, callback_data=button.data) for button in row]
            for row in screen.rows
        ]
    )


def admin_screen(
    app: App, parts: list[str], actor: int | None = None
) -> tuple[admin.Screen, str | None]:
    """Собирает экран панели по callback-данным вида adm:<раздел>[:...]."""
    section = parts[1] if len(parts) > 1 else "overview"
    if section == "overview":
        return admin.overview(app), None
    if section == "money":
        return admin.money(app), None
    if section == "system":
        return admin.system(app), None
    if section == "funnel":
        return admin.funnel(app), None
    if section == "retention":
        return admin.retention(app), None
    if section == "speed":
        return admin.speed(app), None
    if section == "invites":
        return admin.invites(app), None
    if section == "moderation":
        return admin.moderation(app), None
    if section == "audit":
        return admin.audit(app), None
    if section == "flag":
        if len(parts) > 3 and parts[2] in KNOWN and parts[3].isdigit():
            app.flags.set(parts[2], percent=int(parts[3]))
            _audit(app, actor, "flag", 0, f"{parts[2]}={parts[3]}%")
            return admin.flags(app), f"Флаг {parts[2]} → {parts[3]} %"
        return admin.flags(app), None
    if section == "errors":
        if len(parts) > 2 and parts[2] == "clear":
            app.errors.clear()
            return admin.errors(app), "Лента ошибок очищена"
        return admin.errors(app), None
    if section == "users":
        return admin.users(app, int(parts[2]) if len(parts) > 2 else 0), None
    if section == "user":
        return admin.user_card(app, int(parts[2])), None
    if section == "do" and len(parts) > 3:
        action, user_id = parts[2], int(parts[3])
        if action == Plan.PRO:
            until = admin.grant_pro(app, user_id)
            _audit(app, actor, Plan.PRO, user_id, f"до {until:%d.%m.%Y}")
            return admin.user_card(app, user_id), f"PRO до {until:%d.%m.%Y}"
        if action == "reset":
            admin.clear_day(app, user_id)
            _audit(app, actor, "reset", user_id)
            return admin.user_card(app, user_id), "Счётчик дня сброшен"
        if action == "forget" and not (len(parts) > 4 and parts[4] == "yes"):
            return admin.confirm_forget(app, user_id), None
        if action == "forget":
            app.forget_user(user_id)
            _audit(app, actor, "forget", user_id)
            return admin.users(app, 0), f"Данные {user_id} стёрты"
        if action == "ban":
            app.quota.ban(user_id)
            _audit(app, actor, "ban", user_id)
            return admin.user_card(app, user_id), f"{user_id} забанен"
        if action == "unban":
            app.quota.unban(user_id)
            _audit(app, actor, "unban", user_id)
            return admin.user_card(app, user_id), f"{user_id} разбанен"
        if action == "comp":
            until = admin.grant_pro(app, user_id, days=3)
            admin.clear_day(app, user_id)
            _audit(app, actor, "comp", user_id, f"до {until:%d.%m.%Y}")
            return admin.user_card(app, user_id), "Компенсация: +3 дня PRO и сброс дня"
    raise ValueError(f"неизвестный экран панели: {':'.join(parts)}")


def _audit(app: App, actor: int | None, action: str, target: int, detail: str = "") -> None:
    log = getattr(app, "audit", None)
    if actor is not None and log is not None:
        log.record(actor, action, target, detail)


@router.message(Command("admin"))
async def on_admin(message: Message, app: App) -> None:
    if not admin.is_admin(app, message.from_user.id):
        await message.answer(t(_lang(app, message.from_user), "bot.eto_komanda_admina"))
        return
    screen = admin.overview(app)
    await message.answer(screen.text, reply_markup=admin_keyboard(screen))


@router.message(Command("users"))
async def on_users(message: Message, app: App) -> None:
    """Админский поиск: /users ivan, /users 123456789, /users 30.11.2026."""
    if not admin.is_admin(app, message.from_user.id):
        await message.answer(t(_lang(app, message.from_user), "bot.eto_komanda_admina"))
        return
    args = (message.text or "").split(maxsplit=1)
    if len(args) == 1:
        screen = admin.users(app, 0)
    else:
        screen = admin.search(app, args[1])
        _audit(app, message.from_user.id, "find", 0, args[1][:80])
    await message.answer(screen.text, reply_markup=admin_keyboard(screen))


@router.callback_query(F.data.startswith("adm:"))
async def on_admin_callback(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    if not admin.is_admin(app, callback.from_user.id):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eto_komanda_admina"),
            show_alert=True,
        )
        return
    parts = (callback.data or "").split(":")
    if callback.data == "adm:bc":
        await state.set_state(Flow.broadcast_add)
        await callback.answer()
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.prishli_tekst_rassylki")
        )
        return
    if (callback.data or "").startswith("adm:bc:"):
        if callback.data == "adm:bc:stop":
            app.broadcast.stop()
            await callback.answer(
                t(_lang(app, callback.from_user), "bot.ostanavlivayu_posle_tekuschego"),
                show_alert=True,
            )
            return
        text = (await state.get_data()).get("text") or ""
        await state.clear()
        if callback.data == "adm:bc:off":
            await callback.answer(t(_lang(app, callback.from_user), "bot.otmeneno2"))
            return
        await callback.answer()
        app.broadcast.start()
        people = app.quota.recipients()
        await callback.message.answer(
            t(_lang(app, callback.from_user), "bot.shlyu_mozhno_ostanovit", total=len(people)),
        )
        report = await broadcast.run(
            text,
            people,
            lambda user_id, body: callback.bot.send_message(user_id, body),
            broadcast=app.broadcast,
            skip={callback.from_user.id},
        )
        _audit(app, callback.from_user.id, "broadcast", 0, report.line())
        await callback.message.answer("📣 " + report.line())
        return
    if len(parts) > 3 and parts[1] == "do" and parts[2] in {"msg", "until"}:
        target = int(parts[3])
        await state.set_state(Flow.admin_input)
        await state.update_data(target=target, mode=parts[2])
        await callback.answer()
        if parts[2] == "msg":
            await callback.message.answer(
                t(_lang(app, callback.from_user), "bot.prishli_tekst_dlya", target=target)
            )
        else:
            await callback.message.answer(
                t(_lang(app, callback.from_user), "bot.prishli_datu_do", target=target)
            )
        return
    if callback.data == "adm:csv":
        await callback.answer(t(_lang(app, callback.from_user), "bot.sobirayu_csv"))
        path = app.settings.data_dir / "export-users.csv"
        path.write_text(users_csv(app), encoding="utf-8")
        _audit(app, callback.from_user.id, "export", 0, "users.csv")
        await callback.message.answer_document(
            FSInputFile(path, filename="karuselshchik-users.csv"),
            caption="Пользователи: id, тариф, первый день, расход за день, звёзды, платежи.",
        )
        return
    try:
        screen, note = admin_screen(
            app,
            (callback.data or "").split(":"),
            actor=callback.from_user.id,
        )
    except (ValueError, IndexError, TypeError):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.ne_ponyal_deystvie"),
            show_alert=True,
        )
        return
    await callback.answer(note or "")
    if callback.message is not None:
        try:
            await callback.message.edit_text(screen.text, reply_markup=admin_keyboard(screen))
        except TelegramBadRequest:
            log.info("admin screen unchanged: %s", callback.data)


@router.message(Flow.broadcast_add, F.text)
async def on_broadcast_text(message: Message, app: App, state: FSMContext) -> None:
    """Первый шаг рассылки: текст от админа и превью ему же."""
    if not admin.is_admin(app, message.from_user.id):
        await state.clear()
        return
    text = (message.text or "").strip()
    if text == "/cancel":
        await state.clear()
        await message.answer(t(_lang(app, message.from_user), "bot.otmeneno"))
        return
    try:
        text = broadcast.check_text(text)
    except ValueError:
        await message.answer(t(_lang(app, message.from_user), "bot.pustoy_tekst_prishli"))
        return
    await state.update_data(text=text)
    await state.set_state(None)
    total = len(app.quota.recipients())
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"✅ Отправить {total}", callback_data="adm:bc:go"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="adm:bc:off"),
            ],
            [InlineKeyboardButton(text="⏹ Стоп во время рассылки", callback_data="adm:bc:stop")],
        ]
    )
    await message.answer(
        t(_lang(app, message.from_user), "bot.prevyu_tak_uvidyat", total=total, text=text),
        reply_markup=keyboard,
    )


@router.message(Flow.admin_input, F.text)
async def on_admin_input(
    message: Message, app: App, state: FSMContext, bot: Bot
) -> None:
    """Ввод админа после «✉️ Написать» или «📅 PRO до даты»."""
    data = await state.get_data()
    if not admin.is_admin(app, message.from_user.id):
        await state.clear()
        return
    text = (message.text or "").strip()
    target = int(data.get("target") or 0)
    mode = data.get("mode")
    if text == "/cancel":
        await state.clear()
        await message.answer(t(_lang(app, message.from_user), "bot.otmeneno"))
        return
    if mode == "msg":
        try:
            await bot.send_message(target, text[:4000])
        except TelegramBadRequest as exc:
            await message.answer(t(_lang(app, message.from_user), "bot.ne_dostavleno", exc=exc))
            await state.clear()
            return
        _audit(app, message.from_user.id, "dm", target, text[:80])
        await message.answer(t(_lang(app, message.from_user), "bot.otpravleno", target=target))
    elif mode == "until":
        day = _parse_day(text)
        if day is None:
            await message.answer(t(_lang(app, message.from_user), "bot.ne_ponyal_datu"))
            return
        app.quota.grant_until(target, date.fromisoformat(day))
        _audit(app, message.from_user.id, "pro_until", target, f"до {day}")
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.pro_dlya_do",
                target=target,
                until=date.fromisoformat(day),
            ),
        )
    await state.clear()


@router.message(Command("forget"))
async def on_forget(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    app.forget_user(message.from_user.id)
    await message.answer(
        t(lang, "forget.done"), reply_markup=menu_keyboard(app, lang=lang)
    )


@router.message(Command("privacy"))
async def on_privacy(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(t(lang, "privacy.body"))


@router.message(Command("mydata"))
async def on_mydata(message: Message, app: App) -> None:
    """Отдаёт человеку всё, что о нём хранится, одним JSON-файлом."""
    lang = _lang(app, message.from_user)
    try:
        payload = export_json(app, message.from_user.id).encode("utf-8")
    except Exception:  # noqa: BLE001 — битый файл не должен ронять хендлер
        log.exception("mydata: не удалось собрать выгрузку для %s", message.from_user.id)
        await message.answer(t(lang, "mydata.failed"))
        return
    document = BufferedInputFile(payload, filename=export_name(message.from_user.id))
    await message.answer_document(document, caption=t(lang, "mydata.caption"))


@router.message(Command("help"))
async def on_help(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(
        t(lang, "help.body", bot=app.settings.bot_username),
        reply_markup=menu_keyboard(app, message.from_user.id, lang),
    )


@router.message(Command("styles"))
async def on_styles(message: Message, app: App) -> None:
    await _send_previews(message, app)


@router.callback_query(F.data == "menu:styles")
async def on_styles_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await _send_previews(callback.message, app)


async def _send_previews(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    items = preview_paths()
    if not items:
        await message.answer(t(lang, "styles.empty"))
        return
    await message.answer_media_group(
        [
            InputMediaPhoto(media=FSInputFile(path), caption=THEMES[key].name)
            for key, path in items
        ]
    )
    await message.answer(t(lang, "styles.hint"))


@router.message(Command("lang"))
async def on_lang(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(
        t(lang, "lang.title", current=LANGUAGES[lang]),
        reply_markup=lang_keyboard(lang),
    )


@router.callback_query(F.data == "menu:lang")
async def on_lang_button(callback: CallbackQuery, app: App) -> None:
    lang = _lang(app, callback.from_user)
    await callback.answer()
    await callback.message.answer(
        t(lang, "lang.title", current=LANGUAGES[lang]),
        reply_markup=lang_keyboard(lang),
    )


@router.callback_query(F.data.startswith("lang:"))
async def on_lang_choice(callback: CallbackQuery, app: App) -> None:
    code = callback.data.split(":", 1)[1]
    if app.languages is None:
        await callback.answer()
        return
    chosen = app.languages.set(callback.from_user.id, normalize(code))
    await callback.message.edit_reply_markup(reply_markup=lang_keyboard(chosen))
    await callback.answer(t(chosen, "lang.saved", name=LANGUAGES[chosen]))


def brand_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🎨 Цвет", callback_data="brand:accent")
    builder.button(text="🖼 Логотип", callback_data="brand:logo")
    builder.button(text="🗑 Убрать", callback_data="brand:clear")
    builder.button(text="⬅️ Меню", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def brand_text(app: App, user_id: int) -> str:
    accent = app.brand.accent_text(user_id)
    logo = app.brand.logo(user_id)
    accent_line = (
        f"Акцент: {accent}, читается на {len(usable_themes(app.brand.accent(user_id)))} "
        f"из {len(THEMES)} шаблонов"
        if accent
        else "Акцент: родной цвет шаблона"
    )
    logo_line = "Логотип: есть, ставится на финальную карточку" if logo else "Логотип: нет"
    return (
        "🏷 Бренд\n\n"
        f"{accent_line}\n{logo_line}\n\n"
        "Акцент заменяет цвет шаблона только там, где он читается на фоне "
        "(контраст 4.5:1), на остальных остаётся родной.\n"
        "Логотип — PNG или фото, не больше 5 МБ; на карточке занимает до 12% ширины."
    )


@router.message(Command("brand"))
async def on_brand(message: Message, app: App) -> None:
    await message.answer(
        brand_text(app, message.from_user.id), reply_markup=brand_keyboard()
    )


@router.callback_query(F.data == "menu:brand")
async def on_brand_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await callback.message.answer(
        brand_text(app, callback.from_user.id), reply_markup=brand_keyboard()
    )


@router.callback_query(F.data == "brand:accent")
async def on_brand_accent(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await callback.answer()
    await state.set_state(Flow.brand_accent)
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_cvet_v")

    )


@router.message(Flow.brand_accent, F.text)
async def on_brand_color(message: Message, app: App, state: FSMContext) -> None:
    color = parse_color(message.text or "")
    if color is None:
        await message.answer(t(_lang(app, message.from_user), "bot.eto_ne_cvet"))
        return
    themes = usable_themes(color)
    if not themes:
        await message.answer(
            t(_lang(app, message.from_user), "bot.takoy_cvet_slivaetsya")

        )
        return
    app.brand.set_accent(message.from_user.id, message.text or "")
    await state.clear()
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.gotovo_chitaetsya_na",
            color=color,
            readable=len(themes),
            total=len(THEMES),
        ),
        reply_markup=brand_keyboard(),
    )


@router.callback_query(F.data == "brand:logo")
async def on_brand_logo(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await callback.answer()
    await state.set_state(Flow.brand_logo)
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_logotip_kartinkoy")

    )


@router.message(Flow.brand_logo, F.photo | F.document)
async def on_brand_logo_file(message: Message, app: App, state: FSMContext) -> None:
    if message.document is not None:
        name = (message.document.file_name or "").lower()
        mime = message.document.mime_type or ""
        if not (mime.startswith("image/") or name.endswith(".png")):
            await message.answer(t(_lang(app, message.from_user), "bot.nuzhna_kartinka_png"))
            return
        if (message.document.file_size or 0) > 5 * 1024 * 1024:
            await message.answer(t(_lang(app, message.from_user), "bot.fayl_bolshe_5"))
            return
        file_id = message.document.file_id
    else:
        file_id = message.photo[-1].file_id
    buffer = io.BytesIO()
    try:
        await message.bot.download(file_id, destination=buffer)
        app.brand.save_logo(message.from_user.id, buffer.getvalue())
    except ValueError as exc:
        await message.answer(t(_lang(app, message.from_user), "bot.ne_poluchilos_prishli", exc=exc))
        return
    except TelegramBadRequest:
        await message.answer(t(_lang(app, message.from_user), "bot.ne_smog_skachat"))
        return
    await state.clear()
    await message.answer(
        t(_lang(app, message.from_user), "bot.logotip_sohrann_poyavitsya"),
        reply_markup=brand_keyboard(),
    )


@router.message(Flow.brand_logo, F.text)
async def on_brand_logo_text(message: Message, app: App) -> None:
    await message.answer(t(_lang(app, message.from_user), "bot.zhdu_kartinku_ili"))


@router.callback_query(F.data == "brand:clear")
async def on_brand_clear(callback: CallbackQuery, app: App) -> None:
    app.brand.forget(callback.from_user.id)
    await callback.answer(t(_lang(app, callback.from_user), "bot.ubral_cvet_i"))
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.cvet_i_logotip"),
        reply_markup=brand_keyboard(),
    )


@router.message(Command("cancel"))
async def on_cancel(message: Message, app: App, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(app, message.from_user)
    await message.answer(
        t(lang, "cancelled"), reply_markup=menu_keyboard(app, message.from_user.id, lang)
    )


@router.message(Command("limit"))
async def on_limit(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    quota = app.quota.peek(message.from_user.id)
    until = app.quota.plan_until(message.from_user.id)
    await message.answer(
        f"{t(lang, 'limit.title', plan=quota.plan)}\n{_quota_line(quota, until, lang)}",
        reply_markup=menu_keyboard(app, message.from_user.id, lang),
    )


@router.message(Command(PRO_COMMAND))
async def on_pro(message: Message, app: App) -> None:
    parts = (message.text or "").split(maxsplit=1)
    code = parts[1].strip() if len(parts) > 1 else ""
    if not code:
        await _pro_offer(message, app, message.from_user.id, edit=False)
        return
    expected = app.settings.pro_code
    if not expected or code != expected:
        activated = _activate_code(app, code, message.from_user.id)
        if activated is None:
            await message.answer(
                t(_lang(app, message.from_user), "bot.kod_ne_podoshl")

            )
            return
        days, until = activated
        await message.answer(
            t(_lang(app, message.from_user), "bot.kod_prinyat_pro", days=days, until=until),
            reply_markup=menu_keyboard(app),
        )
        return
    until = app.quota.extend_pro(message.from_user.id, app.settings.pro_days)
    await message.answer(
        t(_lang(app, message.from_user), "bot.pro_vklyuchn_limit", until=until),
        reply_markup=menu_keyboard(app),
    )


def _activate_code(app: App, code: str, user_id: int) -> tuple[int, datetime] | None:
    """Активирует реферальный код и продлевает PRO обоим. None — код не принят."""
    activated = app.referrals.activate(code, user_id)
    if activated is None:
        return None
    until = app.quota.extend_pro(user_id, activated.days)
    app.quota.extend_pro(activated.owner_id, app.settings.referral_days)
    return activated.days, until


async def _pro_offer(message: Message, app: App, user_id: int, *, edit: bool) -> None:
    settings = app.settings
    quota = app.quota.peek(user_id)
    until = app.quota.plan_until(user_id)
    text = (
        "PRO: без лимита на генерации и без подписи на карточках.\n"
        f"{_quota_line(quota, until)}\n\n"
        f"Подписка на {settings.pro_days} дней — {settings.pro_stars} ⭐ прямо здесь, "
        "картой ничего платить не нужно: звёзды списываются со счёта Telegram.\n\n"
        "Есть код — пришли /pro КОД."
    )
    if edit:
        await message.edit_text(text, reply_markup=pro_keyboard(app, user_id))
    else:
        await message.answer(text, reply_markup=pro_keyboard(app, user_id))


@router.callback_query(F.data == "pro:renewstop")
async def on_renew_stop(callback: CallbackQuery, app: App) -> None:
    app.nudges.optout_renewal(callback.from_user.id)
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.horosho_napominaniya_vyklyucheny"),
        reply_markup=menu_keyboard(app),
    )
    await callback.answer()


@router.callback_query(F.data == "pro:trial")
async def on_pro_trial(callback: CallbackQuery, app: App) -> None:
    user_id = callback.from_user.id
    if not app.quota.trial_available(user_id):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.trial_uzhe_byl"),
            show_alert=True,
        )
        return
    until = app.quota.grant_trial(user_id, days=app.settings.trial_days)
    _audit(app, user_id, "trial", user_id, f"до {until:%d.%m.%Y}")
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.trial_aktivirovan_pro", until=until),
        reply_markup=menu_keyboard(app),
    )
    await callback.answer(t(_lang(app, callback.from_user), "bot.priyatnoy_raboty"))


@router.callback_query(F.data == "pro:pack")
async def on_pack_buy(callback: CallbackQuery, app: App, bot: Bot) -> None:
    settings = app.settings
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"Пакет {settings.pack_size} генераций",
        description="Тратятся, когда дневной лимит исчерпан. Не сгорают.",
        payload=pack_payload(callback.from_user.id, settings.pack_size),
        provider_token="",
        currency=STARS,
        prices=[
            LabeledPrice(label=f"Пакет {settings.pack_size}", amount=settings.pack_stars)
        ],
        start_parameter=str(PaymentKind.PACK),
    )
    await callback.answer(t(_lang(app, callback.from_user), "bot.scht_v_chate"))


@router.callback_query(F.data == "pro:buy")
async def on_pro_buy(callback: CallbackQuery, app: App, bot: Bot) -> None:
    settings = app.settings
    price = price_for(settings, app.quota, callback.from_user.id)
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"PRO на {settings.pro_days} дней",
        description="Без лимита на карусели и кружки, без подписи на карточках.",
        payload=pro_payload(callback.from_user.id, settings.pro_days),
        provider_token="",
        currency=STARS,
        prices=[
            LabeledPrice(label=f"PRO {settings.pro_days} дней", amount=price)
        ],
        start_parameter=str(PaymentKind.PRO),
    )
    await callback.answer(t(_lang(app, callback.from_user), "bot.scht_v_chate"))


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery, app: App) -> None:
    parsed = parse_any_payload(query.invoice_payload)
    if parsed is None or parsed[1] != query.from_user.id:
        await query.answer(ok=False, error_message="Счёт выставлен другому аккаунту.")
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_paid(message: Message, app: App) -> None:
    payment = message.successful_payment
    parsed = parse_any_payload(payment.invoice_payload)
    if parsed is None or parsed[1] != message.from_user.id:
        log.warning("payment without our payload: %s", payment.invoice_payload)
        await message.answer(t(_lang(app, message.from_user), "bot.platzh_prishl_no"))
        return
    kind, _user_id, count = parsed
    fresh = app.payments.record(
        payment.telegram_payment_charge_id,
        message.from_user.id,
        payment.total_amount,
        count,
    )
    receipt_line = (
        f"Чек: <code>{html.escape(payment.telegram_payment_charge_id)}</code>"
    )
    if kind == PaymentKind.PACK:
        balance = app.quota.credits(message.from_user.id)
        if fresh:
            balance = app.quota.add_credits(message.from_user.id, count)
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.oplata_prinyata_paket",
                payment=payment,
                balance=balance,
                receipt_line=receipt_line,
            ),
            parse_mode="HTML",
            reply_markup=menu_keyboard(app),
        )
        return
    days = count
    until = app.quota.plan_until(message.from_user.id)
    if fresh:
        until = app.quota.extend_pro(message.from_user.id, days)
        # R6.5: заплативший фиксирует свою цену — повышение его не коснётся
        app.quota.lock_price(message.from_user.id, payment.total_amount)
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.oplata_prinyata_pro",
            payment=payment,
            days=days,
            until=until,
            receipt_line=receipt_line,
        ),
        parse_mode="HTML",
        reply_markup=menu_keyboard(app),
    )


@router.callback_query(F.data.startswith("adm:refund:"))
async def on_admin_refund(callback: CallbackQuery, app: App, bot: Bot) -> None:
    if not admin.is_admin(app, callback.from_user.id):
        await callback.answer(t(_lang(app, callback.from_user), "bot.net_dostupa"), show_alert=True)
        return
    charge_id = callback.data.removeprefix("adm:refund:")
    receipt = app.payments.find(charge_id)
    if receipt is None:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.chek_ne_nayden"),
            show_alert=True,
        )
        return
    if app.payments.is_refunded(charge_id):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.etot_chek_uzhe"),
            show_alert=True,
        )
        return
    try:
        await bot.refund_star_payment(
            user_id=receipt.user_id, telegram_payment_charge_id=charge_id
        )
    except Exception as exc:  # noqa: BLE001 - любой сбой API Telegram: лог + ответ админу
        log.warning("refund failed for %s: %s", charge_id, exc)
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.telegram_otklonil_vozvrat", exc=exc),
            show_alert=True,
        )
        return
    if not app.payments.mark_refunded(charge_id):
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.gonka_chek_uzhe"),
            show_alert=True,
        )
        return
    _audit(app, callback.from_user.id, "refund", receipt.user_id, f"{receipt.stars} ⭐")
    screen = admin.money(app)
    await callback.message.edit_text(
        t(
            _lang(app, callback.from_user),
            "bot.vozvrat_vypolnen",
            stars=receipt.stars,
            user_id=receipt.user_id,
            screen_text=screen.text,
        ),
        reply_markup=admin_keyboard(screen),
    )
    await callback.answer(t(_lang(app, callback.from_user), "bot.vozvrat_otpravlen"))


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

    from .circle.clip import split_plan
    from .service import build_circle_segments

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


@router.callback_query(F.data.startswith("adm:modhide:"))
async def on_mod_hide(callback: CallbackQuery, app: App) -> None:
    if not admin.is_admin(app, callback.from_user.id):
        await callback.answer(t(_lang(app, callback.from_user), "bot.net_dostupa"), show_alert=True)
        return
    from .moderation import Moderation

    _prefix, report_id, item_id = callback.data.split(":")
    mod = Moderation(app.settings.db_path)
    mod.hide_item(int(item_id), callback.from_user.id)
    mod.resolve(int(report_id))
    _audit(app, callback.from_user.id, "mod_hide", int(item_id), f"report {report_id}")
    screen = admin.moderation(app)
    await callback.message.edit_text(screen.text, reply_markup=admin_keyboard(screen))
    await callback.answer(t(_lang(app, callback.from_user), "bot.karusel_skryta_zhaloba"))


@router.callback_query(F.data.startswith("adm:modok:"))
async def on_mod_dismiss(callback: CallbackQuery, app: App) -> None:
    if not admin.is_admin(app, callback.from_user.id):
        await callback.answer(t(_lang(app, callback.from_user), "bot.net_dostupa"), show_alert=True)
        return
    from .moderation import Moderation

    report_id = int(callback.data.removeprefix("adm:modok:"))
    Moderation(app.settings.db_path).resolve(report_id)
    screen = admin.moderation(app)
    await callback.message.edit_text(screen.text, reply_markup=admin_keyboard(screen))
    await callback.answer(t(_lang(app, callback.from_user), "bot.zhaloba_otklonena"))


@router.callback_query(F.data.startswith("showcase:offer:"))
async def on_showcase_offer(callback: CallbackQuery, app: App) -> None:
    """Автор сам нажал «В витрину» — это и есть согласие (R4.8)."""
    item_id = int(callback.data.removeprefix("showcase:offer:"))
    item = app.library.get(item_id, callback.from_user.id)
    if item is None:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eta_karusel_ne"),
            show_alert=True,
        )
        return
    from .showcase import Showcase

    showcase = Showcase(app.settings.db_path)
    showcase.add(item_id, callback.from_user.id, item.title, item.theme, item.file_ids)
    await callback.answer(t(_lang(app, callback.from_user), "bot.karusel_v_vitrine"))
    # кнопка больше не нужна — перерисуем без неё
    try:
        await callback.message.edit_reply_markup(
            reply_markup=after_carousel_keyboard(app)
        )
    except Exception:  # noqa: BLE001, S110 - разметка сообщения могла устареть: молча пропускаем осознанно
        pass


@router.message(F.text == "/showcase")
async def on_showcase(message: Message, app: App, bot: Bot) -> None:
    """Витрина: лучшие карусели по согласию авторов + кнопка «такую же»."""
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    from .moderation import Moderation
    from .showcase import Showcase

    showcase = Showcase(app.settings.db_path)
    mod = Moderation(app.settings.db_path)
    items = [it for it in showcase.latest(5) if not mod.is_hidden(it.item_id)]
    if not items:
        await message.answer(
            t(_lang(app, message.from_user), "bot.vitrina_poka_pusta"),
            reply_markup=menu_keyboard(app),
        )
        return
    builder = InlineKeyboardBuilder()
    for item in items:
        await bot.send_media_group(
            message.chat.id,
            media=[
                InputMediaPhoto(media=fid) for fid in item.file_ids[:10]
            ],
        )
        theme_name = THEMES[item.theme].name if item.theme in THEMES else item.theme
        builder.button(
            text=f"🎨 Такую же: «{item.title[:30]}» ({theme_name})",
            callback_data=f"showcase:use:{item.theme}",
        )
    # подписанные ссылки для шаринга (R9.8): TTL 30 дней, непредсказуемые
    from .signing import derive_key, sign

    key = derive_key(app.settings.bot_token)
    share_lines = []
    for index, item in enumerate(items, start=1):
        token = sign(f"showcase:{item.item_id}", key)
        link = f"https://t.me/{app.settings.bot_username}?start=sc_{token}"
        share_lines.append(f"{index}. {link}")
    builder.adjust(1)
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.vitrina_karuseli_ot",
            count=showcase.count(),
            links="\n".join(share_lines),
        ),
        reply_markup=builder.as_markup(),
    )


@router.callback_query(F.data.startswith("showcase:use:"))
async def on_showcase_use(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    """«Сделать такую же»: шаблон предвыбран, осталось прислать текст."""
    theme = callback.data.removeprefix("showcase:use:")
    if theme not in THEMES:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.etot_shablon_bolshe"),
            show_alert=True,
        )
        return
    await state.update_data(theme=theme)
    await state.set_state(Flow.text)
    await callback.message.answer(
        t(
            _lang(app, callback.from_user),
            "bot.shablon_vybran_prishli",
            theme_name=THEMES[theme].name,
        )
    )
    await callback.answer()


@router.callback_query(F.data == "menu:home")
async def on_home(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.chto_delaem"), reply_markup=menu_keyboard(app)
    )
    await callback.answer()


@router.callback_query(F.data == "menu:cancel")
async def on_cancel_cb(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.otmenil"),
        reply_markup=menu_keyboard(app),
    )
    await callback.answer()


@router.callback_query(F.data == "menu:carousel")
async def on_carousel_menu(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await state.set_state(Flow.text)
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.prishli_tekst_zametku")

    )
    await callback.answer()


@router.callback_query(F.data == "menu:circle")
async def on_circle_menu(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await state.set_state(Flow.video)
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.prishli_video_ili")

    )
    await callback.answer()


@router.callback_query(F.data == "menu:pro")
async def on_pro_menu(callback: CallbackQuery, app: App) -> None:
    await _pro_offer(callback.message, app, callback.from_user.id, edit=True)
    await callback.answer()


def _ref_text(app: App, user_id: int) -> str:
    code = app.referrals.ensure_code(user_id, app.settings.referral_days)
    link = f"https://t.me/{app.settings.bot_username}?start=ref_{code.code}"
    invited = app.referrals.invited(user_id)
    tail = (
        f"Уже пришли: {invited}. Каждый дал тебе {code.days} дней PRO."
        if invited
        else "Пока никто не пришёл — ссылка одноразовая, но живёт до активации."
    )
    return (
        "🎁 Пригласи друга: он получит "
        f"{code.days} дней PRO, ты — столько же за каждого, кто придёт по ссылке.\n\n"
        f"Твоя ссылка:\n{link}\n\n{tail}"
    )


@router.message(Command("ref"))
async def on_ref(message: Message, app: App) -> None:
    await message.answer(
        _ref_text(app, message.from_user.id), reply_markup=menu_keyboard(app)
    )


@router.callback_query(F.data == "menu:ref")
async def on_ref_menu(callback: CallbackQuery, app: App) -> None:
    await callback.message.edit_text(
        _ref_text(app, callback.from_user.id), reply_markup=menu_keyboard(app)
    )
    await callback.answer()


@router.message(Flow.text, F.text | F.caption)
async def _timed_source(app: App, fetch: Awaitable[str]) -> str:
    """Загрузка статьи со замером — цифры попадают на экран «Скорость»."""
    started = time.perf_counter()
    try:
        return await fetch
    finally:
        app.metrics.timing("source", (time.perf_counter() - started) * 1000)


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
    await state.update_data(
        text=text, format=DEFAULT_FORMAT, cover=str(cover) if cover else None
    )
    await state.set_state(Flow.theme)
    await message.answer(
        note
        + numbers_warning(text)
        + t(lang, "theme.prompt", chars=len(text))
        + _quota_line(quota, lang=lang)
        + t(lang, "theme.formats"),
        reply_markup=themes_keyboard(),
    )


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


@router.callback_query(F.data.startswith("fmt:"))
async def on_format(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    fmt = callback.data.split(":", 1)[1]
    if fmt not in CARD_FORMATS:
        await callback.answer(t(_lang(app, callback.from_user), "bot.neizvestnyy_format"))
        return
    await state.update_data(format=fmt)
    label, size = CARD_FORMATS[fmt]
    await callback.message.edit_reply_markup(reply_markup=themes_keyboard(fmt))
    await callback.answer(
        t(_lang(app, callback.from_user), "bot.format", label=label, size_text=size_label(size)),
    )


@router.callback_query(F.data.startswith("theme:"))
async def on_theme(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    theme = callback.data.split(":", 1)[1]
    data = await state.get_data()
    text = data.get("text")
    if not text:
        await callback.message.edit_text(
            t(
                _lang(app, callback.from_user),
                "bot.tekst_poteryalsya_prishli"), reply_markup=menu_keyboard(app,
            )
        )
        await callback.answer()
        return
    variants = list(title_variants(text))
    if not variants:
        variants = ["Карусель"]
    await state.update_data(theme=theme, title_variants=variants, title_index=0)
    await state.set_state(Flow.title)
    await callback.message.edit_text(title_prompt(variants, 0), reply_markup=title_keyboard())
    await callback.answer(t(_lang(app, callback.from_user), "bot.vyberi_zagolovok"))


@router.callback_query(F.data == "title:next")
async def on_title_next(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    data = await state.get_data()
    variants = list(data.get("title_variants") or [])
    if not variants:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.snachala_vyberi_shablon"),
            show_alert=True,
        )
        return
    index = (int(data.get("title_index") or 0) + 1) % len(variants)
    await state.update_data(title_index=index)
    await callback.message.edit_text(
        title_prompt(variants, index), reply_markup=title_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "title:own")
async def on_title_own(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await state.set_state(Flow.title)
    await callback.message.edit_text(
        t(_lang(app, callback.from_user), "bot.prishli_svoy_zagolovok")
    )
    await callback.answer()


@router.callback_query(F.data == "title:take")
async def on_title_take(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    data = await state.get_data()
    variants = list(data.get("title_variants") or [])
    index = int(data.get("title_index") or 0)
    title = variants[index] if variants else None
    await callback.answer(t(_lang(app, callback.from_user), "bot.sobirayu_kartochki"))
    await _render_carousel(callback.message, app, state, callback.from_user.id, data, title)


@router.message(Flow.title, F.text)
async def on_title_text(message: Message, app: App, state: FSMContext) -> None:
    title, truncated = custom_title(message.text or "")
    if not title:
        await message.answer(t(_lang(app, message.from_user), "bot.pustoy_zagolovok_prishli"))
        return
    if truncated:
        await message.answer(
            t(_lang(app, message.from_user), "bot.zagolovok_dlinnee_80")
        )
    data = await state.get_data()
    await _render_carousel(message, app, state, message.from_user.id, data, title)


def _cover_path(data: dict) -> Path | None:
    """Фон обложки из данных шага; пропал файл — карусель соберётся без него."""
    raw = data.get("cover")
    if not raw:
        return None
    path = Path(str(raw))
    return path if path.is_file() else None


async def _thank_inviter(message: Message, app: App, user_id: int) -> None:
    """Три активных друга — PRO на месяц пригласившему; сообщаем ему, если получилось."""
    try:
        owner = app.reward_inviter(user_id)
    except Exception as exc:  # noqa: BLE001 - бонус не должен ломать выдачу карусели
        log.warning("invite bonus failed: %s", exc)
        return
    if owner is None:
        return
    try:
        await message.bot.send_message(
            owner,
            "🎉 Три друга, которых ты пригласил, уже делают карусели — "
            "дал тебе PRO на месяц бесплатно. Спасибо!",
        )
    except Exception as exc:  # noqa: BLE001 - пользователь мог заблокировать бота
        log.info("invite bonus message not sent: %s", exc)


async def _render_carousel(
    message: Message,
    app: App,
    state: FSMContext,
    user_id: int,
    data: dict,
    title: str | None,
) -> None:
    text = data.get("text")
    theme = str(data.get("theme") or DEFAULT_THEME)
    fmt = str(data.get("format") or DEFAULT_FORMAT)
    size = get_format(fmt)[1]
    if not text:
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.tekst_poteryalsya_prishli"), reply_markup=menu_keyboard(app,
            )
        )
        return
    app.metrics.bump_day(THEME)

    wait = app.guard.check_rate(user_id)
    if wait:
        await message.answer(
            t(_lang(app, message.from_user), "bot.slishkom_chasto_podozhdi2", wait=wait),
        )
        return
    quota = app.quota.peek(user_id)
    out_dir = app.library_dir / str(user_id) / secrets.token_hex(8)
    try:
        async with app.guard.heavy(user_id):
            started = time.perf_counter()
            result = await asyncio.to_thread(
                build_carousel,
                text,
                out_dir=out_dir,
                theme=theme,
                handle=app.handle,
                with_watermark=app.quota.plan(user_id) != Plan.PRO,
                min_chars=app.settings.min_source_chars,
                max_cards=app.settings.max_cards,
                size=size,
                cache_dir=app.settings.data_dir / "cache",
                cta=cta_text(cta_variant(user_id), THEMES[theme].cta),
                title=title,
                accent=app.brand.accent_text(user_id),
                logo=app.brand.logo(user_id),
                background=_cover_path(data),
                blocked_check=_blocked_check(app),
            )
            app.metrics.timing("render", (time.perf_counter() - started) * 1000)
    except Overloaded:
        cleanup(out_dir)
        await message.answer(
            t(_lang(app, message.from_user), "bot.seychas_sobirayu_tvoyu")
        )
        return
    except TimeoutError:
        cleanup(out_dir)
        await message.answer(t(_lang(app, message.from_user), "bot.ne_uspel_sobrat"))
        return
    except BlockedTheme:
        cleanup(out_dir)
        await message.answer(t(_lang(app, message.from_user), "bot.eta_tema_seychas"))
        return
    except TextTooShort as exc:
        await message.answer(
            t(_lang(app, message.from_user), "bot.ne_hvatilo_materiala", exc=exc)
        )
        cleanup(out_dir)
        return

    sent = await message.answer_media_group(
        _media_for(result.paths, as_documents=app.settings.send_as_documents)
    )
    file_ids = tuple(_remembered_id(item) for item in sent)
    if file_ids:
        item_id = app.library.add(
            user_id,
            result.deck.title,
            theme,
            file_ids,
            dir=str(out_dir),
        )
        # Колода рядом с картинками: по ней «Переделать карточку» пересоберёт одну,
        # не задевая остальные. Кегль тела храним, чтобы вёрстка не поехала.
        layout = deck_to_dict(result.deck)
        layout["size"] = list(size)
        layout["body_size"] = CardRenderer(
            THEMES[theme], size=size, handle=app.handle
        ).deck_body_size(result.deck)
        (out_dir / "deck.json").write_text(
            json.dumps(layout, ensure_ascii=False), encoding="utf-8"
        )
        _purge_history(app, user_id)
    app.metrics.bump(CAROUSEL)
    app.metrics.bump_day(RENDERED)
    app.metrics.bump_day(metric_rendered(cta_variant(user_id)))
    await _thank_inviter(message, app, user_id)
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.gotovo_kartochek_shablon",
            cards=len(result.paths),
            size_text=size_label(size),
            theme_name=THEMES[theme].name,
            quota_line=_quota_line(quota),
            app=app,
        ),
        reply_markup=after_carousel_keyboard(app, item_id if file_ids else None),
    )
    await state.clear()


STYLE_LABELS = {
    "classic": "Классика — белый караоке-текст снизу",
    "big": "Крупно — большие буквы, жирная обводка",
    "minimal": "Минимал — мелкий строчный текст",
    "top": "Сверху — подпись над лицом",
    "keywords": "Только ключевые — без стоп-слов",
}


@router.message(F.text.startswith("/report"))
async def on_report(message: Message, app: App) -> None:
    """Жалоба ответом на карточку карусели (R7.7). Попадает в очередь админки."""
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    reply = message.reply_to_message
    file_id = None
    if reply and reply.photo:
        file_id = reply.photo[-1].file_id
    elif reply and reply.document:
        file_id = reply.document.file_id
    if file_id is None:
        await message.answer(t(_lang(app, message.from_user), "bot.otvet_komandoy_report"))
        return
    item_id = app.library.find_by_file_id(file_id) if hasattr(app.library, "find_by_file_id") else 0
    from .moderation import Moderation

    reason = message.text.removeprefix("/report").strip()
    Moderation(app.settings.db_path).report(item_id or 0, message.from_user.id, reason)
    await message.answer(t(_lang(app, message.from_user), "bot.zhaloba_prinyata_moderator"))


MUSIC_LABELS = {
    "off": "Без музыки — оригинальный звук",
    "on": "С музыкой — фоновый луп, приглушается под речь",
    "mute": "Тишина — кружок без звука",
}


@router.message(F.text == "/music")
async def on_music(message: Message, app: App) -> None:
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    prefs = Prefs(app.settings.db_path)
    current = prefs.music(message.from_user.id)
    builder = InlineKeyboardBuilder()
    for mode, label in MUSIC_LABELS.items():
        mark = "✓ " if mode == current else ""
        builder.button(text=f"{mark}{label}", callback_data=f"musicmode:{mode}")
    builder.adjust(1)
    await message.answer(
        t(_lang(app, message.from_user), "bot.zvuk_tvoih_kruzhkov"),
        reply_markup=builder.as_markup(),
    )


@router.callback_query(F.data.startswith("musicmode:"))
async def on_music_pick(callback: CallbackQuery, app: App) -> None:
    mode = callback.data.removeprefix("musicmode:")
    try:
        Prefs(app.settings.db_path).set_music(callback.from_user.id, mode)
    except ValueError:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.neizvestnyy_rezhim"),
            show_alert=True,
        )
        return
    await callback.message.edit_text(
        t(
            _lang(app, callback.from_user),
            "bot.zvuk_kruzhkov_primenitsya",
            sound_label=MUSIC_LABELS[mode],
        ),
        reply_markup=menu_keyboard(app),
    )
    await callback.answer()


@router.message(F.text == "/substyle")
async def on_substyle(message: Message, app: App) -> None:
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    from .circle.subs import SUB_STYLES
    from .prefs import Prefs

    current = Prefs(app.settings.db_path).sub_style(message.from_user.id)
    builder = InlineKeyboardBuilder()
    for name in SUB_STYLES:
        mark = "✓ " if name == current else ""
        builder.button(
            text=f"{mark}{STYLE_LABELS.get(name, name)}", callback_data=f"substyle:{name}"
        )
    builder.adjust(1)
    await message.answer(
        t(_lang(app, message.from_user), "bot.stil_subtitrov_dlya"),
        reply_markup=builder.as_markup(),
    )


@router.callback_query(F.data.startswith("substyle:"))
async def on_substyle_pick(callback: CallbackQuery, app: App) -> None:
    from .prefs import Prefs

    name = callback.data.removeprefix("substyle:")
    try:
        Prefs(app.settings.db_path).set_sub_style(callback.from_user.id, name)
    except ValueError:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.neizvestnyy_preset"),
            show_alert=True,
        )
        return
    await callback.message.edit_text(
        t(
            _lang(app, callback.from_user),
            "bot.stil_subtitrov_primenitsya",
            style_label=STYLE_LABELS.get(name, name),
        ),
        reply_markup=menu_keyboard(app),
    )
    await callback.answer()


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

            from .circle.clip import split_plan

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


@router.callback_query(F.data == "again")
async def on_again(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.set_state(Flow.text)
    await state.update_data(text=None, cues=None, format=DEFAULT_FORMAT)
    await callback.answer()
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_novuyu_zametku"),
        reply_markup=menu_keyboard(app, callback.from_user.id),
    )


@router.callback_query(F.data == "redo")
async def on_redo(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    """R2.9: переделать одну карточку, не трогая остальные."""
    user_id = callback.from_user.id
    items = app.library.recent(user_id, limit=1)
    if not items:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.net_karuseli_dlya"),
            show_alert=True,
        )
        return
    item = items[0]
    layout = Path(item.dir) / "deck.json" if item.dir else None
    if layout is None or not layout.exists():
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eta_karusel_sohranena"), show_alert=True
        )
        return
    total = len(item.file_ids)
    await state.set_state(Flow.redo)
    await state.update_data(redo_item=item.id, redo_total=total, redo_index=None)
    await callback.answer()
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.kakuyu_kartochku_peredelat", total=total)
    )


@router.message(Flow.redo, F.text)
async def on_redo_text(message: Message, app: App, state: FSMContext) -> None:
    data = await state.get_data()
    text = (message.text or "").strip()
    total = int(data.get("redo_total") or 0)
    index = data.get("redo_index")
    if index is None:
        if not text.isdigit() or not 1 <= int(text) <= total:
            await message.answer(
                t(_lang(app, message.from_user), "bot.nuzhen_nomer_ot", total=total),
            )
            return
        await state.update_data(redo_index=int(text))
        await message.answer(
            t(_lang(app, message.from_user), "bot.prishli_novyy_tekst", text=text)
        )
        return
    try:
        await _redo_card(message, app, data, int(index), text)
    finally:
        await state.clear()


async def _redo_card(message: Message, app: App, data: dict, position: int, text: str) -> None:
    user_id = message.from_user.id
    item = app.library.get(int(data.get("redo_item") or 0), user_id)
    if item is None or not item.dir:
        await message.answer(t(_lang(app, message.from_user), "bot.karusel_uzhe_nedostupna"))
        return
    folder = Path(item.dir)
    layout_path = folder / "deck.json"
    if not layout_path.exists():
        await message.answer(t(_lang(app, message.from_user), "bot.ne_nashl_raskladku"))
        return
    layout = json.loads(layout_path.read_text(encoding="utf-8"))
    deck = deck_from_dict(layout)
    if not 1 <= position <= len(deck.slides):
        await message.answer(t(_lang(app, message.from_user), "bot.takoy_kartochki_v"))
        return

    slides = list(deck.slides)
    old = slides[position - 1]
    if old.kind == "cover":
        new_title, truncated = custom_title(text)
        if not new_title:
            await message.answer(t(_lang(app, message.from_user), "bot.pustoy_zagolovok_prishli2"))
            return
        if truncated:
            await message.answer(t(_lang(app, message.from_user), "bot.zagolovok_dlinnee_802"))
        slides[position - 1] = replace(old, title=new_title)
    else:
        body = " ".join(text.split())
        if not body:
            await message.answer(t(_lang(app, message.from_user), "bot.pustoy_tekst_prishli2"))
            return
        slides[position - 1] = replace(old, body=body, bullets=())
    updated = Deck(tuple(slides), deck.title if deck.title else slides[0].title)

    theme = item.theme
    size = tuple(layout.get("size") or (1080, 1350))
    try:
        path = await asyncio.to_thread(
            render_slide,
            updated,
            folder,
            position,
            theme=theme,
            handle=app.handle,
            size=size,
            with_watermark=app.quota.plan(user_id) != Plan.PRO,
            cta=cta_text(cta_variant(user_id), THEMES[theme].cta),
            body_size=layout.get("body_size"),
            accent=app.brand.accent_text(user_id),
            logo=app.brand.logo(user_id),
            background=_cover_path(data),
        )
    except (OSError, ValueError) as exc:
        log.warning("redo failed: %s", exc)
        await message.answer(t(_lang(app, message.from_user), "bot.ne_poluchilos_pererisovat"))
        return

    if app.settings.send_as_documents:
        sent = await message.answer_document(FSInputFile(path))
    else:
        sent = await message.answer_photo(FSInputFile(path))
    file_id = _remembered_id(sent)
    if file_id:
        app.library.replace_file_id(item.id, user_id, position - 1, file_id)

    new_layout = deck_to_dict(updated)
    new_layout["size"] = list(size)
    new_layout["body_size"] = layout.get("body_size")
    layout_path.write_text(
        json.dumps(new_layout, ensure_ascii=False), encoding="utf-8"
    )
    await message.answer(
        t(_lang(app, message.from_user), "bot.kartochka_peredelana_ostalnye", position=position),
        reply_markup=after_carousel_keyboard(app),
    )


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


@router.inline_query()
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
                accent=app.brand.accent_text(query.from_user.id),
                logo=app.brand.logo(query.from_user.id),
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
