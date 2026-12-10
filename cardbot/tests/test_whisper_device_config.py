"""Регрессия: WHISPER_DEVICE должен реально парситься из окружения.

Поймано после первого коммита R5.6: поле объявили, а в from_env забыли —
тест теперь не даёт объявленной настройке остаться мёртвой.
"""

import os

from cardbot.config import Settings


def test_whisper_device_from_env(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "x")
    monkeypatch.setenv("BOT_USERNAME", "testbot")
    monkeypatch.setenv("WHISPER_DEVICE", "cuda")
    assert Settings.from_env().whisper_device == "cuda"


def test_whisper_device_default(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "x")
    monkeypatch.setenv("BOT_USERNAME", "testbot")
    monkeypatch.delenv("WHISPER_DEVICE", raising=False)
    assert Settings.from_env().whisper_device == "cpu"
