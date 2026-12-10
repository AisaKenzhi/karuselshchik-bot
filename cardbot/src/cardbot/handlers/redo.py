"""Повторная генерация и точечная правка карточки."""

from __future__ import annotations

import asyncio
import json
from dataclasses import replace
from pathlib import Path

from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    Message,
)

from ..ab import cta_text, cta_variant
from ..cards.formats import DEFAULT_FORMAT
from ..cards.render import render_slide
from ..cards.themes import THEMES
from ..i18n import t
from ..plans import Plan
from ..service import (
    App,
)
from ..textsplit import (
    Deck,
    custom_title,
    deck_from_dict,
    deck_to_dict,
)
from ..workspace import brand_owner
from .carouselops import _cover_path
from .helpers import _remembered_id
from .keyboards import after_carousel_keyboard, menu_keyboard
from .runtime import Flow, _lang, log, router


@router.callback_query(F.data == "again")
async def on_again(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    await state.set_state(Flow.text)
    await state.update_data(text=None, cues=None, format=DEFAULT_FORMAT)
    await callback.answer()
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.prishli_novuyu_zametku"),
        reply_markup=menu_keyboard(app, callback.from_user.id),
    )


@router.callback_query(F.data == "redo")
async def on_redo(callback: CallbackQuery, app: App, state: FSMContext) -> None:
    """R2.9: переделать одну карточку, не трогая остальные."""
    user_id = callback.from_user.id
    items = app.library.recent(user_id, limit=1)
    if not items:
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.net_karuseli_dlya"),
            show_alert=True,
        )
        return
    item = items[0]
    layout = Path(item.dir) / "deck.json" if item.dir else None
    if layout is None or not layout.exists():
        await callback.answer(
            t(_lang(app, callback.from_user), "bot.eta_karusel_sohranena"), show_alert=True
        )
        return
    total = len(item.file_ids)
    await state.set_state(Flow.redo)
    await state.update_data(redo_item=item.id, redo_total=total, redo_index=None)
    await callback.answer()
    await callback.message.answer(
        t(_lang(app, callback.from_user), "bot.kakuyu_kartochku_peredelat", total=total)
    )


@router.message(Flow.redo, F.text)
async def on_redo_text(message: Message, app: App, state: FSMContext) -> None:
    data = await state.get_data()
    text = (message.text or "").strip()
    total = int(data.get("redo_total") or 0)
    index = data.get("redo_index")
    if index is None:
        if not text.isdigit() or not 1 <= int(text) <= total:
            await message.answer(
                t(_lang(app, message.from_user), "bot.nuzhen_nomer_ot", total=total),
            )
            return
        await state.update_data(redo_index=int(text))
        await message.answer(
            t(_lang(app, message.from_user), "bot.prishli_novyy_tekst", text=text)
        )
        return
    try:
        await _redo_card(message, app, data, int(index), text)
    finally:
        await state.clear()


async def _redo_card(message: Message, app: App, data: dict, position: int, text: str) -> None:
    user_id = message.from_user.id
    item = app.library.get(int(data.get("redo_item") or 0), user_id)
    if item is None or not item.dir:
        await message.answer(t(_lang(app, message.from_user), "bot.karusel_uzhe_nedostupna"))
        return
    folder = Path(item.dir)
    layout_path = folder / "deck.json"
    if not layout_path.exists():
        await message.answer(t(_lang(app, message.from_user), "bot.ne_nashl_raskladku"))
        return
    layout = json.loads(layout_path.read_text(encoding="utf-8"))
    deck = deck_from_dict(layout)
    if not 1 <= position <= len(deck.slides):
        await message.answer(t(_lang(app, message.from_user), "bot.takoy_kartochki_v"))
        return

    slides = list(deck.slides)
    old = slides[position - 1]
    if old.kind == "cover":
        new_title, truncated = custom_title(text)
        if not new_title:
            await message.answer(t(_lang(app, message.from_user), "bot.pustoy_zagolovok_prishli2"))
            return
        if truncated:
            await message.answer(t(_lang(app, message.from_user), "bot.zagolovok_dlinnee_802"))
        slides[position - 1] = replace(old, title=new_title)
    else:
        body = " ".join(text.split())
        if not body:
            await message.answer(t(_lang(app, message.from_user), "bot.pustoy_tekst_prishli2"))
            return
        slides[position - 1] = replace(old, body=body, bullets=())
    updated = Deck(tuple(slides), deck.title if deck.title else slides[0].title)

    theme = item.theme
    size = tuple(layout.get("size") or (1080, 1350))
    try:
        path = await asyncio.to_thread(
            render_slide,
            updated,
            folder,
            position,
            theme=theme,
            handle=app.handle,
            size=size,
            with_watermark=app.quota.plan(user_id) != Plan.PRO,
            cta=cta_text(cta_variant(user_id), THEMES[theme].cta),
            body_size=layout.get("body_size"),
            accent=app.brand.accent_text_for(*brand_owner(app.teams, user_id)),
            logo=app.brand.logo_for(*brand_owner(app.teams, user_id)),
            background=_cover_path(data),
        )
    except (OSError, ValueError) as exc:
        log.warning("redo failed: %s", exc)
        await message.answer(t(_lang(app, message.from_user), "bot.ne_poluchilos_pererisovat"))
        return

    if app.settings.send_as_documents:
        sent = await message.answer_document(FSInputFile(path))
    else:
        sent = await message.answer_photo(FSInputFile(path))
    file_id = _remembered_id(sent)
    if file_id:
        app.library.replace_file_id(item.id, user_id, position - 1, file_id)

    new_layout = deck_to_dict(updated)
    new_layout["size"] = list(size)
    new_layout["body_size"] = layout.get("body_size")
    layout_path.write_text(
        json.dumps(new_layout, ensure_ascii=False), encoding="utf-8"
    )
    await message.answer(
        t(_lang(app, message.from_user), "bot.kartochka_peredelana_ostalnye", position=position),
        reply_markup=after_carousel_keyboard(app),
    )
