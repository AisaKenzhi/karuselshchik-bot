"""PRO, пакеты генераций, платежи и возвраты."""

from __future__ import annotations

import html
from datetime import datetime

from aiogram import Bot, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)

from .. import admin
from ..i18n import t
from ..payments import (
    STARS,
    pack_payload,
    parse_any_payload,
    parse_team_payload,
    price_for,
    pro_payload,
)
from ..plans import PRO_COMMAND, PaymentKind
from ..service import (
    App,
)
from .admin_core import _audit, admin_keyboard
from .helpers import _quota_line
from .keyboards import menu_keyboard, pro_keyboard
from .runtime import _lang, log, router
from .teamops import settle_team_payment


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
    team_parsed = parse_team_payload(query.invoice_payload)
    if team_parsed is not None:
        await query.answer(ok=team_parsed[0] == query.from_user.id)
        return
    parsed = parse_any_payload(query.invoice_payload)
    if parsed is None or parsed[1] != query.from_user.id:
        await query.answer(ok=False, error_message="Счёт выставлен другому аккаунту.")
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_paid(message: Message, app: App) -> None:
    payment = message.successful_payment
    team_parsed = parse_team_payload(payment.invoice_payload)
    if team_parsed is not None and team_parsed[0] == message.from_user.id:
        await settle_team_payment(message, app, team_parsed)
        return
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
