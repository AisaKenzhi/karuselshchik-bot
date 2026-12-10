from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from cardbot import admin
from cardbot.bot import _update_kind, admin_screen, on_bot_error
from cardbot.config import Settings
from cardbot.errorlog import LIMIT, ErrorLog, frames_of
from cardbot.service import App


def _boom(text: str) -> None:
    raise ValueError(f"не смог отрендерить: {text}")


def _raise_with_text(text: str) -> BaseException:
    try:
        _boom(text)
    except ValueError as exc:
        return exc
    raise AssertionError("unreachable")


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", admin_ids="999")
    )


def test_record_keeps_type_and_frames_but_not_the_message():
    error = _raise_with_text("секретный текст пользователя")

    entry = ErrorLog().record(error, where="message")

    assert entry.kind == "ValueError"
    assert entry.where == "message"
    assert "секретный текст пользователя" not in entry.stack()
    assert any("test_errorlog.py" in frame for frame in entry.frames)


def test_stack_names_file_and_function():
    error = _raise_with_text("x")

    frames = frames_of(error)

    assert frames[-1].startswith("test_errorlog.py:")
    assert "в _boom" in frames[-1]


def test_log_keeps_only_the_last_entries():
    log = ErrorLog(limit=3)
    for index in range(5):
        log.record(ValueError(f"ошибка {index}"))

    assert len(log) == 3
    assert log.recent(10)[0].kind == "ValueError"


def test_recent_returns_newest_first():
    log = ErrorLog()
    now = datetime(2026, 11, 30, 10, tzinfo=UTC)
    log.record(ValueError("a"), now=now)
    log.record(TypeError("b"), now=now)

    assert [entry.kind for entry in log.recent(2)] == ["TypeError", "ValueError"]


def test_clear_empties_the_log():
    log = ErrorLog()
    log.record(ValueError("a"))

    log.clear()

    assert log.recent() == []


def test_admin_errors_screen_lists_entries(app):
    app.errors.record(_raise_with_text("секрет"), where="message")

    screen = admin.errors(app)

    assert "ValueError" in screen.text
    assert "message" in screen.text
    assert "секрет" not in screen.text
    assert "adm:errors:clear" in {b.data for row in screen.rows for b in row}


def test_admin_errors_screen_is_empty_before_failures(app):
    screen = admin.errors(app)

    assert "Пусто" in screen.text


def test_admin_screen_clears_the_log(app):
    app.errors.record(ValueError("x"))

    screen, note = admin_screen(app, ["adm", "errors", "clear"], actor=999)

    assert "Пусто" in screen.text
    assert note and "очищена" in note


def test_on_bot_error_records_without_user_text(app):
    error = _raise_with_text("текст поста")
    update = SimpleNamespace(message=SimpleNamespace(text="текст поста"))

    asyncio.run(on_bot_error(SimpleNamespace(update=update, exception=error), app))

    assert len(app.errors) == 1
    entry = app.errors.recent(1)[0]
    assert entry.where == "message"
    assert "текст поста" not in entry.stack()


def test_update_kind_reports_callback_query():
    assert _update_kind(SimpleNamespace(callback_query=object())) == "callback_query"
    assert _update_kind(SimpleNamespace()) == "update"


def test_limit_is_twenty_by_default():
    assert LIMIT == 20
