"""Лента последних ошибок для админки — без внешнего Sentry и без данных людей.

Важное правило: в ленту не попадают тексты пользователей и значения исключений.
Сообщения исключений часто содержат исходный текст поста (например, при ошибке
рендера), поэтому храним только тип ошибки и адреса кадров стека вида
`модуль:строка в функции`.
"""

from __future__ import annotations

import traceback
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime

LIMIT = 20


def frames_of(exc: BaseException, depth: int = 8) -> list[str]:
    """Кадры стека без исходного кода: только файл, строка и имя функции."""
    frames = traceback.extract_tb(exc.__traceback__)
    result = []
    for frame in frames[-depth:]:
        name = frame.filename.rsplit("/", 1)[-1]
        result.append(f"{name}:{frame.lineno} в {frame.name}")
    return result


@dataclass
class Entry:
    ts: datetime
    kind: str
    where: str
    frames: list[str] = field(default_factory=list)

    def when(self) -> str:
        return self.ts.astimezone(UTC).strftime("%d.%m %H:%M:%S")

    def line(self) -> str:
        where = f" · {self.where}" if self.where else ""
        return f"{self.when()} — {self.kind}{where}"

    def stack(self) -> str:
        lines = [f"{self.when()} {self.kind} {self.where}".rstrip()]
        lines.extend(f"  {frame}" for frame in self.frames)
        return "\n".join(lines)


class ErrorLog:
    """Кольцевой буфер: помнит последние `limit` ошибок, старое вытесняется."""

    def __init__(self, limit: int = LIMIT) -> None:
        self._items: deque[Entry] = deque(maxlen=max(1, limit))

    def record(
        self,
        exc: BaseException,
        *,
        where: str = "",
        now: datetime | None = None,
    ) -> Entry:
        moment = now or datetime.now(UTC)
        entry = Entry(
            ts=moment, kind=type(exc).__name__, where=where, frames=frames_of(exc)
        )
        self._items.appendleft(entry)
        return entry

    def recent(self, limit: int = LIMIT) -> list[Entry]:
        return list(self._items)[: max(1, limit)]

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)
