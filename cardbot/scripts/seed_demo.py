#!/usr/bin/env python3
"""R11.7: демо-данные для скриншотов и отладки админки.

Наполняет чистую базу пятью пользователями в разных состояниях, платежами
и историей. Запуск: python scripts/seed_demo.py [путь-к-базе]
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cardbot.migrations import upgrade
from cardbot.payments import Payments
from cardbot.quota import QuotaStore


def seed(db_path: Path) -> None:
    upgrade(db_path)
    quota = QuotaStore(db_path)
    payments = Payments(db_path)

    # пять пользователей в характерных состояниях
    demo = [
        (100001, "alice_pro"),      # платящая PRO
        (100002, "bob_trial"),      # на триале
        (100003, "carol_free"),     # активная бесплатная
        (100004, "dan_churned"),    # был PRO, истёк
        (100005, "eve_newbie"),     # вчера пришла, ничего не делала
    ]
    now = datetime.now(UTC)
    for user_id, username in demo:
        with quota._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, first_seen)"
                " VALUES (?, ?, ?)",
                (user_id, username, now.isoformat(timespec="seconds")),
            )

    # alice: платящая, два продления, куча генераций
    quota.extend_pro(100001, 30)
    quota.lock_price(100001, 100)
    payments.record("demo-charge-alice-1", 100001, 100, 30)
    payments.record("demo-charge-alice-2", 100001, 100, 30)
    payments.mark_refunded("demo-charge-alice-1")  # один возврат в истории
    quota.add_credits(100001, 20)
    for day in range(7):
        moment = now - timedelta(days=day)
        for _ in range(3):
            quota.consume(100001, now=moment)

    # bob: триал вчера
    quota.grant_trial(100002, 3)
    quota.consume(100002, now=now)

    # carol: free, активна неделю
    for day in range(5):
        quota.consume(100003, now=now - timedelta(days=day))

    # dan: PRO истёк 10 дней назад — срок выставлен напрямую в прошлое
    quota.extend_pro(100004, 30)
    with quota._connect() as conn:
        conn.execute(
            "UPDATE users SET plan_until = ? WHERE user_id = ?",
            ((now - timedelta(days=10)).isoformat(timespec="seconds"), 100004),
        )
    payments.record("demo-charge-dan-1", 100004, 100, 30)
    quota.consume(100004, now=now - timedelta(days=12))

    print(f"Демо-данные записаны в {db_path}: 5 пользователей, платежи, история.")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/demo.sqlite3")
    target.parent.mkdir(parents=True, exist_ok=True)
    seed(target)
