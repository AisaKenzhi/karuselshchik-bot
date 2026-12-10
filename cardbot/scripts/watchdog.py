#!/usr/bin/env python3
"""R8.6: внешний watchdog — ловит молчащего бота и пишет админу в личку.

Запуск по cron или systemd-таймеру раз в 5 минут:
    python scripts/watchdog.py

Читает тот же .env, что и бот (BOT_TOKEN, ADMIN_IDS, DATA_DIR).
Алерт один раз на инцидент: пока бот не оживёт, спама не будет.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cardbot.config import Settings
from cardbot.monitoring import WatchdogState, watchdog_check


def notify(token: str, admin_id: int, text: str) -> None:
    payload = json.dumps({"chat_id": admin_id, "text": text}).encode()
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(request, timeout=15)  # noqa: S310 - api.telegram.org


def main() -> int:
    settings = Settings.from_env()
    data = settings.data_dir
    verdict = watchdog_check(
        data / "heartbeat.json",
        WatchdogState(data / "watchdog-alerted"),
    )
    if verdict is None:
        return 0
    text = f"🔴 Watchdog: {verdict}. Проверь сервер: systemctl status cardbot"
    for admin_id in sorted(settings.admins):
        try:
            notify(settings.bot_token, admin_id, text)
            print(f"алерт отправлен админу {admin_id}")
        except Exception as exc:  # noqa: BLE001 - сеть, блокировка, лимиты
            print(f"не смог написать админу {admin_id}: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
