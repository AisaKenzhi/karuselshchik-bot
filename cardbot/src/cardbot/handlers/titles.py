"""Выбор формата, темы и заголовка карусели."""

from __future__ import annotations

from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    Message,
)

from ..cards.formats import CARD_FORMATS, size_label
from ..i18n import t
from ..service import (
    App,
)
from ..textsplit import (
    custom_title,
    title_variants,
)
from .carouselops import _render_carousel
from .keyboards import menu_keyboard, themes_keyboard, title_keyboard, title_prompt
from .runtime import Flow, _lang, router


@router.callback_query(F.data.startswith("fmt:"))
async def on_format(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    fmt = callback.data.split(":", 1)[1]
    if fmt not in CARD_FORMATS:
        await callback.answer(t(_lang(app, callback.from_user), "bot.neizvestnyy_format"))
        return
    await state.update_data(format=fmt)
    label, size = CARD_FORMATS[fmt]
    data = await state.get_data()
    await callback.message.edit_reply_markup(
        reply_markup=themes_keyboard(fmt, data.get("pinned"))
    )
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
