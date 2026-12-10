"""Построение админ-экранов и команды списков."""

from __future__ import annotations

from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from .. import admin
from ..flags import KNOWN
from ..i18n import t
from ..plans import Plan
from ..service import (
    App,
)
from .runtime import _lang, router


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
