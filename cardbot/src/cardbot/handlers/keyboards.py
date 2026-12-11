"""Клавиатуры сценариев бота."""

from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .. import admin
from ..cards.formats import CARD_FORMATS, DEFAULT_FORMAT
from ..cards.themes import THEMES
from ..i18n import LANGUAGES, t
from ..payments import price_for
from ..service import (
    App,
)


def menu_keyboard(
    app: App, user_id: int | None = None, lang: str | None = None
) -> InlineKeyboardMarkup:
    selected = lang or "ru"
    builder = InlineKeyboardBuilder()
    builder.button(text=t(selected, "menu.carousel"), callback_data="menu:carousel")
    builder.button(text=t(selected, "menu.circle"), callback_data="menu:circle")
    builder.button(text=t(selected, "menu.styles"), callback_data="menu:styles")
    builder.button(text=t(selected, "menu.pro"), callback_data="menu:pro")
    builder.button(text=t(selected, "menu.ref"), callback_data="menu:ref")
    builder.button(text=t(selected, "menu.lang"), callback_data="menu:lang")
    builder.button(text=t(selected, "menu.brand"), callback_data="menu:brand")
    builder.button(text=t(selected, "menu.team"), callback_data="menu:team")
    if user_id is not None and admin.is_admin(app, user_id):
        builder.button(
            text=t(selected, "menu.admin"), callback_data="adm:overview"
        )
    builder.adjust(1)
    return builder.as_markup()


def lang_keyboard(current: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code, name in LANGUAGES.items():
        mark = "✅ " if code == current else ""
        builder.button(text=f"{mark}{name}", callback_data=f"lang:{code}")
    builder.adjust(1)
    return builder.as_markup()


def themes_keyboard(fmt: str = DEFAULT_FORMAT, pinned: str | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, theme in THEMES.items():
        mark = "⭐ " if pinned is not None and key == pinned else ""
        builder.button(text=f"{mark}{theme.label}", callback_data=f"theme:{key}")
    rows = [3] * (len(THEMES) // 3)
    if len(THEMES) % 3:
        rows.append(len(THEMES) % 3)
    for key, (label, _size) in CARD_FORMATS.items():
        mark = "✅ " if key == fmt else ""
        builder.button(text=f"{mark}{label}", callback_data=f"fmt:{key}")
    builder.button(text="✖️ Отмена", callback_data="menu:cancel")
    builder.adjust(*rows, len(CARD_FORMATS), 1)
    return builder.as_markup()


def title_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Этот", callback_data="title:take")
    builder.button(text="🔁 Другой", callback_data="title:next")
    builder.button(text="✏️ Свой", callback_data="title:own")
    builder.adjust(2, 1)
    return builder.as_markup()


def title_prompt(variants: list[str], index: int) -> str:
    """Текст экрана выбора заголовка: варианты пронумерованы, текущий помечен."""
    lines = ["Заголовок первой карточки:"]
    for number, variant in enumerate(variants, start=1):
        mark = "▶ " if number - 1 == index else "   "
        lines.append(f"{mark}{number}. {variant}")
    lines.append("")
    lines.append("«Этот» — взять его, «Другой» — следующий вариант, «Свой» — прислать свой.")
    return "\n".join(lines)


def frames_keyboard(*, with_again: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Кольцо", callback_data="frame:ring")
    builder.button(text="Неон", callback_data="frame:neon")
    builder.button(text="Стикер", callback_data="frame:sticker")
    builder.button(text="Без рамки", callback_data="frame:none")
    builder.button(text="🏠 Меню", callback_data="menu:home")
    if with_again:
        builder.button(text="🆕 Ещё одну", callback_data="again")
        builder.adjust(4, 1, 1)
    else:
        builder.adjust(4, 1)
    return builder.as_markup()


def after_carousel_keyboard(app: App, item_id: int | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🆕 Ещё одну", callback_data="again")
    builder.button(text="🔁 Другая тема", callback_data="menu:carousel")
    builder.button(text="✏️ Переделать карточку", callback_data="redo")
    builder.button(text="🎬 Сделать кружок", callback_data="menu:circle")
    if item_id is not None:
        builder.button(text="🎞 Видео-карусель", callback_data=f"video:{item_id}")
        builder.button(text="📢 В витрину", callback_data=f"showcase:offer:{item_id}")
    builder.row(
        InlineKeyboardButton(
            text="📤 В инлайн-режиме",
            url=f"https://t.me/{app.settings.bot_username}?start=inline",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🤝 Сделать так же",
            url=f"https://t.me/{app.settings.bot_username}?start=make",
        )
    )
    builder.adjust(2, 1, 1)
    return builder.as_markup()


def pro_keyboard(app: App, user_id: int | None = None) -> InlineKeyboardMarkup:
    settings = app.settings
    builder = InlineKeyboardBuilder()
    if user_id is None or app.flags.enabled("stars", user_id):
        price = price_for(settings, app.quota, user_id) if user_id else settings.pro_stars
        builder.button(
            text=f"⭐ PRO на {settings.pro_days} дней — {price} звёзд",
            callback_data="pro:buy",
        )
        builder.button(
            text=f"🎟 Пакет {settings.pack_size} генераций — {settings.pack_stars} звёзд",
            callback_data="pro:pack",
        )
    if user_id is not None and app.quota.trial_available(user_id):
        builder.button(
            text=f"🎁 {settings.trial_days} дня PRO бесплатно",
            callback_data="pro:trial",
        )
    builder.button(text="🏠 Меню", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def history_keyboard(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for number, item in enumerate(items, 1):
        title = item.title[:24] + ("…" if len(item.title) > 24 else "")
        builder.button(
            text=f"📤 {number}. {title}", callback_data=f"hist:s:{item.id}"
        )
        builder.button(text="🗜 ZIP", callback_data=f"hist:z:{item.id}")
    builder.adjust(2)
    return builder.as_markup()


def search_keyboard(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for number, item in enumerate(items, 1):
        title = item.title[:24] + ("…" if len(item.title) > 24 else "")
        builder.button(
            text=f"📤 {number}. {title}", callback_data=f"hist:s:{item.id}"
        )
        builder.button(text="🗑", callback_data=f"deli:{item.id}")
    builder.adjust(2)
    return builder.as_markup()
