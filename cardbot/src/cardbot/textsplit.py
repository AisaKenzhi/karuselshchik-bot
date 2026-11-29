"""Разбивка сырого текста на карточки карусели.

Правила (детерминированные, без рандома):
* из текста достаётся заголовок, остальное режется на 3–5 смысловых блоков;
* блок из 3+ коротких фраз рендерится списком, иначе — абзацем;
* последняя карточка — CTA с подписью автора;
* слишком короткий текст честно отклоняется, а не раздувается пустыми карточками.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

MIN_CARDS = 5
MAX_CARDS = 7

_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
_HARD_BREAK = re.compile(r"\s*[\n\r]+\s*")
_BULLET_PREFIX = re.compile(r"^\s*(?:[-–—•*·]|\d+[.)])\s*")
_SPACES = re.compile(r"[ \t\u00a0\u202f]+")
_URL = re.compile(r"https?://\S+")
_MANY_NEWLINES = re.compile(r"\n{3,}")
_SENTENCE_TAIL = " \t.!?…:;,—–-"


class TextTooShort(ValueError):
    """Текст короче min_chars — из него не выйдет 5 осмысленных карточек."""

    def __init__(self, length: int, min_chars: int, reason: str = "") -> None:
        detail = reason or f"текст короче {min_chars} символов (получено {length})"
        super().__init__(detail)
        self.length = length
        self.min_chars = min_chars
        self.reason = detail


@dataclass(frozen=True)
class Slide:
    kind: str  # cover | point | closing
    title: str
    body: str = ""
    bullets: tuple[str, ...] = ()
    index: int = 0
    total: int = 0


@dataclass(frozen=True)
class Deck:
    slides: tuple[Slide, ...]
    title: str

    def __len__(self) -> int:
        return len(self.slides)


def normalize(raw: str) -> str:
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = _URL.sub(lambda m: _shorten_url(m.group(0)), text)
    text = text.replace("«", "«").replace("»", "»")
    text = _SPACES.sub(" ", text)
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(line for line in lines if line)
    text = _MANY_NEWLINES.sub("\n", text)
    return text.strip()


def _shorten_url(url: str) -> str:
    clean = url.split("?")[0].rstrip("/")
    if len(clean) <= 34:
        return url.split("?")[0]
    host = clean.split("//")[-1].split("/")[0]
    return host


def split_sentences(text: str) -> list[str]:
    """Делит текст на фразы по точкам, переводам строк и точке с запятой."""
    sentences: list[str] = []
    for paragraph in _HARD_BREAK.split(text):
        paragraph = _BULLET_PREFIX.sub("", paragraph).strip()
        if not paragraph:
            continue
        for chunk in _SENTENCE_END.split(paragraph):
            chunk = chunk.strip()
            if chunk:
                sentences.append(chunk)
    return sentences


def _split_long(sentence: str, limit: int) -> list[str]:
    """Режет переросток по запятым, затем по словам, затем жёстко."""
    if len(sentence) <= limit:
        return [sentence]
    parts: list[str] = []
    buffer = ""
    for piece in re.split(r"(?<=[,;:])\s+", sentence):
        candidate = f"{buffer} {piece}".strip()
        if buffer and len(candidate) > limit:
            parts.append(buffer)
            buffer = piece
        elif len(piece) > limit:
            if buffer:
                parts.append(buffer)
                buffer = ""
            parts.extend(_force_wrap(piece, limit))
        else:
            buffer = candidate
    if buffer:
        parts.append(buffer)
    return [p for p in parts if p]


def _force_wrap(text: str, limit: int) -> list[str]:
    words = text.split()
    out: list[str] = []
    line = ""
    for word in words:
        while len(word) > limit:
            if line:
                out.append(line)
                line = ""
            out.append(word[:limit])
            word = word[limit:]
        candidate = f"{line} {word}".strip()
        if len(candidate) > limit and line:
            out.append(line)
            line = word
        else:
            line = candidate
    if line:
        out.append(line)
    return out


def make_title(sentences: list[str], limit: int = 78) -> tuple[str, list[str]]:
    """Вытаскивает заголовок. Возвращает (заголовок, оставшиеся фразы)."""
    if not sentences:
        return ("", [])
    first = sentences[0]
    if len(first) <= limit:
        title = first.rstrip(_SENTENCE_TAIL)
        return title, sentences[1:]
    cut = first.rfind(" ", 0, limit)
    if cut <= limit // 2:
        cut = limit
    title = first[:cut].rstrip(_SENTENCE_TAIL)
    return title, [first] + sentences[1:]


def _balanced_groups(sentences: list[str], groups: int) -> list[list[str]]:
    """Жадно режет фразы на `groups` блоков примерно равного объёма, сохраняя порядок."""
    if groups <= 0:
        return []
    if groups >= len(sentences):
        return [[s] for s in sentences]
    total = sum(len(s) for s in sentences)
    target = total / groups
    buckets: list[list[str]] = []
    current: list[str] = []
    current_len = 0
    remaining_groups = groups
    for position, sentence in enumerate(sentences):
        current.append(sentence)
        current_len += len(sentence)
        sentences_left = len(sentences) - position - 1
        buckets_needed = remaining_groups - 1
        if buckets_needed and (current_len >= target or sentences_left <= buckets_needed):
            buckets.append(current)
            current = []
            current_len = 0
            remaining_groups -= 1
    if current:
        buckets.append(current)
    while len(buckets) > groups:
        merged = buckets.pop()
        buckets[-1] = buckets[-1] + merged
    return buckets


def _as_bullets(sentences: list[str]) -> tuple[str, ...]:
    """Короткие фразы — в маркированный список: 2 по 60 или 3+ до 88 символов."""
    if len(sentences) < 2:
        return ()
    limit = 88 if len(sentences) >= 3 else 60
    if any(len(sentence) > limit for sentence in sentences):
        return ()
    bullets = []
    for sentence in sentences:
        text = sentence.rstrip(_SENTENCE_TAIL).strip()
        if not text:
            continue
        bullets.append(text[0].upper() + text[1:])
    return tuple(bullets[:5])


def build_deck(raw: str, min_chars: int = 180, max_cards: int = MAX_CARDS) -> Deck:
    text = normalize(raw)
    if len(text) < min_chars:
        raise TextTooShort(len(text), min_chars)

    sentences = split_sentences(text)
    expanded: list[str] = []
    for sentence in sentences:
        expanded.extend(_split_long(sentence, 220))
    sentences = expanded
    if len(sentences) < 3:
        raise TextTooShort(
            len(text), min_chars, "меньше трёх предложений — не из чего собрать карточки"
        )

    title, rest = make_title(sentences)
    if not rest:
        raise TextTooShort(
            len(text), min_chars, "после выделения заголовка не осталось текста"
        )

    max_cards = max(MIN_CARDS, min(max_cards, MAX_CARDS))
    # 1 обложка + N блоков + 1 финал; N держим в 3..5, чтобы всего было 5..7.
    points = max(3, min(5, max_cards - 2, -(-sum(len(s) for s in rest) // 260)))
    points = min(points, len(rest))

    groups = _balanced_groups(rest, points)
    if len(groups) < 3:
        raise TextTooShort(
            len(text),
            min_chars,
            "меньше трёх самостоятельных мыслей — добавь пару предложений",
        )

    total = len(groups) + 2
    slides: list[Slide] = []

    cover_body = ""
    cover_lines = groups[0]
    if len(cover_lines) > 1:
        cover_body = cover_lines[0]
        groups[0] = cover_lines[1:]
    elif len(cover_lines[0]) > 120:
        head, tail = cover_lines[0][:120], cover_lines[0][120:]
        cover_body = head.rstrip() + "…"
        groups[0] = [tail.strip()]
    # пустой первый блок склеиваем со следующим, чтобы не было карточки-заглушки
    if not groups[0]:
        groups.pop(0)
        total -= 1

    slides.append(Slide("cover", title, cover_body, (), 1, total))

    index = 2
    for group in groups:
        bullets = _as_bullets(group)
        if bullets:
            point_title, body = "", ""
        elif len(group) > 1 and len(group[0]) <= 62:
            point_title = group[0].rstrip(_SENTENCE_TAIL)
            body = " ".join(group[1:]).strip()
        else:
            point_title, body = "", " ".join(group).strip()
        slides.append(Slide("point", point_title, body, bullets, index, total))
        index += 1

    slides.append(Slide("closing", "", "", (), total, total))
    return Deck(tuple(slides), title)


def deck_to_dict(deck: Deck) -> dict:
    return {
        "title": deck.title,
        "slides": [
            {
                "kind": s.kind,
                "title": s.title,
                "body": s.body,
                "bullets": list(s.bullets),
                "index": s.index,
                "total": s.total,
            }
            for s in deck.slides
        ],
    }


def deck_from_dict(payload: dict) -> Deck:
    slides = tuple(
        Slide(
            kind=item["kind"],
            title=item["title"],
            body=item.get("body", ""),
            bullets=tuple(item.get("bullets", ())),
            index=item.get("index", 0),
            total=item.get("total", 0),
        )
        for item in payload["slides"]
    )
    return Deck(slides, payload["title"])
