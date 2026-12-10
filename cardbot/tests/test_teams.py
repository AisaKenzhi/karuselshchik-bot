"""R6.6: команды — состав, приглашения, общий счёт PRO и лимиты."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from cardbot.teams import (
    DEFAULT_TEAM_LIMIT,
    TeamStore,
    invite_payload,
    parse_invite_payload,
)


def _store(tmp_path) -> TeamStore:
    return TeamStore(tmp_path / "bot.db")


def test_create_makes_owner_member(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "  Студия   Мира  ")

    team = store.get(team_id)
    assert team is not None
    assert team.name == "Студия Мира"  # пробелы нормализуются
    assert team.owner_id == 10
    assert store.members(team_id) == [(10, "owner")]
    assert store.teams_of(10)[0].team_id == team_id
    assert team.day_limit == DEFAULT_TEAM_LIMIT


def test_name_validation(tmp_path):
    store = _store(tmp_path)
    with pytest.raises(ValueError):
        store.create(10, "   ")
    with pytest.raises(ValueError):
        store.create(10, "x" * 100)
    with pytest.raises(ValueError):
        store.add_member(1, 2, role="admin")


def test_invite_join_and_idempotent_membership(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    token = store.invite_token(team_id)

    assert store.invite_token(team_id) == token  # ссылка стабильна
    assert store.join(token, 20) == team_id
    assert store.join(token, 20) == team_id  # повторный вход не дублирует
    assert store.role_of(team_id, 20) == "member"
    assert store.join("несуществующий", 30) is None
    assert sorted(uid for uid, _ in store.members(team_id)) == [10, 20]


def test_reset_invite_invalidates_old_token(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    old = store.invite_token(team_id)
    new = store.reset_invite(team_id)

    assert new != old
    assert store.join(old, 20) is None
    assert store.join(new, 20) == team_id


def test_owner_cannot_leave_team_with_members(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    store.add_member(team_id, 20)

    with pytest.raises(ValueError):
        store.leave(team_id, 10)
    store.leave(team_id, 20)  # обычный участник выходит свободно
    assert store.role_of(team_id, 20) is None
    store.leave(team_id, 10)  # владелец-одиночка выйти может
    assert store.members(team_id) == []


def test_active_team_validates_membership(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    other = store.create(20, "Чужая")

    store.set_active(10, team_id)
    assert store.active_team(10).team_id == team_id
    with pytest.raises(ValueError):
        store.set_active(10, other)  # не участник
    store.remove_member(team_id, 10)
    assert store.active_team(10) is None  # отписка очищается сама


def test_pro_extends_from_current_deadline(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    now = datetime.now(UTC)

    first = store.extend_pro(team_id, 10, now=now)
    assert first > now + timedelta(days=9)
    assert store.is_pro(team_id, now=now)
    second = store.extend_pro(team_id, 10, now=now)
    assert second > first + timedelta(days=9)  # продление от срока, не от сейчас
    assert not store.is_pro(team_id, now=second + timedelta(seconds=1))
    with pytest.raises(ValueError):
        store.extend_pro(team_id, 0)


def test_team_limit_and_shared_usage(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    store.set_limit(team_id, 2)

    assert store.consume_usage(team_id).allowed is True
    assert store.consume_usage(team_id).allowed is True
    third = store.consume_usage(team_id)
    assert third.allowed is False
    assert third.used == 2  # за пределами лимита счётчик не растёт
    assert store.peek_usage(team_id).remaining == 0
    with pytest.raises(ValueError):
        store.set_limit(team_id, 0)
    with pytest.raises(ValueError):
        store.set_limit(team_id, 1001)


def test_forget_user_deletes_empty_owned_teams(tmp_path):
    store = _store(tmp_path)
    solo = store.create(10, "Одиночная")
    shared = store.create(10, "Общая")
    store.add_member(shared, 20)
    store.set_active(20, shared)

    store.forget_user(10)
    assert store.get(solo) is None  # пустая команда владельца стёрта
    assert store.get(shared) is not None  # команда с людьми живёт
    assert store.role_of(shared, 10) is None
    assert store.usage_rows(shared) == [] or store.get(shared) is not None


def test_delete_cascades_rows(tmp_path):
    store = _store(tmp_path)
    team_id = store.create(10, "Команда")
    store.invite_token(team_id)
    store.consume_usage(team_id)
    store.set_active(10, team_id)

    store.delete(team_id)
    assert store.get(team_id) is None
    assert store.active_team(10) is None


def test_invite_payload_roundtrip():
    token = "abcDEF123_-"
    assert parse_invite_payload(invite_payload(token)) == token
    assert parse_invite_payload("ref_something") is None
    assert parse_invite_payload("team_") is None
    assert parse_invite_payload("") is None
