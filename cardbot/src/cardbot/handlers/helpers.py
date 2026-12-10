"""Общие помощники хендлеров: медиа, история, квоты и подписка."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from aiogram import Bot
from aiogram.types import (
    FSInputFile,
    InlineKeyboardButton,
    InputMediaDocument,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ..i18n import t
from ..limits import Overloaded
from ..metrics import (
    QUOTA_REFUSED,
)
from ..plans import Plan
from ..service import (
    App,
    carousel_pdf,
)
from ..subscription import is_subscribed
from .keyboards import menu_keyboard
from .runtime import _lang

DOC_PREFIX = "doc:"


def _media_for(paths: tuple[Path, ...], *, as_documents: bool) -> list:
    """Без флага — фото (Telegram пережимает), с флагом — документы без пережима."""
    if as_documents:
        return [InputMediaDocument(media=FSInputFile(path)) for path in paths]
    return [InputMediaPhoto(media=FSInputFile(path)) for path in paths]


def _remembered_id(message) -> str:
    document = getattr(message, "document", None)
    if document is not None:
        return f"{DOC_PREFIX}{document.file_id}"
    return message.photo[-1].file_id


def _zip_item(item) -> Path | None:
    """Собирает ZIP из сохранённых png карусели; None — файлов уже нет."""
    if not item.dir:
        return None
    folder = Path(item.dir)
    pngs = sorted(folder.glob("*.png"))
    if not pngs:
        return None
    archive = folder.parent / f"{folder.name}.zip"
    pdf = folder.parent / f"{folder.name}.pdf"
    try:
        carousel_pdf(tuple(pngs), pdf)
    except (OSError, ValueError):
        pdf = None
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        for png in pngs:
            bundle.write(png, arcname=png.name)
        if pdf is not None and pdf.exists():
            bundle.write(pdf, arcname=f"{folder.name}.pdf")
    return archive


def _purge_history(app: App, user_id: int, keep: int = 20) -> None:
    """Оставляет последние keep каруселей, остальные убирает с диска."""
    for item in app.library.older_than(user_id, keep):
        if item.dir:
            folder = Path(item.dir)
            shutil.rmtree(folder, ignore_errors=True)
            archive = folder.parent / f"{folder.name}.zip"
            archive.unlink(missing_ok=True)
        app.library.remove(item.id)


def _quota_line(quota, until=None, lang: str = "ru") -> str:
    if quota.plan == Plan.PRO:
        tail = f" до {until:%d.%m.%Y}" if until else ""
        return t(lang, "quota.pro", until=tail, used=quota.used, limit=quota.limit)
    return t(lang, "quota.free", remaining=quota.remaining, limit=quota.limit)


async def _refuse_quota(message: Message, quota, app: App) -> None:
    lang = _lang(app, message.from_user)
    app.metrics.bump(QUOTA_REFUSED)
    await message.answer(
        t(lang, "refusal", limit=quota.limit),
        reply_markup=menu_keyboard(app, message.from_user.id, lang),
    )


def _subscription_line(app: App, lang: str = "ru") -> str:
    channel = app.settings.required_channel
    if not channel:
        return t(lang, "sub.none")
    return t(lang, "sub.line", url=f"https://t.me/{channel}")


def _oversized(media, settings) -> bool:
    """Больше ли файл лимита MAX_UPLOAD_MB — решаем до скачивания."""
    size = getattr(media, "file_size", 0) or 0
    return size > settings.max_upload_mb * 1024 * 1024


def _queue_hint(exc: Overloaded) -> str:
    return f" Сейчас ждут: {exc.waiting}." if exc.waiting else ""


async def _require_subscription(
    message: Message, app: App, bot: Bot, user=None
) -> bool:
    """True — можно генерировать; False — уже объяснил, куда подписаться."""
    channel = app.settings.required_channel
    user = user or message.from_user
    user_id = user.id
    if not channel or app.quota.plan(user_id) == Plan.PRO:
        return True
    if await is_subscribed(bot, channel, user_id) is not False:
        return True
    lang = _lang(app, user)
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "sub.button"), url=f"https://t.me/{channel}")
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "sub.check_button"), callback_data="sub:check")
    )
    await message.answer(
        t(lang, "sub.need", url=f"https://t.me/{channel}"),
        reply_markup=builder.as_markup(),
    )
    return False
