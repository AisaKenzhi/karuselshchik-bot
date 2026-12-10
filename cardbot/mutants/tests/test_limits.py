from __future__ import annotations

import asyncio

import pytest
from aiogram.exceptions import TelegramNetworkError, TelegramRetryAfter
from aiogram.methods import GetMe

from cardbot.limits import Guard, Overloaded, RetryingSession


def test_guard_runs_slots_in_parallel_and_queues_the_rest():
    async def scenario() -> None:
        guard = Guard(slots=2, queue=4)
        inside: list[int] = []
        release = asyncio.Event()

        async def job(user: int) -> None:
            async with guard.heavy(user):
                inside.append(user)
                await release.wait()

        tasks = [asyncio.create_task(job(user)) for user in (1, 2)]
        await asyncio.sleep(0.05)
        assert sorted(inside) == [1, 2]
        third = asyncio.create_task(job(3))
        await asyncio.sleep(0.05)
        assert third.done() is False
        release.set()
        await asyncio.gather(*tasks, third)
        assert sorted(inside) == [1, 2, 3]

    asyncio.run(scenario())


def test_guard_rejects_same_user_second_job():
    async def scenario() -> None:
        guard = Guard(slots=2)
        release = asyncio.Event()

        async def job() -> None:
            async with guard.heavy(7):
                await release.wait()

        task = asyncio.create_task(job())
        await asyncio.sleep(0.02)
        with pytest.raises(Overloaded) as caught:
            async with guard.heavy(7):
                pass
        assert caught.value.reason == "same-user"
        release.set()
        await task

    asyncio.run(scenario())


def test_guard_rejects_when_queue_is_full():
    async def scenario() -> None:
        guard = Guard(slots=1, queue=1)
        release = asyncio.Event()

        async def job(user: int) -> None:
            async with guard.heavy(user):
                await release.wait()

        first = asyncio.create_task(job(1))
        await asyncio.sleep(0.02)
        second = asyncio.create_task(job(2))
        await asyncio.sleep(0.02)
        with pytest.raises(Overloaded) as caught:
            async with guard.heavy(3):
                pass
        assert caught.value.reason == "queue"
        assert caught.value.waiting == 1
        release.set()
        await asyncio.gather(first, second)

    asyncio.run(scenario())


def test_guard_timeout_releases_the_slot():
    async def scenario() -> None:
        guard = Guard(slots=1, task_timeout=0.05)
        with pytest.raises(TimeoutError):
            async with guard.heavy(1):
                await asyncio.sleep(1)
        async with guard.heavy(2):
            pass

    asyncio.run(scenario())


def test_rate_limit_counts_per_minute_and_frees_the_slot():
    clock = [0.0]
    guard = Guard(per_minute=2, clock=lambda: clock[0])
    assert guard.check_rate(7) == 0.0
    clock[0] = 10
    assert guard.check_rate(7) == 0.0
    clock[0] = 20
    wait = guard.check_rate(7)
    assert 39 <= wait <= 40
    clock[0] = 61
    assert guard.check_rate(7) == 0.0
    assert guard.check_rate(8) == 0.0


def test_retry_session_repeats_on_retry_after(monkeypatch):
    session = RetryingSession.__new__(RetryingSession)
    session.attempts = 3
    calls: list[int] = []
    sleeps: list[float] = []

    async def fake_super(self, bot, method, timeout=None):
        calls.append(1)
        if len(calls) < 3:
            raise TelegramRetryAfter(
                method=GetMe(), message="Too Many Requests", retry_after=3
            )
        return "ok"

    async def fake_sleep(delay: float) -> None:
        sleeps.append(delay)

    monkeypatch.setattr("aiogram.client.session.aiohttp.AiohttpSession.make_request", fake_super)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    result = asyncio.run(session.make_request(bot=None, method=GetMe()))  # type: ignore[arg-type]
    assert result == "ok"
    assert len(calls) == 3
    assert sleeps == [3.0, 3.0]


def test_retry_session_gives_up_after_attempts(monkeypatch):
    session = RetryingSession.__new__(RetryingSession)
    session.attempts = 2
    calls: list[int] = []

    async def fake_super(self, bot, method, timeout=None):
        calls.append(1)
        raise TelegramNetworkError(method=GetMe(), message="network is down")

    async def fake_sleep(delay: float) -> None:
        return None

    monkeypatch.setattr("aiogram.client.session.aiohttp.AiohttpSession.make_request", fake_super)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    with pytest.raises(TelegramNetworkError):
        asyncio.run(session.make_request(bot=None, method=GetMe()))  # type: ignore[arg-type]
    assert len(calls) == 2
