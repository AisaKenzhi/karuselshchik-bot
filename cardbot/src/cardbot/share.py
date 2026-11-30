"""Текст в ссылке-приглашении: t.me/бот?start=text_<base64url>.

Telegram пропускает в start-payload не больше 64 символов, поэтому в ссылку
влезает примерно 45 латинских или 22 кириллических символа. Длиннее — только
сообщением, иначе клиент обрежет payload и ссылка не сработает.
"""

from __future__ import annotations

import base64

MAX_START_PAYLOAD = 64
PREFIX = "text_"


def encode_share_text(text: str) -> str | None:
    raw = " ".join(text.split())
    if not raw:
        return None
    token = base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii").rstrip("=")
    payload = PREFIX + token
    return payload if len(payload) <= MAX_START_PAYLOAD else None


def decode_share_text(payload: str) -> str | None:
    if not payload.startswith(PREFIX):
        return None
    token = payload[len(PREFIX) :]
    padding = "=" * (-len(token) % 4)
    try:
        raw = base64.urlsafe_b64decode(token + padding).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None
    text = raw.strip()
    return text or None
