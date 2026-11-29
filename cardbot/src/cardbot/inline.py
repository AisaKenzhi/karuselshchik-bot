"""Инлайн-режим: бот отдаёт готовые карусели прямо в чужом чате.

Результаты строятся на cached file_id (Telegram не отдаёт локальные файлы инлайну),
плюс карточка-приглашение, которая и есть петля роста.
"""

from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResult,
    InlineQueryResultArticle,
    InlineQueryResultCachedPhoto,
    InputTextMessageContent,
)

from .library import LibraryItem

MAX_RESULTS = 20
MAX_TEXT_CARDS = 5


def _start_url(bot_username: str, payload: str = "carousel") -> str:
    slug = bot_username.lstrip("@")
    return f"https://t.me/{slug}?start={payload}"


def build_text_results(
    file_ids: list[str],
    *,
    bot_username: str,
    title: str,
    total: int,
    limit: int = MAX_TEXT_CARDS,
) -> list[InlineQueryResult]:
    """Карточки, отрендеренные из текста прямо в инлайн-запросе."""
    slug = bot_username if bot_username.startswith("@") else f"@{bot_username}"
    results: list[InlineQueryResult] = []
    for number, file_id in enumerate(file_ids[:limit], start=1):
        results.append(
            InlineQueryResultCachedPhoto(
                id=f"text-{number}",
                photo_file_id=file_id,
                title=f"{number}. {title}",
                description=f"Карточка {number} из {total} · 1080×1350",
                caption=(
                    f"{title}\n\n{number}/{total} · сделано в {slug}\n"
                    f"Весь набор и другие шаблоны — в боте: {_start_url(bot_username)}"
                ),
            )
        )
    return results


def build_inline_results(
    items: list[LibraryItem] | tuple[LibraryItem, ...],
    *,
    bot_username: str,
    query: str = "",
) -> list[InlineQueryResult]:
    slug = bot_username if bot_username.startswith("@") else f"@{bot_username}"
    results: list[InlineQueryResult] = []

    results.append(
        InlineQueryResultArticle(
            id="new-carousel",
            title="Сделать карусель из текста",
            description=f"5–7 карточек 1080×1350 за 10 секунд · {slug}",
            input_message_content=InputTextMessageContent(
                message_text=(
                    f"Карусели и кружки с субтитрами — {slug}\n"
                    "Пришли текст — получишь готовые карточки для Threads, Instagram и Telegram."
                )
            ),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Открыть бота", url=_start_url(bot_username)
                        )
                    ]
                ]
            ),
        )
    )

    needle = query.strip().casefold()
    shown = 0
    for item in items:
        if shown >= MAX_RESULTS - 1:
            break
        if needle and needle not in item.title.casefold():
            continue
        if not item.file_ids:
            continue
        total = len(item.file_ids)
        results.append(
            InlineQueryResultCachedPhoto(
                id=f"deck-{item.id}",
                photo_file_id=item.file_ids[0],
                title=item.title or "Карусель",
                description=f"{total} карточек · {item.theme}",
                caption=(
                    f"{item.title}\n\n"
                    f"Карусель {total} карточек · сделано в {slug}"
                ),
            )
        )
        shown += 1
    return results
