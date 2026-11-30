from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from types import SimpleNamespace

from cardbot.export import users_csv
from cardbot.payments import Payments
from cardbot.quota import QuotaStore

NOW = datetime(2026, 11, 30, 12, tzinfo=UTC)


def _app(tmp_path):
    db = tmp_path / "bot.sqlite3"
    quota = QuotaStore(db, free_limit=5, pro_limit=200)
    payments = Payments(db)
    quota.consume(10, now=NOW)
    quota.consume(20, now=NOW)
    quota.extend_pro(20, 30, now=NOW)
    payments.record("charge-1", 20, 75, 30, now=NOW)
    return SimpleNamespace(quota=quota, payments=payments)


def _rows(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text.lstrip("\ufeff")), delimiter=";"))


def test_csv_has_bom_and_semicolon_header(tmp_path):
    text = users_csv(_app(tmp_path))

    assert text.startswith("\ufeff")
    assert _rows(text)[0] == [
        "user_id",
        "plan",
        "first_day",
        "used_today",
        "limit_today",
        "stars",
        "payments",
    ]


def test_csv_lists_every_user_with_payments(tmp_path):
    rows = _rows(users_csv(_app(tmp_path)))
    body = {row[0]: row for row in rows[1:]}

    assert set(body) == {"10", "20"}
    assert body["10"][1] == "free"
    assert body["10"][3] == "1"
    assert body["10"][4] == "5"
    assert body["20"][1] == "pro"
    assert body["20"][5] == "75"
    assert body["20"][6] == "1"
    assert body["20"][2] == NOW.date().isoformat()
