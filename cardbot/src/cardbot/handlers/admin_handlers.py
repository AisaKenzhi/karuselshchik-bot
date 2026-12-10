"""Действия админки: колбэки, рассылка и ввод параметров."""

from __future__ import annotations

from datetime import date

from aiogram import Bot, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from .. import admin, broadcast
from ..export import users_csv
from ..i18n import t
from ..quota import _parse_day
from ..service import (
    App,
)
from .admin_core import _audit, admin_keyboard, admin_screen
from .runtime import Flow, _lang, log, router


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
