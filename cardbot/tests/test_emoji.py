"""Цветные эмодзи: шрифт, ширина в переносе строк и отрисовка на карточке."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageChops

from cardbot.cards import emoji as emoji_text
from cardbot.cards.render import render_deck
from cardbot.fonts import font as load_font
from cardbot.textsplit import build_deck

pytestmark = pytest.mark.skipif(
    not emoji_text.available(), reason="нет Noto Color Emoji в системе"
)


def test_emoji_width_is_a_square_not_a_missing_glyph():
    fnt = load_font("inter", 60, 700)
    text = "огонь и лёд 🔥"
    plain = fnt.getlength("огонь и лёд ")
    assert emoji_text.width(text, fnt) == pytest.approx(plain + emoji_text.glyph_size(fnt))


def test_card_with_emoji_differs_from_card_without(tmp_path: Path):
    with_emoji = build_deck(
        "🔥 Карусель с огнём\n\n"
        "Эмодзи в заголовке должны быть цветными, а не пустыми квадратами. "
        "Поэтому шрифт Noto Color Emoji рисует их картинкой в строку. " * 3
    )
    without = build_deck(
        "Карусель с огнём\n\n"
        "Эмодзи в заголовке должны быть цветными, а не пустыми квадратами. "
        "Поэтому шрифт Noto Color Emoji рисует их картинкой в строку. " * 3
    )
    a = render_deck(with_emoji, tmp_path / "a", theme="dark")[0]
    b = render_deck(without, tmp_path / "b", theme="dark")[0]
    with Image.open(a) as first, Image.open(b) as second:
        diff = ImageChops.difference(first.convert("RGB"), second.convert("RGB"))
    assert diff.getbbox() is not None


def test_missing_emoji_font_falls_back_to_plain_text(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(emoji_text, "emoji_font", lambda: None)
    fnt = load_font("inter", 60, 700)
    assert emoji_text.width("привет 🔥", fnt) == fnt.getlength("привет ")
    deck = build_deck("Карусель без шрифта\n\nТекст карточки без эмодзи вообще. " * 6)
    assert render_deck(deck, tmp_path, theme="minimal")
