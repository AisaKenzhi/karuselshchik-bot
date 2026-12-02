from __future__ import annotations

import gzip
from datetime import UTC, datetime, timedelta

import pytest

from cardbot import admin
from cardbot.backup import backup_database, prune_backups
from cardbot.cards.themes import THEMES
from cardbot.healthcheck import check
from cardbot.metrics import CAROUSEL, Metrics, format_stats
from cardbot.quota import PRO
from cardbot.service import App

NOW = datetime(2026, 11, 29, 12, tzinfo=UTC)


def _app(tmp_path) -> App:
    from cardbot.config import Settings

    return App.from_settings(Settings(bot_token="x", data_dir=tmp_path))


def test_backup_is_readable_and_prunes(tmp_path):
    app = _app(tmp_path)
    app.quota.consume(1)
    folder = tmp_path / "backups"

    for day in range(9):
        backup_database(app.settings.db_path, folder, keep=3, now=NOW + timedelta(days=day))

    files = sorted(folder.glob("cardbot-*.sqlite3.gz"))
    assert len(files) == 3
    with gzip.open(files[-1], "rb") as handle:
        payload = handle.read()
    assert payload.startswith(b"SQLite format 3")


def test_backup_needs_existing_database(tmp_path):
    with pytest.raises(FileNotFoundError):
        backup_database(tmp_path / "nope.sqlite3", tmp_path / "b")


def test_prune_requires_positive_keep(tmp_path):
    with pytest.raises(ValueError):
        prune_backups(tmp_path, keep=0)


def test_metrics_count_and_format(tmp_path):
    metrics = Metrics(tmp_path / "bot.db")
    metrics.bump(CAROUSEL)
    metrics.bump(CAROUSEL, 2)
    assert metrics.value(CAROUSEL) == 3
    assert metrics.snapshot() == {CAROUSEL: 3}
    text = format_stats(metrics.snapshot(), payments=4, pro=2, free=5)
    assert "Карусели: 3" in text
    assert "Оплат: 4" in text


def test_metrics_speeds_are_p50_and_p95(tmp_path):
    metrics = Metrics(tmp_path / "bot.db")
    for ms in (100, 200, 300, 400):
        metrics.timing("render", ms)
    metrics.timing("render", 5000)

    stats = metrics.speeds(7)["render"]

    assert stats["count"] == 5
    assert stats["p50"] == 300
    assert stats["p95"] == 5000
    assert stats["max"] == 5000


def test_metrics_speeds_ignore_old_days_and_other_kinds(tmp_path):
    metrics = Metrics(tmp_path / "bot.db")
    metrics.timing("render", 100, day="2020-01-01")
    metrics.timing("render", 200)
    metrics.timing("circle", 900)

    data = metrics.speeds(7)

    assert data["render"] == {"count": 1, "p50": 200, "p95": 200, "max": 200}
    assert data["circle"]["count"] == 1


def test_healthcheck_reports_missing_and_broken_data(tmp_path):
    assert check(tmp_path / "nope")
    assert check(tmp_path)
    app = _app(tmp_path)
    app.quota.consume(1)
    assert check(tmp_path) == []

    broken = tmp_path / "broken"
    broken.mkdir()
    (broken / "cardbot.sqlite3").write_bytes(b"not a database")
    assert check(broken)


def test_forget_user_removes_personal_data(tmp_path):
    app = _app(tmp_path)
    other = _app(tmp_path / "other")
    app.quota.consume(7)
    code = app.referrals.ensure_code(7, 7)
    app.referrals.activate(code.code, 8)
    app.payments.record("charge-7", 7, 100, 30)
    folder = app.library_dir / "7" / "deck"
    folder.mkdir(parents=True)
    (folder / "01.png").write_bytes(b"png")
    app.library.add(7, "Моя карусель", "minimal", ["f1"], dir=str(folder))
    app.library.add(8, "Чужая карусель", "dark", ["f2"])
    app.quota.set_plan(8, "pro")

    app.forget_user(7)

    assert app.quota.peek(7).used == 0
    assert app.library.recent(7, 10) == []
    assert app.referrals.invited(7) == 0
    assert app.payments.last(7) is None
    assert not folder.exists()

    assert [item.title for item in app.library.recent(8, 10)] == ["Чужая карусель"]
    assert app.quota.plan(8) == "pro"
    assert other.quota.peek(9).plan == "free"


