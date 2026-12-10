"""Точка входа: .env, сборка приложения, фоновые задачи и корректное закрытие."""

from __future__ import annotations

import asyncio
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

import cardbot.__main__ as entry
from cardbot.config import Settings


def test_load_env_reads_quotes_comments_and_keeps_existing_values(tmp_path, monkeypatch):
    monkeypatch.delenv("CARDBOT_TEST_TOKEN", raising=False)
    monkeypatch.setenv("CARDBOT_KEEP", "внешнее")
    env = tmp_path / ".env"
    env.write_text(
        "# комментарий\n"
        "CARDBOT_TEST_TOKEN='secret token'\n"
        "CARDBOT_KEEP=из файла\n"
        "сломанная строка без равенства\n"
        "\n",
        encoding="utf-8",
    )

    entry.load_env(env)
    entry.load_env(tmp_path / "missing.env")  # отсутствующий файл — не ошибка

    assert entry.os.getenv("CARDBOT_TEST_TOKEN") == "secret token"
    assert entry.os.getenv("CARDBOT_KEEP") == "внешнее"


class _Session:
    def __init__(self) -> None:
        self.closed = False

    async def close(self) -> None:
        self.closed = True


class _Bot:
    instances: list[_Bot] = []

    def __init__(self, token: str, session: _Session) -> None:
        self.token = token
        self.session = session
        self.commands = None
        self.attempts: list[int] = []
        _Bot.instances.append(self)

    async def set_my_commands(self, commands) -> None:
        self.commands = commands

    async def send_message(self, user_id: int, text: str) -> None:
        self.attempts.append(user_id)
        if user_id == 8:
            raise RuntimeError("admin blocked the bot")


class _Dispatcher:
    def __init__(self, storage) -> None:
        self.storage = storage
        self.routers = []
        self.errors = SimpleNamespace(register=lambda handler: setattr(self, "error_handler", handler))

    def include_router(self, router) -> None:
        self.routers.append(router)

    async def start_polling(self, bot, **kwargs) -> None:
        for _ in range(4):
            await asyncio.sleep(0)


async def _idle(*args, **kwargs) -> None:
    await asyncio.sleep(0)


def _settings(tmp_path, *, token: str = "token") -> Settings:
    return Settings(
        bot_token=token,
        data_dir=tmp_path / "data",
        bot_username="carouselbot",
        admin_ids="7,8",
        whisper_preload=True,
    )


def _patch_settings(monkeypatch, settings: Settings) -> None:
    monkeypatch.setattr(
        entry.Settings,
        "from_env",
        classmethod(lambda cls: settings),
    )


def test_run_builds_tasks_closes_session_and_survives_admin_block(tmp_path, monkeypatch):
    settings = _settings(tmp_path)
    _patch_settings(monkeypatch, settings)
    monkeypatch.setattr(entry, "load_env", lambda: None)
    monkeypatch.setattr(entry, "setup_logging", lambda level: None)

    warmed: list[bool] = []

    class FakeTranscriber:
        def warm(self) -> None:
            warmed.append(True)

    fake_app = SimpleNamespace(
        make_transcriber=lambda: FakeTranscriber(),
        library=object(),
        error_spike=object(),
    )
    monkeypatch.setattr(
        entry.App,
        "from_settings",
        classmethod(lambda cls, got: fake_app),
    )
    session = _Session()
    monkeypatch.setattr(entry, "RetryingSession", lambda: session)
    monkeypatch.setattr(entry, "Bot", _Bot)
    monkeypatch.setattr(entry, "Dispatcher", _Dispatcher)
    monkeypatch.setattr(entry, "MemoryStorage", lambda: object())

    async def alerts(send, spike) -> None:
        await send("спайк ошибок")

    monkeypatch.setattr(entry, "run_reminders", _idle)
    monkeypatch.setattr(entry, "run_nudges", _idle)
    monkeypatch.setattr(entry, "run_backups", _idle)
    monkeypatch.setattr(entry, "run_retention", _idle)
    monkeypatch.setattr(entry, "run_heartbeat", _idle)
    monkeypatch.setattr(entry, "run_error_alerts", alerts)

    asyncio.run(entry.run())

    bot = _Bot.instances[-1]
    assert bot.token == "token"
    assert bot.commands == entry.COMMANDS
    assert bot.session.closed is True
    assert warmed == [True]
    assert sorted(bot.attempts) == [7, 8], "алерт пытается уйти обоим админам"


def test_run_requires_bot_token(tmp_path, monkeypatch):
    _patch_settings(monkeypatch, _settings(tmp_path, token=""))
    monkeypatch.setattr(entry, "load_env", lambda: None)
    monkeypatch.setattr(entry, "setup_logging", lambda level: None)

    with pytest.raises(SystemExit, match="BOT_TOKEN"):
        asyncio.run(entry.run())


def test_warm_transcriber_uses_optional_warm_method():
    warmed: list[bool] = []
    transcriber = SimpleNamespace(warm=lambda: warmed.append(True))
    app = SimpleNamespace(make_transcriber=lambda: transcriber)

    asyncio.run(entry.warm_transcriber(app))

    assert warmed == [True]
    cold = SimpleNamespace(make_transcriber=lambda: object())
    asyncio.run(entry.warm_transcriber(cold))  # без warm — просто создаётся модель


def test_main_runs_inside_single_instance_lock(tmp_path, monkeypatch):
    settings = _settings(tmp_path)
    _patch_settings(monkeypatch, settings)
    monkeypatch.setattr(entry, "load_env", lambda: None)
    entered: list[bool] = []

    @contextmanager
    def locked(path):
        entered.append(True)
        yield path

    async def fake_run() -> None:
        entered.append(True)

    monkeypatch.setattr(entry, "single_instance", locked)
    monkeypatch.setattr(entry, "run", fake_run)

    entry.main()

    assert entered == [True, True]
    assert (settings.data_dir / "work").is_dir()


def test_main_swallows_keyboard_interrupt(tmp_path, monkeypatch):
    _patch_settings(monkeypatch, _settings(tmp_path))
    monkeypatch.setattr(entry, "load_env", lambda: None)

    @contextmanager
    def locked(path):
        yield path

    async def interrupted() -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(entry, "single_instance", locked)
    monkeypatch.setattr(entry, "run", interrupted)

    entry.main()  # Ctrl+C — штатное завершение, а не traceback
