from __future__ import annotations

from datetime import UTC, datetime

from cardbot import admin
from cardbot.audit import AuditLog
from cardbot.bot import admin_screen
from cardbot.library import Library
from cardbot.metrics import Metrics
from cardbot.payments import Payments
from cardbot.quota import QuotaStore
from cardbot.referral import Referrals

NOW = datetime(2026, 11, 30, 12, tzinfo=UTC)


def _app(tmp_path):
    db = tmp_path / "bot.sqlite3"
    return type(
        "FakeApp",
        (),
        {
            "settings": type(
                "S",
                (),
                {
                    "db_path": db,
                    "admin_ids": {1},
                    "free_daily_limit": 5,
                    "pro_days": 30,
                },
            )(),
            "quota": QuotaStore(db, free_limit=5, pro_limit=200),
            "library": Library(db),
            "payments": Payments(db),
            "referrals": Referrals(db),
            "metrics": Metrics(db),
            "audit": AuditLog(db),
        },
    )()


def test_record_and_recent_roundtrip(tmp_path):
    log = AuditLog(tmp_path / "a.sqlite3")
    log.record(1, "pro", 42, "до 30.12.2026", now=NOW)
    log.record(2, "forget", 7, now=NOW)

    entries = log.recent(10)

    assert entries[0].action == "forget"
    assert entries[0].target == 7
    assert entries[1].line().endswith("1 выдал PRO → 42 (до 30.12.2026)")


def test_admin_action_is_recorded_with_actor(tmp_path):
    app = _app(tmp_path)
    parts = "adm:do:pro:42".split(":")

    admin_screen(app, parts, actor=1)

    entry = app.audit.recent(1)[0]
    assert entry.admin_id == 1
    assert entry.action == "pro"
    assert entry.target == 42


def test_no_actor_means_no_record(tmp_path):
    app = _app(tmp_path)

    admin_screen(app, "adm:do:reset:42".split(":"))

    assert app.audit.recent(5) == []


def test_audit_screen_shows_entries(tmp_path):
    app = _app(tmp_path)
    app.audit.record(1, "reset", 42, now=NOW)

    screen = admin.audit(app)

    assert "📜 Журнал действий" in screen.text
    assert "выдал PRO" not in screen.text
    assert "сбросил день" in screen.text
    assert "42" in screen.text


def test_audit_screen_is_empty_friendly(tmp_path):
    app = _app(tmp_path)

    screen = admin.audit(app)

    assert "Пока пусто" in screen.text