def test_forget_keeps_other_users_files(tmp_path):
    app = _app(tmp_path)
    mine = app.library_dir / "1" / "a"
    mine.mkdir(parents=True)
    (mine / "01.png").write_bytes(b"png")
    app.library.add(1, "моя", "minimal", ["f"], dir=str(mine))
    theirs = app.library_dir / "2" / "b"
    theirs.mkdir(parents=True)
    (theirs / "01.png").write_bytes(b"png")
    app.library.add(2, "их", "dark", ["g"], dir=str(theirs))

    app.forget_user(1)

    assert not mine.exists()
    assert theirs.exists()


def _admin_app(tmp_path) -> App:
    from cardbot.config import Settings

    return App.from_settings(
        Settings(bot_token="x", data_dir=tmp_path, admin_ids="42")
    )


def test_admin_overview_reports_users_actions_and_money(tmp_path):
    app = _admin_app(tmp_path)
    assert admin.is_admin(app, 42) is True
    assert admin.is_admin(app, 7) is False

    app.quota.consume(1)
    app.quota.consume(2)
    app.quota.extend_pro(2, 30)
    app.payments.record("ch-1", 2, 100, 30)

    screen = admin.overview(app)
    assert "Пользователей: 2" in screen.text
    assert "PRO 1" in screen.text
    assert "действий 2" in screen.text
    assert "Оплаты: 1 на 100 ⭐" in screen.text
    assert any(button.data == "adm:users:0" for row in screen.rows for button in row)


def test_admin_users_page_paginates_without_repeats(tmp_path):
    app = _admin_app(tmp_path)
    for user_id in range(1, 11):
        app.quota.consume(user_id)

    first, second = admin.users(app, 0), admin.users(app, 1)
    assert "стр. 1 из 2" in first.text
    assert "стр. 2 из 2" in second.text

    def shown(screen):
        return {
            button.data
            for row in screen.rows
            for button in row
            if button.data.startswith("adm:user:")
        }

    assert len(shown(first)) == admin.USERS_PER_PAGE
    assert shown(first).isdisjoint(shown(second))
    assert "adm:users:1" in {button.data for row in first.rows for button in row}


def test_admin_actions_grant_pro_and_reset_day(tmp_path):
    app = _admin_app(tmp_path)
    for _ in range(3):
        app.quota.consume(5)
    assert "3 из 5" in admin.user_card(app, 5).text

    until = admin.grant_pro(app, 5, days=10)
    assert until > datetime.now(UTC)
    assert app.quota.plan(5) == PRO
    assert "💎 PRO" in admin.user_card(app, 5).text

    admin.clear_day(app, 5)
    assert app.quota.used_today(5) == 0


def test_admin_system_lists_configuration_and_themes(tmp_path):
    app = _admin_app(tmp_path)
    text = admin.system(app).text
    assert "Python" in text
    assert "лимит бесплатно: 5/день" in text
    assert all(theme.name in text for theme in THEMES.values())


def test_admin_money_lists_recent_payments(tmp_path):
    app = _admin_app(tmp_path)
    app.payments.record("ch-9", 3, 100, 30)
    text = admin.money(app).text
    assert "Оплат: 1 · звёзд: 100 ⭐" in text
    assert "100 ⭐ / 30 дн." in text


def test_store_connection_is_closed_after_with(tmp_path):
    import sqlite3

    app = _app(tmp_path)
    conn = app.payments._connect()
    with conn:
        conn.execute("SELECT 1").fetchone()
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_regular_use_leaves_no_open_connections(tmp_path, monkeypatch):
    from cardbot import db

    opened: list = []
    closed: list = []
    original_init = db.ClosingConnection.__init__
    original_close = db.ClosingConnection.close

    def spy_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        opened.append(self)

    def spy_close(self):
        closed.append(self)
        original_close(self)

    monkeypatch.setattr(db.ClosingConnection, "__init__", spy_init)
    monkeypatch.setattr(db.ClosingConnection, "close", spy_close)

    app = _app(tmp_path)
    app.quota.consume(1)
    app.payments.record("ch-open", 1, 100, 30)
    app.referrals.ensure_code(1, 7)
    app.referrals.stats()
    app.metrics.bump(CAROUSEL)
    app.library.totals()

    assert opened
    assert set(map(id, opened)) == set(map(id, closed))


def test_admin_system_reports_whisper_model_state(tmp_path):
    app = _admin_app(tmp_path)
    assert "Модель whisper" in admin.system(app).text
    assert "не скачана" in admin.system(app).text
