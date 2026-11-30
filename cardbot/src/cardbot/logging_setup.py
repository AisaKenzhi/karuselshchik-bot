"""Логи одной строкой key=value: их читает eye и grep, без парсера JSON."""

from __future__ import annotations

import logging
import re
import sys

FORMAT = "%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s"

# Токен бота — цифры:id. aiohttp пишет на DEBUG полный URL запроса, а он у Telegram
# вида https://api.telegram.org/bot<TOKEN>/getMe, поэтому чистим сам текст записи.
TOKEN_RE = re.compile(r"(?<!\d)\d{6,}:[A-Za-z0-9_-]{25,}")
PLACEHOLDER = "<bot-token>"


def redact(text: str) -> str:
    return TOKEN_RE.sub(PLACEHOLDER, text)


class RedactToken(logging.Filter):
    """Заменяет токен в записи до форматирования — в файл и stdout он не попадает."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # noqa: BLE001 - кривое форматирование не наша забота
            return True
        if TOKEN_RE.search(message):
            record.msg = redact(message)
            record.args = ()
        return True


def setup_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(FORMAT, datefmt="%Y-%m-%dT%H:%M:%S"))
    handler.addFilter(RedactToken())
    root = logging.getLogger()
    for old in list(root.handlers):
        root.removeHandler(old)
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
