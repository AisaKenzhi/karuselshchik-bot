"""Очередь, таймауты и антишторм для тяжёлых задач, повторы запросов к Telegram."""

from __future__ import annotations

import asyncio
import fcntl
import os
import time
from collections import deque
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any, TextIO

from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.exceptions import TelegramNetworkError, TelegramRetryAfter

from .errors import CardBotError


class Overloaded(CardBotError):
    """Нет свободных слотов, очередь полна или у человека уже идёт задача."""

    user_text = "Слишком много запросов — бот перегружен. Попробуй через пару минут."

    def __init__(self, reason: str, waiting: int = 0) -> None:
        super().__init__(reason)
        self.reason = reason
        self.waiting = waiting


class Guard:
    """Семафор на тяжёлые задачи, замок на пользователя и ограничение частоты.

    Кружок на CPU идёт около минуты, поэтому одновременно их может быть один-два:
    иначе все ждут втрое дольше и Telegram успевает уронить соединение.
    """

    def __init__(
        self,
        *,
        slots: int = 2,
        queue: int = 4,
        per_minute: int = 10,
        task_timeout: float = 240.0,
        clock=time.monotonic,
    ) -> None:
        self.slots = max(1, slots)
        self.queue = max(0, queue)
        self.per_minute = max(1, per_minute)
        self.task_timeout = task_timeout
        self._sem = asyncio.Semaphore(self.slots)
        self._locks: dict[int, asyncio.Lock] = {}
        self._recent: dict[int, deque[float]] = {}
        self._waiting = 0
        self._clock = clock

    @property
    def waiting(self) -> int:
        """Сколько задач ждут свободный слот прямо сейчас."""
        return self._waiting

    def busy(self, user_id: int) -> bool:
        lock = self._locks.get(user_id)
        return lock is not None and lock.locked()

    def check_rate(self, user_id: int) -> float:
        """0 — можно; иначе через сколько секунд повторить."""
        now = self._clock()
        recent = self._recent.setdefault(user_id, deque())
        while recent and now - recent[0] > 60:
            recent.popleft()
        if len(recent) >= self.per_minute:
            return max(1.0, round(60 - (now - recent[0]), 1))
        recent.append(now)
        return 0.0

    @asynccontextmanager
    async def heavy(self, user_id: int) -> AsyncIterator[None]:
        """Пускает к тяжёлой работе по очереди, с таймаутом и освобождением слота."""
        if self.busy(user_id):
            raise Overloaded("same-user", self._waiting)
        if self._waiting >= self.queue:
            raise Overloaded("queue", self._waiting)
        lock = self._locks.setdefault(user_id, asyncio.Lock())
        async with lock:
            self._waiting += 1
            try:
                await self._sem.acquire()
            finally:
                self._waiting -= 1
            try:
                async with asyncio.timeout(self.task_timeout):
                    yield
            finally:
                self._sem.release()
        if not lock.locked():
            self._locks.pop(user_id, None)


class RetryingSession(AiohttpSession):
    """Повторяет запросы к Telegram при 429 и сетевых сбоях.

    aiogram сам не повторяет: без этого один `429 Too Many Requests` или
    минутный обрыв сети теряет отправку альбома целиком.
    """

    attempts: int = 3

    async def make_request(
        self, bot: Any, method: Any, timeout: int | None = None
    ) -> Any:
        delay = 1.0
        for attempt in range(1, self.attempts + 1):
            try:
                return await super().make_request(bot, method, timeout=timeout)
            except TelegramRetryAfter as exc:
                if attempt == self.attempts:
                    raise
                await asyncio.sleep(max(0.0, float(exc.retry_after)))
            except TelegramNetworkError:
                if attempt == self.attempts:
                    raise
                await asyncio.sleep(delay)
                delay *= 2
        raise AssertionError("unreachable")


@contextmanager
def single_instance(path: Path) -> Iterator[None]:
    """Не даёт запустить второй бот на той же базе.

    Два процесса с одним sqlite и одним и тем же токеном Telegram — это двойные
    ответы, гонки лимитов и трудные для разбора ошибки. Блокировка снимается
    сама, когда процесс умирает.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    handle: TextIO = path.open("a+")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError(
                f"уже запущен другой экземпляр бота (блокировка {path})"
            ) from exc
        handle.seek(0)
        handle.truncate()
        handle.write(str(os.getpid()))
        handle.flush()
        yield
    finally:
        handle.close()
