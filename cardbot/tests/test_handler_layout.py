"""R10.1: разбор монолита bot.py не должен потерять регистрацию хендлеров."""

from __future__ import annotations

from pathlib import Path

from cardbot.bot import router
from cardbot.handlers.runtime import TouchUsers

ROOT = Path(__file__).resolve().parents[1]


def _names(observer) -> set[str]:
    return {handler.callback.__name__ for handler in observer.handlers}


def test_handler_files_fit_300_lines():
    files = [ROOT / "src/cardbot/bot.py"]
    files.extend(sorted((ROOT / "src/cardbot/handlers").glob("*.py")))
    too_long = {path.name: len(path.read_text().splitlines()) for path in files}
    too_long = {name: lines for name, lines in too_long.items() if lines > 300}
    assert not too_long


def test_handlers_registered_on_shared_router_after_split():
    messages = _names(router.message)
    callbacks = _names(router.callback_query)
    inline = _names(router.inline_query)

    assert {
        "on_start",
        "on_source_text",
        "on_source_photo",
        "on_source_document",
        "on_video",
        "on_title_text",
        "fallback",
    } <= messages
    assert {"on_theme", "on_title_take", "on_admin_callback", "on_demo"} <= callbacks
    assert inline == {"on_inline"}

    # Эти helper-функции не являются апдейт-хендлерами: декораторы на них —
    # регрессия, которая ломала приём текста и инлайн-публикацию.
    assert "_timed_source" not in messages
    assert "_publish_cards" not in inline

    # Fallback должен оставаться последним message-хендлером: он ловит только то,
    # что не подошло сценарным фильтрам выше.
    assert router.message.handlers[-1].callback.__name__ == "fallback"


def test_touch_users_middleware_survived_split():
    assert any(isinstance(item, TouchUsers) for item in router.message.outer_middleware)
    assert any(isinstance(item, TouchUsers) for item in router.callback_query.outer_middleware)
