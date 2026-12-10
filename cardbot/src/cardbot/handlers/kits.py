"""R6.6: экран бренд-китов — несколько брендов со своими шаблонами и форматами."""

from __future__ import annotations

from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ..brand import BrandKit
from ..cards.formats import CARD_FORMATS
from ..cards.themes import THEMES
from ..i18n import t
from ..service import App
from ..workspace import brand_owner
from .runtime import Flow, _lang, router


def editable_owner(app: App, user_id: int) -> tuple[str, int] | None:
    """Чьи киты редактирует пользователь прямо сейчас.

    Личное пространство — свои киты; пространство команды — киты команды,
    но редактирует их только владелец команды (None — редактирование закрыто).
    """
    kind, owner_id = brand_owner(app.teams, user_id)
    if kind == "team" and app.teams.role_of(owner_id, user_id) != "owner":
        return None
    return (kind, owner_id)


def ensure_active_kit(app: App, owner_kind: str, owner_id: int) -> BrandKit:
    """Активный кит владельца; если ни одного нет — создаётся «Основной»."""
    kit = app.brand.active_kit(owner_kind, owner_id)
    if kit is not None:
        return kit
    kits = app.brand.kits(owner_kind, owner_id)
    if kits:
        app.brand.set_active_kit(owner_kind, owner_id, kits[0].kit_id)
        return kits[0]
    kit_id = app.brand.create_kit(owner_kind, owner_id, "Основной")
    return app.brand.kit(kit_id)


def _fmt_label(fmt: str | None) -> str:
    if fmt is None:
        return "—"
    return CARD_FORMATS.get(fmt, (fmt, (0, 0)))[0]


def kits_text(app: App, user_id: int) -> str:
    owner = editable_owner(app, user_id)
    if owner is None:
        return (
            "🗂 Бренд-киты\n\nТы работаешь в пространстве команды — "
            "её бренды редактирует владелец команды."
        )
    kind, owner_id = owner
    kits = app.brand.kits(kind, owner_id)
    scope = "команды" if kind == "team" else "личные"
    lines = [f"🗂 Бренд-киты ({scope})\n"]
    if not kits:
        lines.append(
            "Китов пока нет. Кит — это именованный бренд: акцент, логотип, "
            "свой шаблон и формат. Активный кит применяется к новым каруселям."
        )
        return "\n".join(lines)
    for kit in kits:
        mark = "✅ " if kit.active else ""
        template = THEMES[kit.template].label if kit.template in THEMES else "любой"
        lines.append(
            f"{mark}«{kit.name}» — шаблон: {template}, формат: {_fmt_label(kit.fmt)}"
        )
    lines.append("\nКнопки: ✅ — сделать активным, 🎨 — шаблон, 📐 — формат, 🗑 — удалить.")
    return "\n".join(lines)


