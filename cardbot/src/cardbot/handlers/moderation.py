"""Жалобы и пользовательские настройки кружков."""

from __future__ import annotations

from aiogram import F
from aiogram.types import (
    CallbackQuery,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ..circle.subs import SUB_STYLES
from ..i18n import t
from ..prefs import Prefs
from ..service import (
    App,
)
from .keyboards import menu_keyboard
from .runtime import _lang, addressed_to_bot, router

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
    from ..moderation import Moderation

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

    from ..prefs import Prefs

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
    from ..prefs import Prefs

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
