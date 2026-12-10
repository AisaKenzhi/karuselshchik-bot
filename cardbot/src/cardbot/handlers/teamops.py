"""B2B-режим (R6.6): экран команды — состав, приглашения, общий счёт и лимит."""

from __future__ import annotations

from aiogram import Bot, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, LabeledPrice, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ..i18n import t
from ..payments import STARS, team_payload
from ..plans import PaymentKind
from ..service import App
from ..teams import Team, parse_invite_payload
from .keyboards import menu_keyboard
from .runtime import Flow, _lang, router

TEAM_PRICE_FACTOR = 3  # командный PRO дороже личного: лимит общий на всех


def team_text(app: App, user_id: int) -> str:
    teams = app.teams.teams_of(user_id)
    active = app.teams.active_team(user_id)
    lines = ["👥 Команды\n"]
    if active is None:
        lines.append("Рабочее пространство: личное — карусели идут под твоим брендом.")
    else:
        lines.append(f"Рабочее пространство: команда «{active.name}» — её бренд и лимит.")
    if not teams:
        lines.append(
            "\nКоманд пока нет. Команда — это общий бренд, общий дневной лимит "
            "и один счёт PRO на всех участников."
        )
        return "\n".join(lines)
    lines.append("")
    for team in teams:
        mark = "✅ " if active is not None and team.team_id == active.team_id else ""
        pro = (
            f"PRO до {team.pro_until:%d.%m.%Y}"
            if team.pro_until and app.teams.is_pro(team.team_id)
            else "нет PRO"
        )
        usage = app.teams.peek_usage(team.team_id)
        role = app.teams.role_of(team.team_id, user_id)
        role_text = "владелец" if role == "owner" else "участник"
        lines.append(
            f"{mark}«{team.name}» — {role_text}, {len(app.teams.members(team.team_id))} чел., "
            f"{pro}, сегодня {usage.used}/{usage.limit}"
        )
    return "\n".join(lines)


def team_keyboard(app: App, user_id: int) -> InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    teams = app.teams.teams_of(user_id)
    active = app.teams.active_team(user_id)
    for team in teams:
        mark = "✅ " if active is not None and team.team_id == active.team_id else ""
        builder.button(text=f"{mark}{team.name}", callback_data=f"teamsw:{team.team_id}")
    if teams and active is not None:
        builder.button(text="👤 Личное пространство", callback_data="teamsw:0")
    builder.button(text="➕ Создать команду", callback_data="team:new")
    if active is not None:
        builder.button(text="🔗 Пригласить", callback_data="team:invite")
        builder.button(text="💎 PRO команды", callback_data="team:pro")
        if app.teams.role_of(active.team_id, user_id) == "owner":
            builder.button(text="⚙️ Лимит", callback_data="team:limit")
        builder.button(text="🚪 Выйти из команды", callback_data="team:leave")
    builder.button(text="⬅️ Меню", callback_data="menu:home")
    builder.adjust(1)
    return builder


async def _show_team(message: Message, app: App, user_id: int) -> None:
    await message.answer(
        team_text(app, user_id), reply_markup=team_keyboard(app, user_id).as_markup()
    )


@router.message(Command("team"))
async def on_team(message: Message, app: App) -> None:
    await _show_team(message, app, message.from_user.id)


@router.callback_query(F.data == "menu:team")
async def on_team_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await _show_team(callback.message, app, callback.from_user.id)


