"""Витрина, публикация и модерация каруселей."""

from __future__ import annotations

from aiogram import Bot, F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .. import admin
from ..cards.themes import THEMES
from ..i18n import t
from ..service import (
    App,
)
from .admin_core import _audit, admin_keyboard
from .keyboards import after_carousel_keyboard, menu_keyboard
from .runtime import Flow, _lang, addressed_to_bot, router


@router.callback_query(F.data.startswith("adm:modhide:"))
async def on_mod_hide(callback: CallbackQuery, app: App) -> None:
    if not admin.is_admin(app, callback.from_user.id):
        await callback.answer(t(_lang(app, callback.from_user), "bot.net_dostupa"), show_alert=True)
        return
    from ..moderation import Moderation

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
    from ..moderation import Moderation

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
    from ..showcase import Showcase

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

    from ..moderation import Moderation
    from ..showcase import Showcase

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
    from ..signing import derive_key, sign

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
