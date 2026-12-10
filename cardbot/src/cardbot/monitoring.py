"""R8.6: мониторинг — heartbeat бота, внешний watchdog, алерты админу.

Бот не может заметить собственную смерть, поэтому конструкция двухслойная:
бот пишет heartbeat-файл каждые 30 секунд, а отдельный процесс-watchdog
(scripts/watchdog.py под systemd-таймером) проверяет свежесть и шлёт алерт
в личку админу напрямую через Bot API. Спайк ошибок бот может заметить сам.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable
from pathlib import Path

log = logging.getLogger(__name__)

HEARTBEAT_INTERVAL = 30.0
STALE_AFTER = 600.0  # «молчит 10 минут»
ERROR_SPIKE_COUNT = 10  # ошибок за окно
ERROR_SPIKE_WINDOW = 600.0


def write_heartbeat(path: Path, *, now: float | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"ts": now if now is not None else time.time()}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload))
    tmp.replace(path)  # атомарно: watchdog не читает половинку


def heartbeat_age(path: Path, *, now: float | None = None) -> float | None:
    """Возраст heartbeat в секундах; None — файла нет или он битый."""
    try:
        payload = json.loads(path.read_text())
        ts = float(payload["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return (now if now is not None else time.time()) - ts


def watchdog_verdict(
    path: Path, *, now: float | None = None, stale_after: float = STALE_AFTER
) -> str | None:
    """Вердикт watchdog: текст алерта или None, если всё живо."""
    age = heartbeat_age(path, now=now)
    if age is None:
        return "heartbeat-файл отсутствует или битый — бот либо не стартовал, либо умер"
    if age > stale_after:
        minutes = int(age // 60)
        return f"бот молчит уже {minutes} мин — heartbeat не обновлялся"
    return None


async def run_heartbeat(path: Path, *, interval: float = HEARTBEAT_INTERVAL) -> None:
    """Фоновая задача бота: отметки о жизни."""
    while True:
        try:
            write_heartbeat(path)
        except OSError as exc:
            log.warning("heartbeat write failed: %s", exc)
        await asyncio.sleep(interval)


class WatchdogState:
    """Состояние инцидента: алерт шлём один раз, пока бот не оживёт."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def alerted(self) -> bool:
        return self.path.exists()

    def mark_alerted(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("alerted")

    def clear(self) -> None:
        self.path.unlink(missing_ok=True)


def watchdog_check(
    heartbeat: Path,
    state: WatchdogState,
    *,
    now: float | None = None,
    stale_after: float = STALE_AFTER,
) -> str | None:
    """Один проход watchdog: алерт один раз на инцидент, сброс при оживлении."""
    verdict = watchdog_verdict(heartbeat, now=now, stale_after=stale_after)
    if verdict is not None:
        if state.alerted():
            return None  # уже сообщили — не спамим
        state.mark_alerted()
        return verdict
    state.clear()  # жив — инцидент закрыт, следующий падение снова сообщит
    return None


class ErrorSpike:
    """Счётчик ошибок бота: спайк за окно — повод написать админу."""

    def __init__(self) -> None:
        self._events: list[float] = []

    def record(self, *, now: float | None = None) -> None:
        self._events.append(now if now is not None else time.time())

    def count(self, *, now: float | None = None, window: float = ERROR_SPIKE_WINDOW) -> int:
        moment = now if now is not None else time.time()
        self._events = [ts for ts in self._events if moment - ts <= window]
        return len(self._events)

    def spiking(self, *, now: float | None = None) -> bool:
        return self.count(now=now) >= ERROR_SPIKE_COUNT

    def reset(self) -> None:
        self._events.clear()


async def run_error_alerts(
    send: Callable[[str], Awaitable[None]],
    spike: ErrorSpike,
    *,
    interval: float = 600.0,
) -> None:
    """Раз в interval: если за окно был спайк ошибок — алерт админу (и сброс)."""
    while True:
        await asyncio.sleep(interval)
        if spike.spiking():
            count = spike.count()
            spike.reset()
            try:
                await send(f"⚠️ У бота спайк ошибок: {count} за последние 10 минут.")
            except Exception as exc:  # noqa: BLE001 - алерт не должен убивать задачу
                log.warning("error-spike alert failed: %s", exc)
