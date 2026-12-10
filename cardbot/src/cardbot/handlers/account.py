"""Личные данные, помощь, язык, бренд и шаблоны."""

from __future__ import annotations

import io

from aiogram import F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ..brand import parse_color, usable_themes
from ..cards.previews import preview_paths
from ..cards.themes import THEMES
from ..gdpr import export_json, export_name
from ..i18n import LANGUAGES, normalize, t
from ..service import (
    App,
)
from .keyboards import lang_keyboard, menu_keyboard
from .runtime import Flow, _lang, log, router


@router.message(Command("forget"))
async def on_forget(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    app.forget_user(message.from_user.id)
    await message.answer(
        t(lang, "forget.done"), reply_markup=menu_keyboard(app, lang=lang)
    )


@router.message(Command("privacy"))
async def on_privacy(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(t(lang, "privacy.body"))


@router.message(Command("mydata"))
async def on_mydata(message: Message, app: App) -> None:
    """Отдаёт человеку всё, что о нём хранится, одним JSON-файлом."""
    lang = _lang(app, message.from_user)
    try:
        payload = export_json(app, message.from_user.id).encode("utf-8")
    except Exception:  # noqa: BLE001 — битый файл не должен ронять хендлер
        log.exception("mydata: не удалось собрать выгрузку для %s", message.from_user.id)
        await message.answer(t(lang, "mydata.failed"))
        return
    document = BufferedInputFile(payload, filename=export_name(message.from_user.id))
    await message.answer_document(document, caption=t(lang, "mydata.caption"))


@router.message(Command("help"))
async def on_help(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(
        t(lang, "help.body", bot=app.settings.bot_username),
        reply_markup=menu_keyboard(app, message.from_user.id, lang),
    )


@router.message(Command("styles"))
async def on_styles(message: Message, app: App) -> None:
    await _send_previews(message, app)


@router.callback_query(F.data == "menu:styles")
async def on_styles_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await _send_previews(callback.message, app)


async def _send_previews(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    items = preview_paths()
    if not items:
        await message.answer(t(lang, "styles.empty"))
        return
    await message.answer_media_group(
        [
            InputMediaPhoto(media=FSInputFile(path), caption=THEMES[key].name)
            for key, path in items
        ]
    )
    await message.answer(t(lang, "styles.hint"))


@router.message(Command("lang"))
async def on_lang(message: Message, app: App) -> None:
    lang = _lang(app, message.from_user)
    await message.answer(
        t(lang, "lang.title", current=LANGUAGES[lang]),
        reply_markup=lang_keyboard(lang),
    )


@router.callback_query(F.data == "menu:lang")
async def on_lang_button(callback: CallbackQuery, app: App) -> None:
    lang = _lang(app, callback.from_user)
    await callback.answer()
    await callback.message.answer(
        t(lang, "lang.title", current=LANGUAGES[lang]),
        reply_markup=lang_keyboard(lang),
    )


@router.callback_query(F.data.startswith("lang:"))
async def on_lang_choice(callback: CallbackQuery, app: App) -> None:
    code = callback.data.split(":", 1)[1]
    if app.languages is None:
        await callback.answer()
        return
    chosen = app.languages.set(callback.from_user.id, normalize(code))
    await callback.message.edit_reply_markup(reply_markup=lang_keyboard(chosen))
    await callback.answer(t(chosen, "lang.saved", name=LANGUAGES[chosen]))


def brand_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🎨 Цвет", callback_data="brand:accent")
    builder.button(text="🖼 Логотип", callback_data="brand:logo")
    builder.button(text="🗂 Киты", callback_data="menu:kits")
    builder.button(text="🗑 Убрать", callback_data="brand:clear")
    builder.button(text="⬅️ Меню", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def brand_text(app: App, user_id: int) -> str:
    accent = app.brand.accent_text(user_id)
    logo = app.brand.logo(user_id)
    accent_line = (
        f"Акцент: {accent}, читается на {len(usable_themes(app.brand.accent(user_id)))} "
        f"из {len(THEMES)} шаблонов"
        if accent
        else "Акцент: родной цвет шаблона"
    )
    logo_line = "Логотип: есть, ставится на финальную карточку" if logo else "Логотип: нет"
    return (
        "🏷 Бренд\n\n"
        f"{accent_line}\n{logo_line}\n\n"
        "Акцент заменяет цвет шаблона только там, где он читается на фоне "
        "(контраст 4.5:1), на остальных остаётся родной.\n"
        "Логотип — PNG или фото, не больше 5 МБ; на карточке занимает до 12% ширины."
    )


@router.message(Command("brand"))
async def on_brand(message: Message, app: App) -> None:
    await message.answer(
        brand_text(app, message.from_user.id), reply_markup=brand_keyboard()
    )


@router.callback_query(F.data == "menu:brand")
async def on_brand_button(callback: CallbackQuery, app: App) -> None:
    await callback.answer()
    await callback.message.answer(
        brand_text(app, callback.from_user.id), reply_markup=brand_keyboard()
    )


@router.callback_query(F.data == "brand:accent")
async def on_brand_accent(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await callback.answer()
    await state.set_state(Flow.brand_accent)
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_cvet_v")

    )


@router.message(Flow.brand_accent, F.text)
async def on_brand_color(message: Message, app: App, state: FSMContext) -> None:
    color = parse_color(message.text or "")
    if color is None:
        await message.answer(t(_lang(app, message.from_user), "bot.eto_ne_cvet"))
        return
    themes = usable_themes(color)
    if not themes:
        await message.answer(
            t(_lang(app, message.from_user), "bot.takoy_cvet_slivaetsya")

        )
        return
    from .kits import editable_owner, ensure_active_kit

    owner = editable_owner(app, message.from_user.id)
    if owner is None:
        await state.clear()
        await message.answer(t(_lang(app, message.from_user), "kit.locked"))
        return
    if owner[0] == "team" or app.brand.active_kit("user", message.from_user.id) is not None:
        kit = ensure_active_kit(app, owner[0], owner[1])
        app.brand.set_kit_accent(kit.kit_id, message.text or "")
    else:
        app.brand.set_accent(message.from_user.id, message.text or "")
    await state.clear()
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.gotovo_chitaetsya_na",
            color=color,
            readable=len(themes),
            total=len(THEMES),
        ),
        reply_markup=brand_keyboard(),
    )


@router.callback_query(F.data == "brand:logo")
async def on_brand_logo(callback: CallbackQuery, state: FSMContext, app: App) -> None:
    await callback.answer()
    await state.set_state(Flow.brand_logo)
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_logotip_kartinkoy")

    )


@router.message(Flow.brand_logo, F.photo | F.document)
async def on_brand_logo_file(message: Message, app: App, state: FSMContext) -> None:
    if message.document is not None:
        name = (message.document.file_name or "").lower()
        mime = message.document.mime_type or ""
        if not (mime.startswith("image/") or name.endswith(".png")):
            await message.answer(t(_lang(app, message.from_user), "bot.nuzhna_kartinka_png"))
            return
        if (message.document.file_size or 0) > 5 * 1024 * 1024:
            await message.answer(t(_lang(app, message.from_user), "bot.fayl_bolshe_5"))
            return
        file_id = message.document.file_id
    else:
        file_id = message.photo[-1].file_id
    buffer = io.BytesIO()
    try:
        await message.bot.download(file_id, destination=buffer)
        from .kits import editable_owner, ensure_active_kit

        owner = editable_owner(app, message.from_user.id)
        if owner is None:
            await state.clear()
            await message.answer(t(_lang(app, message.from_user), "kit.locked"))
            return
        if owner[0] == "team" or app.brand.active_kit("user", message.from_user.id) is not None:
            kit = ensure_active_kit(app, owner[0], owner[1])
            app.brand.save_kit_logo(kit.kit_id, buffer.getvalue())
        else:
            app.brand.save_logo(message.from_user.id, buffer.getvalue())
    except ValueError as exc:
        await message.answer(t(_lang(app, message.from_user), "bot.ne_poluchilos_prishli", exc=exc))
        return
    except TelegramBadRequest:
        await message.answer(t(_lang(app, message.from_user), "bot.ne_smog_skachat"))
        return
    await state.clear()
    await message.answer(
        t(_lang(app, message.from_user), "bot.logotip_sohrann_poyavitsya"),
        reply_markup=brand_keyboard(),
    )


@router.message(Flow.brand_logo, F.text)
async def on_brand_logo_text(message: Message, app: App) -> None:
    await message.answer(t(_lang(app, message.from_user), "bot.zhdu_kartinku_ili"))


@router.callback_query(F.data == "brand:clear")
async def on_brand_clear(callback: CallbackQuery, app: App) -> None:
    app.brand.forget(callback.from_user.id)
    await callback.answer(t(_lang(app, callback.from_user), "bot.ubral_cvet_i"))
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.cvet_i_logotip"),
        reply_markup=brand_keyboard(),
    )
