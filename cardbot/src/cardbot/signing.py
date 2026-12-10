"""R9.8: подписанные ссылки с TTL — никаких предсказуемых путей.

Формат токена: base64url(payload).unixtime.base64url(hmac-sha256).
Подделка без ключа невозможна, срок ограничен, перебор item_id бессмысленен:
неугадываемая подпись и есть защита от перебора.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import time

DEFAULT_TTL = 30 * 24 * 3600  # 30 дней


def derive_key(bot_token: str) -> bytes:
    """Ключ подписи из токена бота: отдельного секрета не нужно, а утечка
    токена и так фатальна — новой поверхности не создаём."""
    return hashlib.sha256(("cardbot-signing:" + bot_token).encode()).digest()


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def _unb64(token: str) -> bytes:
    pad = "=" * (-len(token) % 4)
    return base64.urlsafe_b64decode(token + pad)


def sign(payload: str, key: bytes, *, ttl: float = DEFAULT_TTL, now: float | None = None) -> str:
    moment = int(now if now is not None else time.time())
    expires = moment + int(ttl)
    body = f"{_b64(payload.encode())}.{expires}"
    signature = hmac.new(key, body.encode(), hashlib.sha256).digest()
    return f"{body}.{_b64(signature)}"


def verify(token: str, key: bytes, *, now: float | None = None) -> str | None:
    """Проверка подписи и срока. None — подделка, битая ссылка или протухла."""
    parts = token.split(".")
    if len(parts) != 3:
        return None
    raw_payload, raw_expires, raw_signature = parts
    try:
        expires = int(raw_expires)
    except ValueError:
        return None
    body = f"{raw_payload}.{raw_expires}"
    expected = hmac.new(key, body.encode(), hashlib.sha256).digest()
    try:
        provided = _unb64(raw_signature)
    except ValueError:
        return None
    if not hmac.compare_digest(expected, provided):
        return None
    moment = now if now is not None else time.time()
    if moment > expires:
        return None
    try:
        return _unb64(raw_payload).decode()
    except (ValueError, UnicodeDecodeError):
        return None
