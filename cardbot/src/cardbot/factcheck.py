"""Цифры без источника: мягкое предупреждение до генерации, без блокировки.

Ссылка в тексте считается источником для всех чисел сразу: разбирать, какая
ссылка подтверждает какое число, без модели нельзя, а ложные придирки хуже,
чем их отсутствие.
"""

from __future__ import annotations

import re

NUMBER_RE = re.compile(r"\d{1,3}(?:[ \u00a0]\d{3})+|\d+(?:[.,]\d+)?")
SOURCE_RE = re.compile(
    r"https?://|www\.|t\.me/|источник|source|по данным|согласно", re.IGNORECASE
)
WARN_AT = 3


def numbers_without_source(text: str) -> int:
    if SOURCE_RE.search(text or ""):
        return 0
    return len(NUMBER_RE.findall(text or ""))


def numbers_warning(text: str) -> str:
    count = numbers_without_source(text)
    if count < WARN_AT:
        return ""
    return (
        f"⚠️ В тексте {count} чисел без ссылки на источник — это нормально для "
        "личной заметки, но для публикации лучше добавить ссылку или пометку "
        "«по данным …».\n"
    )
