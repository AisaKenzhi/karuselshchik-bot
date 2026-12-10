"""Текстовые помощники рендера: перенос строк и автоподбор кегля."""

from __future__ import annotations

from PIL import ImageDraw, ImageFont

from ..fonts import font as load_font
from . import emoji as emoji_text

# Служебные слова, которые нельзя оставлять в конце строки: предлог без слова
# после себя читается как обрыв. Сравниваем без пунктуации и в нижнем регистре.
SMALL_WORDS = frozenset(
    {
        "в", "во", "на", "по", "с", "со", "к", "ко", "у", "о", "об", "обо",
        "от", "ото", "до", "из", "изо", "за", "для", "при", "над", "под",
        "без", "через", "меж", "между", "перед", "передо", "около", "после",
        "сквозь", "ради", "про", "и", "а", "но", "или", "либо", "что", "как",
        "не", "ни", "же", "ли", "бы", "то", "это",
    }
)


def _bare(word: str) -> str:
    return word.strip(".,!?;:—–-«»\"'()").lower()


def _pop_preposition(line: str) -> tuple[str, str]:
    """Отрывает служебные слова с конца строки: (строка без них, оторванное)."""
    words = line.split()
    carried: list[str] = []
    while len(words) > 1 and _bare(words[-1]) in SMALL_WORDS:
        carried.insert(0, words.pop())
    return " ".join(words), " ".join(carried)


def _measure(text: str, fnt: ImageFont.FreeTypeFont) -> float:
    """Ширина строки с эмодзи: они занимают квадрат кегля, а не глиф Inter."""
    return emoji_text.width(text, fnt)


def _split_long(
    word: str, fnt: ImageFont.FreeTypeFont, max_width: float
) -> tuple[str, str]:
    """Режет слово без дефиса, если оно шире колонки целиком."""
    cut = len(word)
    while cut > 1 and _measure(word[:cut], fnt) > max_width:
        cut -= 1
    return word[:cut], word[cut:]


def _fix_widow(
    lines: list[str], fnt: ImageFont.FreeTypeFont, max_width: float
) -> list[str]:
    """Одно слово в последней строке тянем с предыдущей — без «сироты»."""
    if len(lines) < 2 or len(lines[-1].split()) != 1:
        return lines
    previous = lines[-2].split()
    if len(previous) < 2:
        return lines
    take = 1
    while take < len(previous) - 1 and _bare(previous[-take - 1]) in SMALL_WORDS:
        take += 1
    moved = " ".join(previous[-take:] + [lines[-1]])
    if _measure(moved, fnt) > max_width:
        return lines
    lines[-2] = " ".join(previous[:-take])
    lines[-1] = moved
    return lines


def _wrap_paragraph(
    words: list[str], fnt: ImageFont.FreeTypeFont, max_width: float
) -> list[str]:
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if not line:
            while _measure(word, fnt) > max_width:
                head, word = _split_long(word, fnt, max_width)
                lines.append(head)
                if not word:
                    break
            line = word
        elif _measure(candidate, fnt) <= max_width:
            line = candidate
        else:
            trimmed, carry = _pop_preposition(line)
            lines.append(trimmed)
            line = f"{carry} {word}".strip() if carry else word
    if line:
        lines.append(line)
    return lines


def _force_fit(
    lines: list[str], fnt: ImageFont.FreeTypeFont, max_width: float
) -> list[str]:
    """Страховочная сеть: любая строка шире рамки режется принудительно.

    Длинное слово могло проскочить путь «короткое слово + длинное»: ветка
    разбиения в _wrap_paragraph смотрит только на пустую строку.
    """
    out: list[str] = []
    for line in lines:
        rest = line
        while len(rest) > 1 and _measure(rest, fnt) > max_width:
            head, rest = _split_long(rest, fnt, max_width)
            out.append(head)
        out.append(rest)
    return out


def wrap(text: str, fnt: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    """Переносит текст по словам без висячих предлогов и одинокого слова в конце.

    Длинные слова режет принудительно: иначе они вылезут за поля.
    """
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        lines.extend(_fix_widow(_wrap_paragraph(words, fnt, max_width), fnt, max_width))
    return _force_fit(lines, fnt, max_width)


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
    while candidate and _measure(candidate, fnt) > max_width:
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
        emoji_text.draw_text(
            draw, (x, y + index * step), line, fnt, fill, anchor=anchor
        )
    return int(y + len(lines) * step)


def zenith(fnt: ImageFont.FreeTypeFont) -> int:
    """Высота над базовой линией — для вертикального центрирования блоков."""
    ascent, _ = fnt.getmetrics()
    return ascent
