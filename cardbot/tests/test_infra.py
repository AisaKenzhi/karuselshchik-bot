from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from cardbot.config import Settings
from cardbot.limits import single_instance
from cardbot.migrations import SCHEMA_VERSION, current, upgrade


def test_upgrade_sets_schema_version(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    assert upgrade(database) == SCHEMA_VERSION
    assert current(database) == SCHEMA_VERSION


def test_upgrade_is_idempotent(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    upgrade(database)
    upgrade(database)
    assert current(database) == SCHEMA_VERSION


def test_upgrade_refuses_database_from_the_future(tmp_path: Path):
    database = tmp_path / "db.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION + 5}")
    with pytest.raises(RuntimeError) as caught:
        upgrade(database)
    assert "база новее кода" in str(caught.value)


def test_second_instance_is_rejected(tmp_path: Path):
    lock = tmp_path / "bot.lock"
    with single_instance(lock):
        with pytest.raises(RuntimeError) as caught:
            with single_instance(lock):
                pass
    assert "другой экземпляр" in str(caught.value)
    with single_instance(lock):
        pass


def test_settings_validation_reports_every_problem():
    bad = Settings(
        bot_username="плохое имя",
        required_channel="канал-с-дефисом",
        public_base_url="ftp://example.com",
        free_daily_limit=10,
        pro_daily_limit=5,
        max_cards=20,
        min_source_chars=10,
        heavy_slots=0,
        rate_per_minute=0,
        task_timeout_seconds=0,
    )
    with pytest.raises(ValueError) as caught:
        bad.validate()
    text = str(caught.value)
    for name in ("BOT_USERNAME", "REQUIRED_CHANNEL", "PUBLIC_BASE_URL", "PRO_DAILY_LIMIT"):
        assert name in text


def test_default_settings_are_valid():
    assert Settings(bot_username="cardbot").validate()


def test_from_env_reads_numbers_and_rejects_bad_values(monkeypatch):
    monkeypatch.setenv("BOT_USERNAME", "karuselshchik_bot")
    monkeypatch.setenv("PRO_STARS", "150")
    monkeypatch.setenv("FREE_DAILY_LIMIT", "5")
    settings = Settings.from_env()
    assert settings.pro_stars == 150
    monkeypatch.setenv("FREE_DAILY_LIMIT", "много")
    with pytest.raises(ValueError) as caught:
        Settings.from_env()
    assert "FREE_DAILY_LIMIT" in str(caught.value)
