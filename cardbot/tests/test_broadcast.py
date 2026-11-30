from __future__ import annotations

import asyncio

import pytest

from cardbot.broadcast import Broadcast, Report, check_text, run
from cardbot.config import Settings
from cardbot.quota import QuotaStore
from cardbot.service import App


async def _no_sleep(_seconds: float) -> None:
    return None


class Sender:
    def __init__(self, failing: set[int] = frozenset()) -> None:
        self.failing = set(failing)
        self.got: list[tuple[int, str]] = []

    async def __call__(self, user_id: int, text: str) -> None:
        if user_id in self.failing:
            raise RuntimeError("bot was blocked by the user")
        self.got.append((user_id, text))


def test_run_delivers_to_every_recipient():
    sender = Sender()

    report = asyncio.run(run("привет", [1, 2, 3], sender, pause=0, sleep=_no_sleep))

    assert sender.got == [(1, "привет"), (2, "привет"), (3, "привет")]
    assert report == Report(sent=3, failed=0)


def test_one_failure_does_not_stop_the_rest():
    sender = Sender(failing={2})

    report = asyncio.run(run("привет", [1, 2, 3], sender, pause=0, sleep=_no_sleep))

    assert [user_id for user_id, _ in sender.got] == [1, 3]
    assert report.sent == 2
    assert report.failed == 1
    assert "не дошло 1" in report.line()


def test_stop_button_ends_the_loop():
    sender = Sender()
    control = Broadcast()
    control.stop()

    report = asyncio.run(
        run("привет", [1, 2, 3], sender, broadcast=control, pause=0, sleep=_no_sleep)
    )

    assert sender.got == []
    assert report.stopped is True
    assert "остановлено" in report.line()


def test_skip_marks_admin_as_skipped():
    sender = Sender()

    report = asyncio.run(
        run("привет", [1, 2], sender, skip={1}, pause=0, sleep=_no_sleep)
    )

    assert report.skipped == 1
    assert [user_id for user_id, _ in sender.got] == [2]


def test_empty_text_is_rejected_before_any_send():
    sender = Sender()

    with pytest.raises(ValueError):
        asyncio.run(run("   ", [1, 2], sender, pause=0, sleep=_no_sleep))

    assert sender.got == []


def test_long_text_is_cut_to_telegram_limit():
    assert len(check_text("а" * 5000)) == 4000


def test_pause_is_awaited_between_sends():
    sender = Sender()
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    asyncio.run(run("привет", [1, 2], sender, pause=0.05, sleep=sleep))

    assert waits == [0.05, 0.05]


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot", admin_ids="999")
    )


def test_recipients_skip_banned_users(app):
    for user_id in (1, 2, 3):
        app.quota.touch(user_id, f"user{user_id}")
    app.quota.ban(2)

    assert app.quota.recipients() == [1, 3]


def test_recipients_include_users_who_only_spent_quota(app):
    store = QuotaStore(app.settings.db_path, free_limit=5, pro_limit=200)
    store.consume(7)

    assert 7 in store.recipients()


def test_broadcast_control_is_per_run():
    control = Broadcast()
    control.start()
    assert control.stopped is False

    control.stop()
    assert control.stopped is True

    control.start()
    assert control.stopped is False
