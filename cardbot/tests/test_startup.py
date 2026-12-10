"""Запуск процесса: .env, фоновые задачи и корректное закрытие сессии."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

import cardbot.__main__ as startup


def test_load_env_reads_quotes_and_never_overrides_environment(monkeypatch, tmp_path):
    env = tmp_path / ".env"
    env.write_text(
        "# комментарий\n"
        "\n"
        "не пара ключ-значение\n"
        "NEW_VALUE= \"abc\" \n"
        "EXISTING='changed'\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("NEW_VALUE", raising=False)
    monkeypatch.setenv("EXISTING", "original")

    startup.load_env(env)

    import os

    assert os.environ["NEW_VALUE"] == "abc"
    assert os.environ["EXISTING"] == "original"


def test_load_env_accepts_missing_file(tmp_path):
    startup.load_env(tmp_path / "missing.env")


def test_warm_transcriber_uses_engine_warmup_when_available():
    class Engine:
        def __init__(self) -> None:
            self.calls = 0

        def warm(self) -> None:
            self.calls += 1

    engine = Engine()
    app = SimpleNamespace(make_transcriber=lambda: engine)

    asyncio.run(startup.warm_transcriber(app))

    assert engine.calls == 1


def test_run_requires_bot_token(monkeypatch):
    monkeypatch.setattr(startup, "load_env", lambda: None)
    monkeypatch.setattr(startup, "setup_logging", lambda level: None)
    monkeypatch.setattr(
        startup.Settings,
        "from_env",
        staticmethod(lambda: SimpleNamespace(bot_token="")),
    )

    with pytest.raises(SystemExit, match="BOT_TOKEN"):
        asyncio.run(startup.run())


class _Session:
    def __init__(self) -> None:
        self.closed = False

    async def close(self) -> None:
        self.closed = True


class _FakeBot:
    instances: list[_FakeBot] = []

    def __init__(self, token: str, session) -> None:
        self.token = token
        self.session = session
        self.commands = None
        self.messages: list[tuple[int, str]] = []
        _FakeBot.instances.append(self)

    async def set_my_commands(self, commands) -> None:
        self.commands = list(commands)

    async def send_message(self, user_id: int, text: str) -> None:
        if user_id == 2:
            raise RuntimeError("admin blocked the bot")
        self.messages.append((user_id, text))


class _Errors:
    def __init__(self) -> None:
        self.registered = None

    def register(self, handler) -> None:
        self.registered = handler


class _FakeDispatcher:
    instance = None

    def __init__(self, storage) -> None:
        self.storage = storage
        self.errors = _Errors()
        self.routers = []
        self.started = None
        _FakeDispatcher.instance = self

    def include_router(self, router) -> None:
        self.routers.append(router)

    async def start_polling(self, bot, **kwargs) -> None:
        self.started = (bot, kwargs)
        alert = _FakeDispatcher.alert_callback
        if alert is not None:
            await alert("спайк ошибок")


_FakeDispatcher.alert_callback = None


async def _sleeping_loop(*args, **kwargs) -> None:
    await asyncio.sleep(3600)


def _settings(tmp_path):
    return SimpleNamespace(
        bot_token="token",
        free_daily_limit=5,
        pro_daily_limit=200,
        whisper_model="small",
        reminder_hours=24,
        db_path=tmp_path / "cardbot.sqlite3",
        data_dir=tmp_path,
        backup_keep=3,
        backup_offsite="",
        backup_key="",
        admins={1, 2},
        whisper_preload=True,
    )


def test_run_wires_tasks_and_closes_bot_session(monkeypatch, tmp_path):
    settings = _settings(tmp_path)
    app = SimpleNamespace(error_spike=object(), library=object())
    session = _Session()
    captured: dict[str, object] = {}

    monkeypatch.setattr(startup, "load_env", lambda: None)
    monkeypatch.setattr(startup, "setup_logging", lambda level: None)
    monkeypatch.setattr(startup.Settings, "from_env", staticmethod(lambda: settings))
    monkeypatch.setattr(startup.App, "from_settings", classmethod(lambda cls, value: app))
    monkeypatch.setattr(startup, "RetryingSession", lambda: session)
    monkeypatch.setattr(startup, "Bot", _FakeBot)
    monkeypatch.setattr(startup, "Dispatcher", _FakeDispatcher)
    monkeypatch.setattr(startup, "MemoryStorage", lambda: "memory")
    monkeypatch.setattr(startup, "run_reminders", _sleeping_loop)
    monkeypatch.setattr(startup, "run_nudges", _sleeping_loop)
    monkeypatch.setattr(startup, "run_backups", _sleeping_loop)
    monkeypatch.setattr(startup, "run_retention", _sleeping_loop)
    monkeypatch.setattr(startup, "run_heartbeat", _sleeping_loop)
    monkeypatch.setattr(startup, "warm_transcriber", _sleeping_loop)

    def error_alerts(send, spike, **kwargs):
        captured["send"] = send
        captured["spike"] = spike
        return _sleeping_loop()

    monkeypatch.setattr(startup, "run_error_alerts", error_alerts)
    _FakeBot.instances = []
    _FakeDispatcher.alert_callback = None

    async def exercise() -> None:
        await startup.run()

    async def polling_probe(self, bot, **kwargs) -> None:
        self.started = (bot, kwargs)
        await captured["send"]("спайк ошибок")

    monkeypatch.setattr(_FakeDispatcher, "start_polling", polling_probe)

    asyncio.run(exercise())

    bot = _FakeBot.instances[0]
    dispatcher = _FakeDispatcher.instance
    assert bot.token == "token"
    assert bot.commands == startup.COMMANDS
    assert bot.messages == [(1, "спайк ошибок")]
    assert session.closed
    assert dispatcher is not None
    assert dispatcher.errors.registered is startup.on_bot_error
    assert dispatcher.started == (bot, {"app": app})
    assert captured["spike"] is app.error_spike


def test_main_swallows_keyboard_interrupt(monkeypatch, tmp_path):
    settings = SimpleNamespace(data_dir=tmp_path, ensure_dirs=lambda: None)
    calls: list[object] = []

    monkeypatch.setattr(startup, "load_env", lambda: None)
    monkeypatch.setattr(startup.Settings, "from_env", staticmethod(lambda: settings))
    monkeypatch.setattr(startup, "run", lambda: object())

    def interrupted(coro) -> None:
        calls.append(coro)
        raise KeyboardInterrupt

    monkeypatch.setattr(startup.asyncio, "run", interrupted)

    startup.main()

    assert len(calls) == 1
