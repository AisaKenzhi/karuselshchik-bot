from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .plans import PRO_COMMAND
from .backup import run_backups
from .bot import on_bot_error, router
from .config import Settings
from .limits import RetryingSession, single_instance
from .logging_setup import setup_logging
from .monitoring import run_error_alerts, run_heartbeat
from .nudges import run_nudges
from .reminders import run_reminders
from .retention import run_retention
from .service import App

COMMANDS = [
    BotCommand(command="showcase", description="витрина лучших каруселей"),
    BotCommand(command="substyle", description="стиль субтитров кружков"),
    BotCommand(command="music", description="звук кружков: музыка/тишина"),
    BotCommand(command="start", description="Начать"),
    BotCommand(command="limit", description="Остаток на сегодня"),
    BotCommand(command="history", description="Последние карусели и ZIP"),
    BotCommand(command="ref", description="Пригласить друга"),
    BotCommand(command=PRO_COMMAND, description="PRO за звёзды или по коду"),
    BotCommand(command="lang", description="Язык интерфейса"),
    BotCommand(command="styles", description="Шаблоны картинками"),
    BotCommand(command="cancel", description="Отменить"),
    BotCommand(command="privacy", description="Что бот хранит"),
    BotCommand(command="mydata", description="Выгрузить мои данные файлом"),
    BotCommand(command="help", description="Как пользоваться"),
]


def load_env(path: Path = Path(".env")) -> None:
    """Минимальный парсер .env: KEY=VALUE, без зависимостей."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


async def run() -> None:
    load_env()
    setup_logging(os.getenv("LOG_LEVEL", "INFO"))
    settings = Settings.from_env()
    if not settings.bot_token:
        raise SystemExit(
            "BOT_TOKEN не задан. Скопируй .env.example в .env и вставь токен от @BotFather."
        )

    app = App.from_settings(settings)
    bot = Bot(settings.bot_token, session=RetryingSession())
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.include_router(router)
    dispatcher.errors.register(on_bot_error)
    await bot.set_my_commands(COMMANDS)
    logging.getLogger(__name__).info(
        "Старт: лимит %s/день, PRO %s/день, whisper=%s",
        settings.free_daily_limit,
        settings.pro_daily_limit,
        settings.whisper_model,
    )
    try:
        reminders = asyncio.create_task(
            run_reminders(bot, app, age_hours=settings.reminder_hours)
        )
        nudges = asyncio.create_task(run_nudges(bot, app))
        backups = asyncio.create_task(
            run_backups(
                settings.db_path,
                settings.data_dir / "backups",
                keep=settings.backup_keep,
                offsite_remote=settings.backup_offsite,
                offsite_key=settings.backup_key,
            )
        )
        retention = asyncio.create_task(run_retention(app.library, settings))
        heartbeat = asyncio.create_task(
            run_heartbeat(settings.data_dir / "heartbeat.json")
        )

        async def alert_admins(text: str) -> None:
            for admin_id in sorted(settings.admins):
                try:
                    await bot.send_message(admin_id, text)
                except Exception:  # noqa: BLE001 - админ мог заблокировать бота
                    logging.getLogger(__name__).info("admin alert skipped for %s", admin_id)

        error_alerts = asyncio.create_task(run_error_alerts(alert_admins, app.error_spike))
        warm = asyncio.create_task(warm_transcriber(app)) if settings.whisper_preload else None
        await dispatcher.start_polling(bot, app=app)
    finally:
        reminders.cancel()
        nudges.cancel()
        backups.cancel()
        retention.cancel()
        heartbeat.cancel()
        error_alerts.cancel()
        if warm is not None:
            warm.cancel()
        await bot.session.close()


async def warm_transcriber(app: App) -> None:
    """Грузит модель whisper в фоне, чтобы первый кружок не ждал скачивания."""
    transcriber = app.make_transcriber()
    warm = getattr(transcriber, "warm", None)
    if warm is not None:
        await asyncio.to_thread(warm)


def main() -> None:
    load_env()
    settings = Settings.from_env()
    settings.ensure_dirs()
    with single_instance(settings.data_dir / "cardbot.lock"):
        try:
            asyncio.run(run())
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
