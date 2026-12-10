"""Сборка и отправка готовой карусели."""

from __future__ import annotations

import asyncio
import json
import secrets
import time
from pathlib import Path

from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
)

from ..ab import cta_text, cta_variant, metric_rendered
from ..cards.formats import DEFAULT_FORMAT, get_format, size_label
from ..cards.render import CardRenderer
from ..cards.themes import DEFAULT_THEME, THEMES
from ..i18n import t
from ..limits import Overloaded
from ..metrics import (
    CAROUSEL,
    RENDERED,
    THEME,
)
from ..plans import Plan
from ..service import (
    App,
    BlockedTheme,
    build_carousel,
    cleanup,
)
from ..textsplit import (
    TextTooShort,
    deck_to_dict,
)
from ..workspace import brand_owner
from .helpers import _media_for, _purge_history, _quota_line, _remembered_id
from .keyboards import after_carousel_keyboard, menu_keyboard
from .runtime import _blocked_check, _lang, log


def _cover_path(data: dict) -> Path | None:
    """Фон обложки из данных шага; пропал файл — карусель соберётся без него."""
    raw = data.get("cover")
    if not raw:
        return None
    path = Path(str(raw))
    return path if path.is_file() else None


async def _thank_inviter(message: Message, app: App, user_id: int) -> None:
    """Три активных друга — PRO на месяц пригласившему; сообщаем ему, если получилось."""
    try:
        owner = app.reward_inviter(user_id)
    except Exception as exc:  # noqa: BLE001 - бонус не должен ломать выдачу карусели
        log.warning("invite bonus failed: %s", exc)
        return
    if owner is None:
        return
    try:
        await message.bot.send_message(
            owner,
            "🎉 Три друга, которых ты пригласил, уже делают карусели — "
            "дал тебе PRO на месяц бесплатно. Спасибо!",
        )
    except Exception as exc:  # noqa: BLE001 - пользователь мог заблокировать бота
        log.info("invite bonus message not sent: %s", exc)


async def _render_carousel(
    message: Message,
    app: App,
    state: FSMContext,
    user_id: int,
    data: dict,
    title: str | None,
) -> None:
    text = data.get("text")
    theme = str(data.get("theme") or DEFAULT_THEME)
    fmt = str(data.get("format") or DEFAULT_FORMAT)
    size = get_format(fmt)[1]
    if not text:
        await message.answer(
            t(
                _lang(app, message.from_user),
                "bot.tekst_poteryalsya_prishli"), reply_markup=menu_keyboard(app,
            )
        )
        return
    app.metrics.bump_day(THEME)

    wait = app.guard.check_rate(user_id)
    if wait:
        await message.answer(
            t(_lang(app, message.from_user), "bot.slishkom_chasto_podozhdi2", wait=wait),
        )
        return
    quota = app.quota.peek(user_id)
    out_dir = app.library_dir / str(user_id) / secrets.token_hex(8)
    try:
        async with app.guard.heavy(user_id):
            started = time.perf_counter()
            result = await asyncio.to_thread(
                build_carousel,
                text,
                out_dir=out_dir,
                theme=theme,
                handle=app.handle,
                with_watermark=app.quota.plan(user_id) != Plan.PRO,
                min_chars=app.settings.min_source_chars,
                max_cards=app.settings.max_cards,
                size=size,
                cache_dir=app.settings.data_dir / "cache",
                cta=cta_text(cta_variant(user_id), THEMES[theme].cta),
                title=title,
                accent=app.brand.accent_text_for(*brand_owner(app.teams, user_id)),
                logo=app.brand.logo_for(*brand_owner(app.teams, user_id)),
                background=_cover_path(data),
                blocked_check=_blocked_check(app),
            )
            app.metrics.timing("render", (time.perf_counter() - started) * 1000)
    except Overloaded:
        cleanup(out_dir)
        await message.answer(
            t(_lang(app, message.from_user), "bot.seychas_sobirayu_tvoyu")
        )
        return
    except TimeoutError:
        cleanup(out_dir)
        await message.answer(t(_lang(app, message.from_user), "bot.ne_uspel_sobrat"))
        return
    except BlockedTheme:
        cleanup(out_dir)
        await message.answer(t(_lang(app, message.from_user), "bot.eta_tema_seychas"))
        return
    except TextTooShort as exc:
        await message.answer(
            t(_lang(app, message.from_user), "bot.ne_hvatilo_materiala", exc=exc)
        )
        cleanup(out_dir)
        return

    sent = await message.answer_media_group(
        _media_for(result.paths, as_documents=app.settings.send_as_documents)
    )
    file_ids = tuple(_remembered_id(item) for item in sent)
    if file_ids:
        item_id = app.library.add(
            user_id,
            result.deck.title,
            theme,
            file_ids,
            dir=str(out_dir),
        )
        # Колода рядом с картинками: по ней «Переделать карточку» пересоберёт одну,
        # не задевая остальные. Кегль тела храним, чтобы вёрстка не поехала.
        layout = deck_to_dict(result.deck)
        layout["size"] = list(size)
        layout["body_size"] = CardRenderer(
            THEMES[theme], size=size, handle=app.handle
        ).deck_body_size(result.deck)
        (out_dir / "deck.json").write_text(
            json.dumps(layout, ensure_ascii=False), encoding="utf-8"
        )
        _purge_history(app, user_id)
    app.metrics.bump(CAROUSEL)
    app.metrics.bump_day(RENDERED)
    app.metrics.bump_day(metric_rendered(cta_variant(user_id)))
    await _thank_inviter(message, app, user_id)
    await message.answer(
        t(
            _lang(app, message.from_user),
            "bot.gotovo_kartochek_shablon",
            cards=len(result.paths),
            size_text=size_label(size),
            theme_name=THEMES[theme].name,
            quota_line=_quota_line(quota),
            app=app,
        ),
        reply_markup=after_carousel_keyboard(app, item_id if file_ids else None),
    )
    await state.clear()
