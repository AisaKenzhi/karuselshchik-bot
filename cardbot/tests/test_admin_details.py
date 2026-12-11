"""Детали админ-экранов: пустые состояния, помощники форматирования, очередь модерации."""

from __future__ import annotations

from datetime import UTC, datetime

from cardbot import admin
from cardbot.config import Settings
from cardbot.moderation import Moderation
from cardbot.service import App


def _app(tmp_path) -> App:
    return App.from_settings(
        Settings(bot_token="x", data_dir=tmp_path / "d", admin_ids="42")
    )


def test_uptime_and_human_size_formatting(monkeypatch):
    # _STARTED подменяем целым: иначе разность float с дробным хвостом времени
    # импорта даёт 119.999… секунд вместо 120 и тест флапает «1 мин»/«2 мин».
    monkeypatch.setattr(admin, "_STARTED", 10_000)
    monkeypatch.setattr(admin.time, "monotonic", lambda: admin._STARTED + 90061)
    assert admin.uptime() == "1 д 1 ч 1 мин"
    monkeypatch.setattr(admin.time, "monotonic", lambda: admin._STARTED + 3700)
    assert admin.uptime() == "1 ч 1 мин"
    monkeypatch.setattr(admin.time, "monotonic", lambda: admin._STARTED + 120)
    assert admin.uptime() == "2 мин"

    assert admin.human_size(512) == "512 Б"
    assert admin.human_size(1536) == "1.5 КБ"
    assert admin.human_size(2 * 1024**2) == "2.0 МБ"
    assert admin.human_size(3 * 1024**3) == "3.0 ГБ"


def test_speed_screen_empty_and_with_measurements(tmp_path):
    app = _app(tmp_path)
    assert "Замеров пока нет" in admin.speed(app).text

    app.metrics.timing("render", 120)
    app.metrics.timing("render", 240)

    text = admin.speed(app).text
    assert "рендер карусели" in text or "render" in text
    assert "2 шт" in text and "p50" in text and "p95" in text


def test_invites_screen_has_honest_empty_state(tmp_path):
    app = _app(tmp_path)

    assert "Пока никто никого не пригласил" in admin.invites(app).text


def test_users_screen_empty_state(tmp_path):
    app = _app(tmp_path)

    screen = admin.users(app, 0)

    assert "Пока никто не писал боту" in screen.text
    assert "стр. 1 из 1" in screen.text


def test_search_screens_for_miss_and_hit(tmp_path):
    app = _app(tmp_path)
    app.quota.touch(7, "kenzhe", now=datetime(2026, 11, 30, tzinfo=UTC))

    miss = admin.search(app, "никого-тут-нет")
    assert "никого не нашёл" in miss.text

    hit = admin.search(app, "kenzhe")
    assert "нашлось 1" in hit.text
    assert "@kenzhe" in hit.text
    assert "30.11.2026" in hit.text
    assert any(
        button.data == "adm:user:7"
        for row in hit.rows
        for button in row
    )


def test_user_card_shows_payment_pro_deadline_and_ban(tmp_path):
    app = _app(tmp_path)
    until = app.quota.extend_pro(7, 10)  # от настоящего сейчас: дата-таймбомба вынесла тест 11.12.2026
    app.payments.record("charge-7", 7, 100, 30)
    app.quota.ban(7, "спам")

    screen = admin.user_card(app, 7)

    assert "💎 PRO" in screen.text
    assert until.astimezone(UTC).strftime("%d.%m.%Y %H:%M") in screen.text
    assert "Последняя оплата: 100 ⭐ / 30 дн." in screen.text
    assert "🚫 Забанен: спам" in screen.text
    callbacks = {button.data for row in screen.rows for button in row}
    assert "adm:do:unban:7" in callbacks


def test_moderation_screen_lists_pending_reports_and_blocked_themes(tmp_path):
    app = _app(tmp_path)
    mod = Moderation(app.settings.db_path)
    report_id = mod.report(17, 7, "нечестные цифры")
    mod.block_theme("neon", "нечитаемый контраст")

    screen = admin.moderation(app)

    assert f"#{report_id} · карусель 17" in screen.text
    assert "нечестные цифры" in screen.text
    assert "neon" in screen.text
    callbacks = {button.data for row in screen.rows for button in row}
    assert f"adm:modhide:{report_id}:17" in callbacks
    assert f"adm:modok:{report_id}" in callbacks


def test_system_screen_reports_existing_backup_and_cached_model(tmp_path):
    app = _app(tmp_path)
    backups = app.settings.data_dir / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    (backups / "cardbot-20261210-120000.sqlite3.gz").write_bytes(b"gz")
    models = app.settings.data_dir / "models"
    models.mkdir(parents=True, exist_ok=True)
    (models / "small-model.bin").write_bytes(b"x" * 2048)

    text = admin.system(app).text

    assert "бэкапов нет" not in text
    assert "1 файл" in text
    assert "small» 2.0 КБ в кэше" in text


def test_formatting_helpers_cover_invalid_values_and_plural_forms(tmp_path):
    assert admin._moment("не дата") == "не дата"
    assert admin._day("не дата") == "не дата"
    assert admin._mtime(tmp_path / "missing") == "?"
    assert admin._percent(1, 0) == "0%"
    assert admin._avg(10, 0) == "0"
    assert admin._files(1) == "1 файл"
    assert admin._files(2) == "2 файла"
    assert admin._files(5) == "5 файлов"
    assert admin._files(11) == "11 файлов"
    assert admin._files(22) == "22 файла"
