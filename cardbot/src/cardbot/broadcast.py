"""Рассылка по пользователям: пауза между сообщениями, стоп и честный отчёт.

Сеть и Telegram сюда не входят: `run` принимает функцию отправки, поэтому
рассылка проверяется тестами без бота. Сбой одного адресата не мешает остальным
и попадает в отчёт как `failed`.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import dataclass

log = logging.getLogger(__name__)

Send = Callable[[int, str], Awaitable[object]]
Sleep = Callable[[float], Awaitable[None]]

PAUSE = 0.05
MAX_TEXT = 4000


@dataclass
class Report:
    sent: int = 0
    failed: int = 0
    skipped: int = 0
    stopped: bool = False

    @property
    def total(self) -> int:
        return self.sent + self.failed + self.skipped

    def line(self) -> str:
        tail = " · остановлено" if self.stopped else ""
        return f"Отправлено {self.sent}, не дошло {self.failed}{tail}"


class Broadcast:
    """Общая кнопка «стоп» для одной рассылки."""

    def __init__(self) -> None:
        self._stop = False

    def start(self) -> None:
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    @property
    def stopped(self) -> bool:
        return self._stop


def check_text(text: str) -> str:
    """Обрезает и проверяет текст один раз — до отправки первому адресату."""
    prepared = (text or "").strip()
    if not prepared:
        raise ValueError("пустая рассылка")
    return prepared[:MAX_TEXT]


async def run(
    text: str,
    recipients: Iterable[int],
    send: Send,
    *,
    broadcast: Broadcast | None = None,
    pause: float = PAUSE,
    skip: Iterable[int] = (),
    sleep: Sleep | None = None,
) -> Report:
    """Шлёт `text` по списку; остановка и сбои отражаются в отчёте."""
    prepared = check_text(text)
    control = broadcast or Broadcast()
    skip_set = set(skip)
    pause_fn = sleep or asyncio.sleep
    report = Report()
    for user_id in recipients:
        if control.stopped:
            report.stopped = True
            break
        if user_id in skip_set:
            report.skipped += 1
            continue
        try:
            await send(user_id, prepared)
            report.sent += 1
        except Exception:  # noqa: BLE001 - один сбой не должен валить рассылку
            report.failed += 1
            log.warning("рассылка: не дошло до %s", user_id, exc_info=True)
        if pause > 0:
            await pause_fn(pause)
    return report
