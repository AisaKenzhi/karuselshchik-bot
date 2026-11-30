"""Цветные эмодзи в тексте карточек.

Noto Color Emoji — растровый CBDT-шрифт: Pillow рисует его только в штатном кегле
109, поэтому глиф рендерится в отдельную картинку и уменьшается до кегля строки.
Ширина эмодзи учитывается при переносе слов, иначе строка вылезет за поля.
"""

from __future__ import annotations

import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from ..fonts import emoji_font

_BASE = (
    "\U0001f000-\U0001faff"
    "\U00002600-\U000027bf"
    "\U00002190-\U000021ff"
    "\U00002b00-\U00002bff"
)
# Один эмодзи — база плюс вариационный селектор и склейки через ZWJ.
EMOJI = re.compile(f"[{_BASE}](?:\ufe0f|\u200d[{_BASE}])*")
ANY_EMOJI = re.compile("[\U0001f000-\U0001faff\U00002600-\U000027bf\U00002190-\U000021ff"
                       "\U00002b00-\U00002bff\ufe0f\u200d]+")

SCALE = 1.0
_CANVAS = 180


def has(text: str) -> bool:
    return bool(ANY_EMOJI.search(text))


def available() -> bool:
    return emoji_font() is not None


def glyph_size(fnt: ImageFont.FreeTypeFont) -> int:
    return max(8, round(fnt.size * SCALE))


def width(text: str, fnt: ImageFont.FreeTypeFont) -> float:
    """Ширина строки как её увидит читатель: текст по Inter, эмодзи — квадратами."""
    if not available():
        return fnt.getlength(ANY_EMOJI.sub("", text))
    total = 0.0
    cursor = 0
    for match in EMOJI.finditer(text):
        total += fnt.getlength(text[cursor:match.start()])
        total += glyph_size(fnt)
        cursor = match.end()
    return total + fnt.getlength(text[cursor:])


@lru_cache(maxsize=512)
def _glyph(run: str, px: int) -> Image.Image:
    """Один эмодзи (или склейка через ZWJ) как квадратная прозрачная картинка."""
    font = emoji_font()
    canvas = Image.new("RGBA", (_CANVAS, _CANVAS), (0, 0, 0, 0))
    if font is not None:
        ImageDraw.Draw(canvas).text((4, 4), run, font=font, embedded_color=True)
    box = canvas.getbbox()
    if box is None:
        return Image.new("RGBA", (px, px), (0, 0, 0, 0))
    glyph = canvas.crop(box)
    side = max(glyph.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    # Прижимаем к низу: эмодзи стоит на базовой линии, как буква.
    square.paste(glyph, ((side - glyph.width) // 2, side - glyph.height), glyph)
    return square.resize((px, px), Image.LANCZOS)


def _top(y: float, fnt: ImageFont.FreeTypeFont, anchor: str) -> float:
    """Переводит y для anchor в верх строки, с которым работают draw.text и вставка."""
    ascent, descent = fnt.getmetrics()
    if len(anchor) < 2:
        return y
    if anchor[1] == "m":
        return y - (ascent + descent) / 2
    if anchor[1] == "s":
        return y - ascent
    return y


def _left(x: float, total: float, anchor: str) -> float:
    if anchor.startswith("m"):
        return x - total / 2
    if anchor.startswith("r"):
        return x - total
    return x


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill,
    anchor: str = "la",
) -> None:
    """Как draw.text, но цветные эмодзи вставляются картинками."""
    if not has(text):
        draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)
        return
    if not available():
        draw.text(xy, ANY_EMOJI.sub("", text), font=fnt, fill=fill, anchor=anchor)
        return
    total = width(text, fnt)
    x = _left(xy[0], total, anchor)
    top = _top(xy[1], fnt, anchor)
    ascent, _ = fnt.getmetrics()
    step = glyph_size(fnt)
    cursor = 0
    for match in EMOJI.finditer(text):
        chunk = text[cursor:match.start()]
        if chunk:
            draw.text((x, top), chunk, font=fnt, fill=fill, anchor="la")
            x += fnt.getlength(chunk)
        glyph = _glyph(match.group(), step)
        draw._image.paste(glyph, (round(x), round(top + ascent - step)), glyph)
        x += step
        cursor = match.end()
    tail = text[cursor:]
    if tail:
        draw.text((x, top), tail, font=fnt, fill=fill, anchor="la")
