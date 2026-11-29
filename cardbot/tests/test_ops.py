from __future__ import annotations

import gzip
from datetime import UTC, datetime, timedelta

import pytest

from cardbot.backup import backup_database, prune_backups
from cardbot.healthcheck import check
from cardbot.metrics import CAROUSEL, Metrics, format_stats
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
