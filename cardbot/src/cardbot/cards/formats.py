"""Готовые размеры карточек под площадки: лента, квадрат, сторис/Reels."""

from __future__ import annotations

CARD_FORMATS: dict[str, tuple[str, tuple[int, int]]] = {
    "portrait": ("4:5 · 1080×1350", (1080, 1350)),
    "square": ("1:1 · 1080×1080", (1080, 1080)),
    "story": ("9:16 · 1080×1920", (1080, 1920)),
}

DEFAULT_FORMAT = "portrait"


def get_format(key: str) -> tuple[str, tuple[int, int]]:
    """Неизвестный ключ не роняет рендер: отдаём ленточный 4:5."""
    return CARD_FORMATS.get(key, CARD_FORMATS[DEFAULT_FORMAT])


def size_label(size: tuple[int, int]) -> str:
    return f"{size[0]}×{size[1]}"
