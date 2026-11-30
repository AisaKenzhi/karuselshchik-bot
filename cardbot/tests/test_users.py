from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from cardbot import admin
from cardbot.quota import PRO, QuotaStore


@pytest.fixture
def store(tmp_path):
    return QuotaStore(tmp_path / "q.sqlite3", free_limit=5, pro_limit=200)


NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


def test_touch_remembers_nick_and_first_day(store):
    store.touch(10, "ivan", now=NOW)
    assert store.username(10) == "ivan"
    assert store.first_seen(10) == "2026-11-29"


def test_touch_keeps_first_day_but_updates_nick(store):
    store.touch(10, "ivan", now=NOW)
    store.touch(10, "ivan_new", now=NOW + timedelta(days=5))
    assert store.username(10) == "ivan_new"
    assert store.first_seen(10) == "2026-11-29"


def test_touch_does_not_downgrade_pro(store):
    store.extend_pro(10, 30, now=NOW)
    store.touch(10, "ivan", now=NOW)
    assert store.plan(10) == PRO


def test_touch_without_nick_keeps_row(store):
    store.touch(10, None, now=NOW)
    assert store.username(10) is None
    assert store.first_seen(10) == "2026-11-29"


def test_search_by_id_and_prefix(store):
    store.touch(123456789, "ivan", now=NOW)
    store.touch(987654321, "olga", now=NOW)

    assert store.search("123456789") == [(123456789, "ivan")]
    assert store.search("123456") == [(123456789, "ivan")]


def test_search_by_username_ignores_case_and_at(store):
    store.touch(1, "IvanPetrov", now=NOW)
    store.touch(2, "olga", now=NOW)

    assert store.search("ivan") == [(1, "IvanPetrov")]
    assert store.search("@IVAN") == [(1, "IvanPetrov")]
    assert store.search("petrov") == [(1, "IvanPetrov")]


def test_search_by_registration_date(store):
    store.touch(1, "ivan", now=NOW)
    store.touch(2, "olga", now=NOW + timedelta(days=1))

    assert store.search("29.11.2026") == [(1, "ivan")]
    assert store.search("2026-11-30") == [(2, "olga")]


def test_search_finds_user_who_only_spent_quota(store):
    store.consume(5, NOW)
    assert store.search("5")[0][0] == 5


def test_search_escapes_like_wildcards(store):
    store.touch(1, "ivan", now=NOW)
    store.touch(2, "a_b", now=NOW)

    assert store.search("a_") == [(2, "a_b")]
    assert store.search("%") == []


def test_search_empty_query_is_empty(store):
    store.touch(1, "ivan", now=NOW)
    assert store.search("   ") == []


def test_search_respects_limit(store):
    for user_id in range(1, 20):
        store.touch(user_id, "ivan", now=NOW)
    assert len(store.search("ivan", limit=5)) == 5


def _fake_app(tmp_path, store):
    return type(
        "FakeApp",
        (),
        {"quota": store, "settings": type("S", (), {"admin_ids": {1}})()},
    )()


def test_admin_search_screen_lists_matches(tmp_path, store):
    store.touch(1, "ivan", now=NOW)
    screen = admin.search(_fake_app(tmp_path, store), "ivan")

    assert "1" in screen.text and "@ivan" in screen.text
    assert any(button.data == "adm:user:1" for row in screen.rows for button in row)


def test_admin_search_screen_reports_nothing_found(tmp_path, store):
    screen = admin.search(_fake_app(tmp_path, store), "nobody")

    assert "никого не нашёл" in screen.text


def test_admin_user_card_shows_nick_and_first_day(tmp_path, store):
    store.touch(1, "ivan", now=NOW)
    app = _fake_app(tmp_path, store)
    app.library = type("L", (), {"count": lambda self, uid: 0})()
    app.payments = type("P", (), {"last": lambda self, uid: None})()
    app.referrals = type("R", (), {"invited": lambda self, uid: 0})()

    screen = admin.user_card(app, 1)

    assert "@ivan" in screen.text
    assert "29.11.2026" in screen.text
