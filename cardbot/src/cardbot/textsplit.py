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

from .errors import CardBotError

MIN_CARDS = 5
MAX_CARDS = 7

_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
_HARD_BREAK = re.compile(r"\s*[\n\r]+\s*")
_BULLET_PREFIX = re.compile(r"^\s*(?:[-–—•*·]|\d+[.)])\s*")
_SPACES = re.compile(r"[ \t\u00a0\u202f]+")
_URL = re.compile(r"https?://\S+")
_MANY_NEWLINES = re.compile(r"\n{3,}")
_SENTENCE_TAIL = " \t.!?…:;,—–-"
_EMOJI = re.compile(
    "["
    "\U0001f000-\U0001faff"
    "\U00002600-\U000027bf"
    "\U00002190-\U000021ff"
    "\U00002b00-\U00002bff"
    "\U0000fe0f"
    "\U0000200d"
    "]+"
)
_QUESTION_HOOKS = ("почему", "как", "зачем", "что", "сколько", "когда")
_STRONG_STARTS = ("перестань", "хватит", "не делай", "ошибк", "главн")


class TextTooShort(CardBotError, ValueError):
    """Текст короче min_chars — из него не выйдет 5 осмысленных карточек."""

    user_text = "Текст слишком короткий для карусели — пришли подлиннее."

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


def _hook_score(sentence: str) -> int:
    """Насколько строка годится в заголовок: вопрос, цифра, императив, вменяемая длина."""
    text = sentence.strip()
    lower = text.lower()
    score = 0
    if text.endswith("?"):
        score += 3
    if lower.startswith(_QUESTION_HOOKS):
        score += 3
    if re.search(r"\d", lower):
        score += 2
    if lower.startswith(_STRONG_STARTS):
        score += 2
    if 20 <= len(text) <= 78:
        score += 2
    if len(text) > 110:
        score -= 3
    return score


def _title_score(sentences: list[str], index: int) -> int:
    """Крючок плюс бонус строке-заголовку: короткая первая фраза без точки в конце."""
    sentence = sentences[index]
    score = _hook_score(sentence)
    if index == 0 and not sentence.strip().endswith((".", "!", "?")):
        score += 4
    return score


def _clean_emoji(text: str) -> str:
    """Приводит текст к виду карточки, сохраняя эмодзи: их рисует цветной шрифт."""
    return _SPACES.sub(" ", text).strip()


def _prepared_sentences(raw: str) -> list[str]:
    """Фразы в том виде, из которого собирается колода: склейка, затем длинные режем."""
    text = normalize(raw)
    sentences = split_sentences(text)
    condensed = condense_sentences(sentences)
    if len(condensed) >= 3 and (len(condensed) >= 4 or len(condensed) == len(sentences)):
        sentences = condensed
    expanded: list[str] = []
    for sentence in sentences:
        expanded.extend(_split_long(sentence, 220))
    return expanded or [text]


def _as_title(sentence: str, limit: int = 78) -> str:
    chosen = sentence.strip()
    if len(chosen) <= limit:
        return chosen.rstrip(" \t.—–-")
    cut = chosen.rfind(" ", 0, limit)
    if cut <= limit // 2:
        cut = limit
    return chosen[:cut].rstrip(_SENTENCE_TAIL)


def title_variants(raw: str, count: int = 3, limit: int = 78) -> list[str]:
    """До трёх заголовков на выбор: лучшие фразы из начала заметки, без повторов."""
    sentences = _prepared_sentences(raw)
    order = sorted(
        range(len(sentences)), key=lambda i: (-_title_score(sentences, i), i)
    )
    variants: list[str] = []
    for index in order:
        candidate = _as_title(sentences[index], limit)
        if candidate and candidate not in variants:
            variants.append(candidate)
        if len(variants) >= count:
            break
    return variants


TITLE_LIMIT = 80


