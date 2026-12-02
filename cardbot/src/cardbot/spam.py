"""Мягкий антиспам: серия одинаковых запросов и грубая лексика.

Ничего не блокирует и не банит: бот один раз предупреждает и продолжает работу,
чтобы ложное срабатывание не отняло у человека его карусель.
"""

from __future__ import annotations

import re
import time
from collections import defaultdict, deque

DUP_LIMIT = 5
DUP_WINDOW = 10 * 60

_RUDE = (
    "дурак",
    "дура",
    "идиот",
    "дебил",
    "тупой",
    "тупая",
    "кретин",
    "мразь",
    "ублюдок",
)
_RUDE_RE = re.compile(
    r"\b(" + "|".join(_RUDE) + r")(?:ами|ах|ом|ой|ам|ы|а|у|е|и)?\b", re.IGNORECASE
)


def fingerprint(text: str) -> str:
    """Одинаковый смысл — одинаковый отпечаток: регистр и пробелы не важны."""
    return " ".join(text.lower().split())


def is_rude(text: str) -> bool:
    return bool(_RUDE_RE.search(text))


class SpamGuard:
    """Помнит последние тексты каждого человека и считает повторы в окне."""

    def __init__(self, limit: int = DUP_LIMIT, window: float = DUP_WINDOW) -> None:
        self.limit = limit
        self.window = float(window)
        self._seen: dict[int, deque[tuple[float, str]]] = defaultdict(deque)

    def is_duplicate(
        self, user_id: int, text: str, *, now: float | None = None
    ) -> bool:
        """True, когда этот же текст отправляют уже в limit-й раз подряд."""
        moment = time.monotonic() if now is None else float(now)
        mark = fingerprint(text)
        history = self._seen[user_id]
        while history and moment - history[0][0] > self.window:
            history.popleft()
        history.append((moment, mark))
        count = sum(1 for _, other in history if other == mark)
        return count >= self.limit

    def check(self, user_id: int, text: str, *, now: float | None = None) -> str | None:
        """Причина предупреждения: "duplicate", "rude" или None."""
        if self.is_duplicate(user_id, text, now=now):
            return "duplicate"
        if is_rude(text):
            return "rude"
        return None
