"""Фоновые циклы: ошибка одного прохода не убивает наблюдение за ботом."""

from __future__ import annotations

import asyncio

import pytest

from cardbot import monitoring, reminders, retention
from cardbot.config import Settings
from cardbot.library import Library


def test_heartbeat_loop_writes_and_survives_disk_error(tmp_path, monkeypatch, caplog):
    calls = {"write": 0, "sleep": 0}
    real_write = monitoring.write_heartbeat

    def sometimes_broken(path):
        calls["write"] += 1
        if calls["write"] == 2:
            raise OSError("disk is full")
        real_write(path)

    async def fake_sleep(seconds):
        calls["sleep"] += 1
        if calls["sleep"] == 2:
            raise asyncio.CancelledError

    monkeypatch.setattr(monitoring, "write_heartbeat", sometimes_broken)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError), caplog.at_level("WARNING"):
        asyncio.run(monitoring.run_heartbeat(tmp_path / "hb.json", interval=0.01))

    assert calls == {"write": 2, "sleep": 2}
    assert "heartbeat write failed" in caplog.text


def test_error_alerts_report_spike_and_survive_failed_send(monkeypatch):
    sleeps = 0
    sends = 0

    async def failing_send(text: str) -> None:
        nonlocal sends
        sends += 1
        raise RuntimeError("admin unavailable")

    async def fake_sleep(seconds):
        nonlocal sleeps
        sleeps += 1
        if sleeps == 2:
            raise asyncio.CancelledError

    spike = monitoring.ErrorSpike()
    for _ in range(monitoring.ERROR_SPIKE_COUNT):
        spike.record()
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(monitoring.run_error_alerts(failing_send, spike, interval=0.01))

    assert sends == 1
    assert spike.count() == 0


def test_reminders_loop_survives_one_failed_pass(monkeypatch):
    calls = {"send": 0, "sleep": 0}

    async def broken_send(bot, app, *, age_hours):
        calls["send"] += 1
        raise RuntimeError("database busy")

    async def fake_sleep(seconds):
        calls["sleep"] += 1
        raise asyncio.CancelledError

    monkeypatch.setattr(reminders, "send_reminders", broken_send)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(reminders.run_reminders(object(), object(), interval=0.01))

    assert calls == {"send": 1, "sleep": 1}


def test_retention_loop_survives_one_failed_pass(tmp_path, monkeypatch):
    settings = Settings(data_dir=tmp_path / "data", bot_username="carouselbot")
    library = Library(settings.db_path)
    calls = {"purge": 0, "sleep": 0}

    def broken_purge(passed_library, passed_settings):
        calls["purge"] += 1
        raise RuntimeError("disk disconnected")

    async def fake_sleep(seconds):
        calls["sleep"] += 1
        raise asyncio.CancelledError

    monkeypatch.setattr(retention, "purge_all", broken_purge)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(retention.run_retention(library, settings, interval=0.01))

    assert calls == {"purge": 1, "sleep": 1}