def custom_title(raw: str, limit: int = TITLE_LIMIT) -> tuple[str, bool]:
    """Свой заголовок: одна строка до `limit` символов; длиннее режем с многоточием."""
    text = _clean_emoji(_SPACES.sub(" ", raw.replace("\n", " ")))
    if len(text) <= limit:
        return text, False
    cut = text.rfind(" ", 0, limit - 1)
    if cut <= limit // 3:
        cut = limit - 1
    return text[:cut].rstrip(_SENTENCE_TAIL) + "…", True


def make_title(sentences: list[str], limit: int = 78) -> tuple[str, list[str]]:
    """Вытаскивает заголовок — самую сильную из первых трёх фраз, а не просто первую."""
    if not sentences:
        return ("", [])
    candidates = range(min(3, len(sentences)))
    best = max(candidates, key=lambda i: (_title_score(sentences, i), -i))
    chosen = sentences[best]
    if len(chosen) <= limit:
        return chosen.rstrip(" \t.—–-"), [
            s for i, s in enumerate(sentences) if i != best
        ]
    cut = chosen.rfind(" ", 0, limit)
    if cut <= limit // 2:
        cut = limit
    title = chosen[:cut].rstrip(_SENTENCE_TAIL)
    kept = [chosen] + [s for i, s in enumerate(sentences) if i != best]
    return title, kept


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


MIN_SHORT_CHARS = 40


def _single_card(text: str) -> Deck:
    """Короткая заметка — одна карточка-цитата вместо отказа."""
    sentences = split_sentences(text) or [text]
    title = sentences[0].rstrip(_SENTENCE_TAIL).strip()
    if len(title) > 80:
        title = title[:77].rstrip() + "…"
    return Deck((Slide("point", "", text.strip(), (), 1, 1),), title)


_FILLERS = re.compile(
    r"(?<![\w-])(?:"
    r"в общем|в целом|в принципе|в общем-то|в целом-то|"
    r"кстати(?: говоря)?|честно говоря|скажем так|на самом деле|"
    r"по сути(?: дела)?|как бы|вообще-то|вообще|значит|"
    r"так вот|короче(?: говоря)?|собственно(?: говоря)?|"
    r"ну|вот|типа|это самое"
    r")(?![\w-])[,:;—–-]*\s*",
    re.IGNORECASE,
)
_LEADING_PUNCT = re.compile(r"^[\s,;:—–-]+")


def condense_sentences(sentences: list[str]) -> list[str]:
    """Убирает вводные слова и точные повторы, не трогая числа и смысл."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for sentence in sentences:
        line = _LEADING_PUNCT.sub("", _FILLERS.sub(" ", sentence))
        line = _SPACES.sub(" ", line).strip()
        if not line:
            continue
        if line[:1].islower():
            line = line[:1].upper() + line[1:]
        key = re.sub(r"[^\w\s]", "", line).casefold()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(line)
    return cleaned


def build_deck(
    raw: str,
    min_chars: int = 180,
    max_cards: int = MAX_CARDS,
    min_short_chars: int = MIN_SHORT_CHARS,
    title: str | None = None,
) -> Deck:
    text = normalize(raw)
    if len(text) < min_short_chars:
        raise TextTooShort(len(text), min_chars)
    if len(text) < min_chars:
        return _single_card(text)

    sentences = _prepared_sentences(text)
    if len(sentences) < 3:
        raise TextTooShort(
            len(text), min_chars, "меньше трёх предложений — не из чего собрать карточки"
        )

    if title is not None:
        heading, rest = _clean_emoji(title), sentences
    else:
        heading, rest = make_title(sentences)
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

    slides.append(Slide("cover", heading, _clean_emoji(cover_body), (), 1, total))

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
        slides.append(
            Slide(
                "point",
                _clean_emoji(point_title),
                _clean_emoji(body),
                tuple(_clean_emoji(b) for b in bullets),
                index,
                total,
            )
        )
        index += 1

    slides.append(Slide("closing", "", "", (), total, total))
    return Deck(tuple(slides), heading)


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
