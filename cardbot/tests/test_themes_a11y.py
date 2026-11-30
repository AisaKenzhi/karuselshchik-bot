"""Доступность карточек: контраст текста к фону и минимальный кегль."""

from __future__ import annotations

import pytest

from cardbot.cards.render import BODY_MIN
from cardbot.cards.themes import THEMES

MIN_BODY_PX = 28
MIN_FG_CONTRAST = 4.5
MIN_MUTED_CONTRAST = 4.0


def _channel(value: int) -> float:
    srgb = value / 255
    return srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = luminance(a), luminance(b)
    light, dark = max(la, lb), min(la, lb)
    return (light + 0.05) / (dark + 0.05)


@pytest.mark.parametrize("key", list(THEMES))
def test_main_text_is_readable_on_every_theme(key):
    theme = THEMES[key]
    ratio = contrast(theme.fg, theme.bg)
    assert ratio >= MIN_FG_CONTRAST, f"{key}: контраст текста {ratio:.2f}:1"


@pytest.mark.parametrize("key", list(THEMES))
def test_muted_text_is_readable_on_every_theme(key):
    theme = THEMES[key]
    ratio = contrast(theme.muted, theme.bg)
    assert ratio >= MIN_MUTED_CONTRAST, f"{key}: контраст подписи {ratio:.2f}:1"


def test_body_font_never_drops_below_readable_size():
    assert BODY_MIN >= MIN_BODY_PX
