"""Общее состояние Telegram-роутера, FSM и пользовательские фильтры."""

from __future__ import annotations

import logging

from aiogram import BaseMiddleware, Router
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
)

from ..db import DatabaseError
from ..i18n import detect, t
from ..prefs import Prefs
from ..service import (
    App,
)

router = Router()


log = logging.getLogger(__name__)


MAX_SOURCE_CHARS = 8000


class TouchUsers(BaseMiddleware):
    """Запоминает id, ник и первый день и не пускает забаненных."""

    async def __call__(self, handler, event, data):
        app = data.get("app")
        user = getattr(event, "from_user", None)
        if app is not None and user is not None and not user.is_bot:
            if app.quota.is_banned(user.id) and user.id not in app.settings.admins:
                if isinstance(event, Message):
                    await event.answer(t(_lang(app, event.from_user), "bot.dostup_k_botu"))
                else:
                    await event.answer(
                        t(_lang(app, event.from_user), "bot.dostup_k_botu"),
                        show_alert=True,
                    )
                return None
            try:
                app.quota.touch(user.id, user.username)
            except DatabaseError:
                log.debug("не удалось записать пользователя %s", user.id, exc_info=True)
        return await handler(event, data)


router.message.outer_middleware(TouchUsers())
router.callback_query.outer_middleware(TouchUsers())


class Flow(StatesGroup):
    text = State()
    theme = State()
    title = State()
    video = State()
    admin_input = State()
    broadcast_add = State()
    redo = State()
    brand_accent = State()
    brand_logo = State()
    team_name = State()
    kit_name = State()


GROUP_TYPES = frozenset({"group", "supergroup"})


def _chat_type(message) -> str:
    chat = getattr(message, "chat", None)
    return (getattr(chat, "type", None) or "private")


def in_group(message) -> bool:
    return _chat_type(message) in GROUP_TYPES


def quota_key(message) -> int:
    """В группе лимит общий на чат, в личке — на человека."""
    if in_group(message):
        return message.chat.id
    return message.from_user.id


def addressed_to_bot(message, bot_username: str) -> bool:
    """В группе бот отзывается только на @упоминание или ответ на своё сообщение."""
    if not in_group(message):
        return True
    handle = bot_username.lstrip("@").lower()
    if "@" + handle in (message.text or message.caption or "").lower():
        return True
    reply = getattr(message, "reply_to_message", None)
    author = getattr(reply, "from_user", None) if reply is not None else None
    username = (getattr(author, "username", "") or "").lower()
    return bool(username) and username == handle


def _lang(app: App, user) -> str:
    """Язык пользователя: сохранённый выбор, иначе язык профиля Telegram."""
    languages = getattr(app, "languages", None)
    if languages is not None:
        saved = languages.get(user.id)
        if saved:
            return saved
    return detect(getattr(user, "language_code", None))


def _circle_audio_args(app: App, user_id: int) -> dict:
    """Музыка/тишина для кружка по настройке пользователя (R5.3)."""
    from ..circle.music import ensure_music_loop

    mode = Prefs(app.settings.db_path).music(user_id)
    if mode == "mute":
        return {"mute": True}
    if mode == "on":
        return {"music": ensure_music_loop(app.settings.data_dir / "cache")}
    return {}


def _blocked_check(app: App):
    from ..moderation import Moderation

    mod = Moderation(app.settings.db_path)
    return mod.is_blocked
