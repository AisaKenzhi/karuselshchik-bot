"""Текстовые помощники рендера: перенос строк и автоподбор кегля."""

from __future__ import annotations

from PIL import ImageDraw, ImageFont

from ..fonts import font as load_font


def wrap(text: str, fnt: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    """Переносит текст по словам, длинные слова режет принудительно."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if fnt.getlength(candidate) <= max_width or not line:
                if fnt.getlength(candidate) > max_width and not line:
                    while word and fnt.getlength(word) > max_width:
                        cut = len(word)
                        while cut > 1 and fnt.getlength(word[:cut]) > max_width:
                            cut -= 1
                        lines.append(word[:cut])
                        word = word[cut:]
                    line = word
                else:
                    line = candidate
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def line_height(fnt: ImageFont.FreeTypeFont, factor: float = 1.32) -> int:
    ascent, descent = fnt.getmetrics()
    return int((ascent + descent) * factor)


def fit(
    text: str,
    *,
    family: str = "inter",
    weight: int = 700,
    max_size: int,
    min_size: int,
    max_width: float,
    max_lines: int,
    max_height: float | None = None,
    line_factor: float = 1.32,
) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """Уменьшает кегль, пока текст не влезет в рамку. Возвращает (шрифт, строки)."""
    size = max_size
    while True:
        fnt = load_font(family, size, weight)
        lines = wrap(text, fnt, max_width)
        height = line_height(fnt, line_factor) * len(lines)
        fits_lines = len(lines) <= max_lines
        fits_height = max_height is None or height <= max_height
        if (fits_lines and fits_height) or size <= min_size:
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                if lines:
                    lines[-1] = _ellipsize(lines[-1], fnt, max_width)
            return fnt, lines
        size -= 2


def _ellipsize(line: str, fnt: ImageFont.FreeTypeFont, max_width: float) -> str:
    candidate = line.rstrip() + "…"
    while candidate and fnt.getlength(candidate) > max_width:
        candidate = candidate[:-2] + "…"
    return candidate


def text_height(lines: list[str], fnt: ImageFont.FreeTypeFont, line_factor: float = 1.32) -> int:
    return line_height(fnt, line_factor) * len(lines)


def draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    fnt: ImageFont.FreeTypeFont,
    xy: tuple[float, float],
    fill,
    *,
    line_factor: float = 1.32,
    anchor: str = "la",
) -> int:
    """Рисует строки и возвращает y последней базовой линии."""
    step = line_height(fnt, line_factor)
    x, y = xy
    for index, line in enumerate(lines):
        draw.text((x, y + index * step), line, font=fnt, fill=fill, anchor=anchor)
    return int(y + len(lines) * step)


def zenith(fnt: ImageFont.FreeTypeFont) -> int:
    """Высота над базовой линией — для вертикального центрирования блоков."""
    ascent, _ = fnt.getmetrics()
    return ascent
