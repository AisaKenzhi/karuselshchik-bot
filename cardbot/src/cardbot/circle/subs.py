"""Субтитры для кружков: нарезка слов на короткие «кинетические» фразы и ASS-файл.

Формат караоке: каждое слово подсвечивается акцентом ровно тогда, когда оно звучит.
Это то, что делает кружок читаемым без звука в транспорте.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

MAX_WORDS = 3
MAX_CHARS = 24
MAX_SPAN = 2.6
MIN_DUR = 0.6
GAP = 0.06
FADE = 60

_ILLEGAL = re.compile(r"[{}\\]")
_SPACES = re.compile(r"\s+")

# Позиции в ASS-терминах: 2 — низ по центру, 8 — верх по центру, 5 — середина.
POS_BOTTOM = 2
POS_MIDDLE = 5
POS_TOP = 8

# Короткие русские стоп-слова — не тянут смысла, в «keyword»-пресете пропускаются.
STOPWORDS = frozenset(
    "и в во не что он на я с со как а то все она так его но да ты к у же вы за бы по "
    "только ей мне было вот от меня еще нет о из ему теперь когда даже ну вдруг ли если "
    "уже или ни быть был него до вас нибудь опять уж вам ведь там потом себя ничего ей "
    "может они тут где есть надо ней для мы тебя их чем была сам чтоб без будто чего раз "
    "тоже себе под будет ж тогда кто этот того потому этого какой совсем ним здесь этом "
    "один почти мой тем чтобы нее сейчас были куда зачем всех никогда можно при наконец "
    "два об другой хоть после над больше тот через эти нас про всего них какая много "
    "разве три эту моя впрочем хорошо свою этой перед иногда лучше чуть том нельзя такой "
    "им более всегда конечно всю между".split()
)


@dataclass(frozen=True)
class SubStyle:
    """Пресет оформления субтитров (R5.2) — как в CapCut."""

    name: str
    size: int = 50
    outline: int = 5
    margin_v: int = 112
    position: int = POS_BOTTOM
    uppercase: bool = True
    keywords_only: bool = False


SUB_STYLES: dict[str, SubStyle] = {
    "classic": SubStyle("classic"),
    "big": SubStyle("big", size=64, outline=7, margin_v=96),
    "minimal": SubStyle(
        "minimal", size=38, outline=2, margin_v=90, uppercase=False
    ),
    "top": SubStyle("top", margin_v=80, position=POS_TOP),
    "keywords": SubStyle("keywords", size=58, outline=6, keywords_only=True),
}
DEFAULT_STYLE = "classic"


def is_keyword(text: str) -> bool:
    """Ключевое ли слово: длинное и не стоп-слово. Грубо, но честно — без NLP."""
    clean = re.sub(r"[^\w]", "", text.lower())
    return len(clean) >= 4 and clean not in STOPWORDS


@dataclass(frozen=True)
class Word:
    text: str
    start: float
    end: float


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    words: tuple[Word, ...]

    @property
    def text(self) -> str:
        return " ".join(word.text for word in self.words)


def sanitize(text: str) -> str:
    clean = _ILLEGAL.sub("", text.replace("\n", " ").replace("\r", " "))
    return _SPACES.sub(" ", clean).strip()


def make_cues(
    words: tuple[Word, ...] | list[Word],
    *,
    max_words: int = MAX_WORDS,
    max_chars: int = MAX_CHARS,
    max_span: float = MAX_SPAN,
    min_dur: float = MIN_DUR,
    gap: float = GAP,
) -> tuple[Cue, ...]:
    """Собирает слова в короткие фразы по 1–3 слова."""
    cues: list[Cue] = []
    buffer: list[Word] = []
    buffer_chars = 0

    def flush() -> None:
        nonlocal buffer, buffer_chars
        if not buffer:
            return
        first, last = buffer[0], buffer[-1]
        start = max(0.0, first.start)
        end = max(last.end, start + min_dur)
        cues.append(Cue(start, end + gap, tuple(buffer)))
        buffer = []
        buffer_chars = 0

    for word in words:
        text = sanitize(word.text)
        if not text:
            continue
        candidate = Word(text, word.start, word.end)
        span = candidate.end - buffer[0].start if buffer else candidate.end - candidate.start
        would_overflow = (
            len(buffer) >= max_words
            or buffer_chars + len(text) + (1 if buffer else 0) > max_chars
            or span > max_span
        )
        if buffer and would_overflow:
            flush()
        buffer.append(candidate)
        buffer_chars += len(text) + (1 if buffer_chars else 0)
        if text.endswith((".", "!", "?", "…")):
            flush()

    flush()
    return _fix_overlaps(tuple(cues), min_dur)


def _fix_overlaps(cues: tuple[Cue, ...], min_dur: float) -> tuple[Cue, ...]:
    fixed: list[Cue] = []
    for index, cue in enumerate(cues):
        end = cue.end
        if index + 1 < len(cues):
            end = min(end, cues[index + 1].start - 0.01)
        end = max(end, cue.start + min(min_dur, 0.3))
        fixed.append(Cue(cue.start, end, cue.words))
    return tuple(fixed)


def ass_time(seconds: float) -> str:
    centis = max(0, int(round(seconds * 100)))
    hours, rest = divmod(centis, 360_000)
    minutes, rest = divmod(rest, 6_000)
    secs, cs = divmod(rest, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{cs:02d}"


def ass_color(rgb: tuple[int, int, int], alpha: int = 0) -> str:
    r, g, b = rgb
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def cue_line(cue: Cue, *, uppercase: bool = True, keywords_only: bool = False) -> str:
    parts: list[str] = []
    for position, word in enumerate(cue.words):
        text = sanitize(word.text)
        if not text:
            continue
        if keywords_only and not is_keyword(word.text):
            continue
        text = text.upper() if uppercase else text
        if position + 1 < len(cue.words):
            duration = max(0.05, cue.words[position + 1].start - word.start)
        else:
            duration = max(0.05, cue.end - word.start)
        parts.append(f"{{\\k{max(1, int(round(duration * 100)))}}}{text}")
    return " ".join(parts)


def to_ass(
    cues: tuple[Cue, ...] | list[Cue],
    *,
    width: int = 640,
    height: int = 640,
    accent: tuple[int, int, int] = (182, 255, 60),
    font: str = "Inter",
    size: int = 50,
    outline: int = 5,
    margin_v: int = 112,
    margin_h: int = 130,
    uppercase: bool = True,
    alignment: int = POS_BOTTOM,
    keywords_only: bool = False,
) -> str:
    """Готовый ASS: белый текст, акцентная караоке-подсветка, жирная обводка."""
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n"
        "YCbCr Matrix: TV.709\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Caption,{font},{size},{primary},{secondary},{outline_c},&H64000000,"
        "-1,0,0,0,100,100,0,0,1,{outline},2,{align},{mh},{mh},{mv},1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ).format(
        font=font,
        size=size,
        primary=ass_color(accent),
        secondary=ass_color((255, 255, 255)),
        outline_c=ass_color((10, 10, 12)),
        outline=outline,
        mh=margin_h,
        mv=margin_v,
        align=alignment,
    )
    events = []
    for cue in cues:
        text = cue_line(cue, uppercase=uppercase, keywords_only=keywords_only)
        if not text.strip():
            continue
        events.append(
            f"Dialogue: 0,{ass_time(cue.start)},{ass_time(cue.end)},Caption,,0,0,0,,"
            f"{{\\fad({FADE},{FADE})}}{text}"
        )
    return header + "\n".join(events) + ("\n" if events else "")


def shift_cues(cues: Sequence[Cue], delta: float) -> list[Cue]:
    """Сдвигает все тайминги субтитров — для сегмента длинного видео."""
    return [
        Cue(
            max(0.0, cue.start + delta),
            max(0.0, cue.end + delta),
            tuple(
                Word(w.text, max(0.0, w.start + delta), max(0.0, w.end + delta))
                for w in cue.words
            ),
        )
        for cue in cues
    ]


def slice_words(words: Sequence[Word], start: float, end: float) -> list[Word]:
    """Слова, попадающие в [start, end), пересчитанные в локальное время сегмента."""
    out = []
    for word in words:
        if word.end <= start or word.start >= end:
            continue
        out.append(
            Word(word.text, max(0.0, word.start - start), min(end, word.end) - start)
        )
    return out
