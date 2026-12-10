"""Дополнительные экраны и форматтеры админки: пустые состояния и модерация."""

from __future__ import annotations

import time
from datetime import UTC, datetime

from cardbot import admin
from cardbot.config import Settings
from cardbot.moderation import Moderation
from cardbot.service import App


def _app(tmp_path) -> App:
    return App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", admin_ids="42")
    )


def test_uptime_has_minute_hour_and_day_forms(monkeypatch):
    now = time.monotonic()
    monkeypatch.setattr(admin, "_STARTED", now - 5 * 60)
    assert admin.uptime() == "5 мин"

    monkeypatch.setattr(admin, "_STARTED", now - (2 * 3600 + 7 * 60))
    assert admin.uptime() == "2 ч 7 мин"

    monkeypatch.setattr(admin, "_STARTED", now - (86400 + 3 * 3600 + 4 * 60))
    assert admin.uptime() == "1 д 3 ч 4 мин"


def test_speed_and_invites_have_honest_empty_states(tmp_path):
    app = _app(tmp_path)

    assert "Замеров пока нет" in admin.speed(app).text
    assert "Пока никто никого не пригласил" in admin.invites(app).text


def test_flags_screen_accepts_missing_store(tmp_path):
    app = _app(tmp_path)
    app.flags = None

    screen = admin.flags(app)

    assert "Флагов пока нет" in screen.text
    assert screen.rows[-1][0].data == "adm:overview"


def test_user_card_formats_last_payment(tmp_path):
    app = _app(tmp_path)
    moment = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)
    app.payments.record("charge-1", 7, 150, 30, now=moment)

    text = admin.user_card(app, 7).text

    assert "Последняя оплата: 150 ⭐ / 30 дн." in text
    assert "01.12.2026 15:30" in text


def test_money_screen_has_empty_state_and_refund_buttons(tmp_path):
    app = _app(tmp_path)
    assert "Платежей пока не было" in admin.money(app).text

    app.payments.record("charge-2", 7, 150, 30)
    screen = admin.money(app)

    assert "Платежей пока не было" not in screen.text
    assert any(
        button.data == "adm:refund:charge-2"
        for row in screen.rows
        for button in row
    )


def test_moderation_screen_lists_queue_actions_and_blocked_themes(tmp_path):
    app = _app(tmp_path)
    moderation = Moderation(app.settings.db_path)
    report_id = moderation.report(55, 7, "оскорбление")
    moderation.block_theme("dark", "нечитаемая")

    screen = admin.moderation(app)

    assert f"#{report_id} · карусель 55" in screen.text
    assert "оскорбление" in screen.text
    assert "dark" in screen.text
    callbacks = {button.data for row in screen.rows for button in row}
    assert f"adm:modhide:{report_id}:55" in callbacks
    assert f"adm:modok:{report_id}" in callbacks


def test_system_screen_reports_latest_backup_and_cached_model(tmp_path):
    app = _app(tmp_path)
    backups = app.settings.data_dir / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    (backups / "cardbot-20261210-120000.sqlite3.gz").write_bytes(b"gz")
    models = app.settings.data_dir / "models"
    models.mkdir(parents=True, exist_ok=True)
    (models / "small-model.bin").write_bytes(b"model")

    text = admin.system(app).text

    assert "1 файл" in text
    assert "не скачана" not in text
    assert "в кэше" in text


def test_admin_formatters_keep_bad_input_and_zero_denominators_safe(tmp_path):
    assert admin._moment("не дата") == "не дата"
    assert admin._day("32.13.2026") == "32.13.2026"
    assert admin._mtime(tmp_path / "missing") == "?"
    assert admin._percent(5, 0) == "0%"
    assert admin._files(1) == "1 файл"
    assert admin._files(2) == "2 файла"
    assert admin._files(5) == "5 файлов"
    assert admin._files(112) == "112 файлов"
    assert admin._avg(10, 0) == "0"
    assert admin._avg(9, 2) == "4"
