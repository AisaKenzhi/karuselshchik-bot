"""Кнопки главного меню и реферальные ссылки."""

from __future__ import annotations

from aiogram import F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    Message,
)

from ..i18n import t
from ..service import (
    App,
)
from .keyboards import menu_keyboard
from .pro import _pro_offer
from .runtime import Flow, _lang, router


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
