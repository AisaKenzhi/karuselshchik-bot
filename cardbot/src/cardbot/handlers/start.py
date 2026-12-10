"""Старт, онбординг, подписка на канал и статистика."""

from __future__ import annotations

import html

from aiogram import Bot, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .. import admin
from ..cards.themes import THEMES
from ..i18n import t
from ..metrics import (
    START,
    format_stats,
)
from ..plans import Plan
from ..service import (
    App,
)
from ..share import decode_share_text
from ..subscription import is_subscribed
from ..whatsnew import VERSION as NEWS_VERSION
from ..whatsnew import SeenNews, news_line
from .helpers import _quota_line, _subscription_line
from .keyboards import menu_keyboard
from .pro import _activate_code
from .runtime import _lang, addressed_to_bot, router
from .sourceops import _accept_source_text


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


@router.message(Command("start"))
async def on_start(message: Message, app: App, state: FSMContext, bot: Bot) -> None:
    if not addressed_to_bot(message, app.settings.bot_username):
        return
    await state.clear()
    payload = (message.text or "").split(maxsplit=1)
    app.metrics.bump_day(START)
    arg = payload[1].strip() if len(payload) == 2 else ""
    if arg.startswith("sc_"):
        from ..showcase import Showcase
        from ..signing import derive_key, verify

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
    if len(payload) == 2 and payload[1].strip().startswith("team_"):
        from .teamops import join_team_by_payload

        if await join_team_by_payload(message, app, payload[1].strip()):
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