def kits_keyboard(app: App, user_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    owner = editable_owner(app, user_id)
    if owner is not None:
        kind, owner_id = owner
        for kit in app.brand.kits(kind, owner_id):
            mark = "✅ " if kit.active else ""
            builder.button(text=f"{mark}{kit.name}", callback_data=f"kitact:{kit.kit_id}")
            builder.button(text="🎨", callback_data=f"kittpl:{kit.kit_id}")
            builder.button(text="📐", callback_data=f"kitfmt:{kit.kit_id}")
            builder.button(text="🗑", callback_data=f"kitdel:{kit.kit_id}")
        builder.button(text="➕ Новый кит", callback_data="kit:new")
    builder.button(text="⬅️ Бренд", callback_data="menu:brand")
    sizes = [4] * (len(app.brand.kits(*owner)) if owner else 0) + [1, 1]
    builder.adjust(*sizes)
    return builder.as_markup()


async def _show_kits(message: Message, app: App, user_id: int) -> None:
    await message.answer(kits_text(app, user_id), reply_markup=kits_keyboard(app, user_id))


@router.callback_query(F.data == "menu:kits")
async def on_kits_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await _show_kits(callback.message, app, callback.from_user.id)


def _own_kit(app: App, user_id: int, kit_id: int) -> BrandKit | None:
    """Кит, если он принадлежит пространству, которое пользователь редактирует."""
    owner = editable_owner(app, user_id)
    kit = app.brand.kit(kit_id)
    if owner is None or kit is None:
        return None
    if (kit.owner_kind, kit.owner_id) != owner:
        return None
    return kit


@router.callback_query(F.data.startswith("kitact:"))
async def on_kit_activate(callback: CallbackQuery, app: App) -> None:
    kit = _own_kit(app, callback.from_user.id, int(callback.data.removeprefix("kitact:")))
    if kit is None:
        await callback.answer(t(_lang(app, callback.from_user), "kit.not_found"), show_alert=True)
        return
    owner = editable_owner(app, callback.from_user.id)
    app.brand.set_active_kit(owner[0], owner[1], kit.kit_id)
    await callback.answer(t(_lang(app, callback.from_user), "kit.active_now", name=kit.name))
    await _show_kits(callback.message, app, callback.from_user.id)


@router.callback_query(F.data.startswith("kitdel:"))
async def on_kit_delete(callback: CallbackQuery, app: App) -> None:
    kit = _own_kit(app, callback.from_user.id, int(callback.data.removeprefix("kitdel:")))
    if kit is None:
        await callback.answer(t(_lang(app, callback.from_user), "kit.not_found"), show_alert=True)
        return
    app.brand.delete_kit(kit.kit_id)
    await callback.answer(t(_lang(app, callback.from_user), "kit.deleted", name=kit.name))
    await _show_kits(callback.message, app, callback.from_user.id)


def _cycle(current: str | None, options: list[str]) -> str | None:
    """Следующее значение по кругу; после последнего — None (не задано)."""
    chain: list[str | None] = [None, *options]
    try:
        index = chain.index(current)
    except ValueError:
        index = 0
    return chain[(index + 1) % len(chain)]


@router.callback_query(F.data.startswith("kittpl:"))
async def on_kit_template(callback: CallbackQuery, app: App) -> None:
    kit = _own_kit(app, callback.from_user.id, int(callback.data.removeprefix("kittpl:")))
    if kit is None:
        await callback.answer(t(_lang(app, callback.from_user), "kit.not_found"), show_alert=True)
        return
    nxt = _cycle(kit.template, list(THEMES))
    app.brand.set_kit_template(kit.kit_id, nxt)
    label = THEMES[nxt].label if nxt in THEMES else "любой"
    await callback.answer(f"🎨 {label}")
    await _show_kits(callback.message, app, callback.from_user.id)


@router.callback_query(F.data.startswith("kitfmt:"))
async def on_kit_format(callback: CallbackQuery, app: App) -> None:
    kit = _own_kit(app, callback.from_user.id, int(callback.data.removeprefix("kitfmt:")))
    if kit is None:
        await callback.answer(t(_lang(app, callback.from_user), "kit.not_found"), show_alert=True)
        return
    nxt = _cycle(kit.fmt, list(CARD_FORMATS))
    app.brand.set_kit_format(kit.kit_id, nxt)
    await callback.answer(f"📐 {_fmt_label(nxt)}")
    await _show_kits(callback.message, app, callback.from_user.id)


@router.callback_query(F.data == "kit:new")
async def on_kit_new(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    if editable_owner(app, callback.from_user.id) is None:
        await callback.answer(t(_lang(app, callback.from_user), "kit.not_found"), show_alert=True)
        return
    await callback.answer()
    await state.set_state(Flow.kit_name)
    await callback.message.answer(t(_lang(app, callback.from_user), "kit.ask_name"))


@router.message(Flow.kit_name, F.text)
async def on_kit_name(message: Message, app: App, state: FSMContext) -> None:
    owner = editable_owner(app, message.from_user.id)
    if owner is None:
        await state.clear()
        return
    try:
        app.brand.create_kit(owner[0], owner[1], message.text or "")
    except ValueError as exc:
        await message.answer(t(_lang(app, message.from_user), "team.bad_name", exc=exc))
        return
    await state.clear()
    await message.answer(t(_lang(app, message.from_user), "kit.created"))
    await _show_kits(message, app, message.from_user.id)
