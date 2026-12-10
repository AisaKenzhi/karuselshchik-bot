"""Геометрия цветных эмодзи без зависимости от наличия Noto в системе."""

from __future__ import annotations

import pytest
from PIL import Image, ImageDraw

from cardbot.cards import emoji as emoji_text
from cardbot.fonts import font as load_font


@pytest.fixture
def text_font():
    return load_font("inter", 60, 700)


@pytest.fixture
def fake_color_font(monkeypatch):
    """Обычный шрифт вместо CBDT: проверяем геометрию вставки на любой машине."""
    color = load_font("inter", 109, 400)
    monkeypatch.setattr(emoji_text, "emoji_font", lambda: color)
    emoji_text._glyph.cache_clear()
    yield color
    emoji_text._glyph.cache_clear()


def test_width_counts_every_emoji_as_a_square(text_font, fake_color_font):
    width = emoji_text.width("огонь 🔥 и вода 👨‍👩‍👧", text_font)

    expected = (
        text_font.getlength("огонь ")
        + emoji_text.glyph_size(text_font)
        + text_font.getlength(" и вода ")
        + emoji_text.glyph_size(text_font)
    )
    assert width == pytest.approx(expected)
    assert emoji_text.glyph_size(text_font) == 60


def test_width_without_color_font_is_width_of_plain_fallback(monkeypatch, text_font):
    monkeypatch.setattr(emoji_text, "emoji_font", lambda: None)

    assert emoji_text.width("привет 🔥", text_font) == text_font.getlength("привет ")
    assert emoji_text.available() is False


def test_glyph_is_cropped_centered_and_resized(fake_color_font):
    glyph = emoji_text._glyph("A", 40)

    assert glyph.size == (40, 40)
    assert glyph.getbbox() is not None, "глиф не должен быть пустой картинкой"


def test_anchor_helpers_cover_middle_right_and_baseline(text_font):
    ascent, descent = text_font.getmetrics()

    assert emoji_text._top(100, text_font, "mm") == 100 - (ascent + descent) / 2
    assert emoji_text._top(100, text_font, "ms") == 100 - ascent
    assert emoji_text._top(100, text_font, "la") == 100
    assert emoji_text._top(100, text_font, "m") == 100

    assert emoji_text._left(100, 40, "mm") == 80
    assert emoji_text._left(100, 40, "rs") == 60
    assert emoji_text._left(100, 40, "la") == 100


def test_draw_text_plain_fallback_and_color_pipeline(monkeypatch, text_font, fake_color_font):
    image = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    emoji_text.draw_text(draw, (200, 80), "просто текст", text_font, (255, 255, 255), anchor="mm")
    assert image.getbbox() is not None

    monkeypatch.setattr(emoji_text, "emoji_font", lambda: None)
    fallback = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    emoji_text.draw_text(
        ImageDraw.Draw(fallback), (10, 10), "а 🔥 б", text_font, (255, 255, 255)
    )
    assert fallback.getbbox() is not None

    monkeypatch.setattr(emoji_text, "emoji_font", lambda: fake_color_font)
    emoji_text._glyph.cache_clear()
    colored = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    emoji_text.draw_text(
        ImageDraw.Draw(colored), (200, 80), "а 🔥 б ✅", text_font, (255, 255, 255), anchor="mm"
    )
    assert colored.getbbox() is not None