@router.callback_query(F.data == "team:new")
async def on_team_new(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await callback.answer()
    await state.set_state(Flow.team_name)
    await callback.message.answer(t(_lang(app, callback.from_user), "team.ask_name"))


@router.message(Flow.team_name, F.text)
async def on_team_name(message: Message, app: App, state: FSMContext) -> None:
    try:
        team_id = app.teams.create(message.from_user.id, message.text or "")
    except ValueError as exc:
        await message.answer(t(_lang(app, message.from_user), "team.bad_name", exc=exc))
        return
    app.teams.set_active(message.from_user.id, team_id)
    await state.clear()
    await message.answer(
        t(_lang(app, message.from_user), "team.created", name=app.teams.get(team_id).name)
    )
    await _show_team(message, app, message.from_user.id)


@router.callback_query(F.data.startswith("teamsw:"))
async def on_team_switch(callback: CallbackQuery, app: App) -> None:
    team_id = int(callback.data.removeprefix("teamsw:"))
    try:
        app.teams.set_active(callback.from_user.id, team_id or None)
    except ValueError:
        await callback.answer(
            t(_lang(app, callback.from_user), "team.not_member"), show_alert=True
        )
        return
    await callback.answer()
    await _show_team(callback.message, app, callback.from_user.id)


@router.callback_query(F.data == "team:invite")
async def on_team_invite(callback: CallbackQuery, app: App) -> None:
    team = app.teams.active_team(callback.from_user.id)
    if team is None:
        await callback.answer(t(_lang(app, callback.from_user), "team.no_active"), show_alert=True)
        return
    token = app.teams.invite_token(team.team_id)
    link = f"https://t.me/{app.settings.bot_username}?start=team_{token}"
    await callback.answer()
    await callback.message.answer(
        t(_lang(app, callback.from_user), "team.invite_link", name=team.name, link=link)
    )


@router.callback_query(F.data == "team:limit")
async def on_team_limit(callback: CallbackQuery, app: App) -> None:
    team = app.teams.active_team(callback.from_user.id)
    if team is None or app.teams.role_of(team.team_id, callback.from_user.id) != "owner":
        await callback.answer(t(_lang(app, callback.from_user), "team.owner_only"), show_alert=True)
        return
    presets = (50, 100, 200, 500)
    try:
        index = presets.index(team.day_limit)
    except ValueError:
        index = 0
    new_limit = presets[(index + 1) % len(presets)]
    app.teams.set_limit(team.team_id, new_limit)
    await callback.answer(t(_lang(app, callback.from_user), "team.limit_set", limit=new_limit))
    await _show_team(callback.message, app, callback.from_user.id)


@router.callback_query(F.data == "team:leave")
async def on_team_leave(callback: CallbackQuery, app: App) -> None:
    team = app.teams.active_team(callback.from_user.id)
    if team is None:
        await callback.answer(t(_lang(app, callback.from_user), "team.no_active"), show_alert=True)
        return
    try:
        app.teams.leave(team.team_id, callback.from_user.id)
    except ValueError as exc:
        await callback.answer(str(exc), show_alert=True)
        return
    await callback.answer(t(_lang(app, callback.from_user), "team.left"))
    await _show_team(callback.message, app, callback.from_user.id)


@router.callback_query(F.data == "team:pro")
async def on_team_pro(callback: CallbackQuery, app: App, bot: Bot) -> None:
    team = app.teams.active_team(callback.from_user.id)
    if team is None:
        await callback.answer(t(_lang(app, callback.from_user), "team.no_active"), show_alert=True)
        return
    settings = app.settings
    price = settings.pro_stars * TEAM_PRICE_FACTOR
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"PRO команды «{team.name}» на {settings.pro_days} дней",
        description=(
            "Один счёт на всех участников: общий дневной лимит команды, "
            "без подписи на карточках."
        ),
        payload=team_payload(callback.from_user.id, team.team_id, settings.pro_days),
        provider_token="",
        currency=STARS,
        prices=[LabeledPrice(label=f"PRO команды {settings.pro_days} дней", amount=price)],
        start_parameter=str(PaymentKind.TPRO),
    )
    await callback.answer(t(_lang(app, callback.from_user), "bot.scht_v_chate"))


async def settle_team_payment(
    message: Message, app: App, parsed: tuple[int, int, int]
) -> None:
    """Счёт на команду (R6.6): оплата участника продлевает PRO всей команды."""
    _user_id, team_id, days = parsed
    payment = message.successful_payment
    lang = _lang(app, message.from_user)
    team = app.teams.get(team_id)
    if team is None or app.teams.role_of(team_id, message.from_user.id) is None:
        await message.answer(t(lang, "team.not_member"), reply_markup=menu_keyboard(app))
        return
    fresh = app.payments.record(
        payment.telegram_payment_charge_id, message.from_user.id, payment.total_amount, days
    )
    until = team.pro_until
    if fresh:
        until = app.teams.extend_pro(team_id, days)
        app.quota.lock_price(message.from_user.id, payment.total_amount)
    await message.answer(
        t(lang, "team.pro_paid", name=team.name, days=days, until=until),
        reply_markup=menu_keyboard(app),
    )


async def join_team_by_payload(message: Message, app: App, arg: str) -> bool:
    """`/start team_<token>`: вход в команду. True — payload был командным."""
    token = parse_invite_payload(arg)
    if token is None:
        return False
    lang = _lang(app, message.from_user)
    team_id = app.teams.join(token, message.from_user.id)
    if team_id is None:
        await message.answer(
            t(lang, "team.invite_dead"), reply_markup=menu_keyboard(app)
        )
        return True
    app.teams.set_active(message.from_user.id, team_id)
    team: Team = app.teams.get(team_id)
    await message.answer(
        t(lang, "team.joined", name=team.name),
        reply_markup=menu_keyboard(app),
    )
    return True
