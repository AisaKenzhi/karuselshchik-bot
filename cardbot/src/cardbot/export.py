"""Экспорт пользователей в CSV: id, тариф, первый день, покупки.

Excel в русской локали ждёт BOM и точку с запятой, поэтому файл пишется с
UTF-8 BOM и `;` — иначе вся таблица в одной колонке.
"""

from __future__ import annotations

import csv
import io

from .service import App

PAGE = 50
HEADER = ("user_id", "plan", "first_day", "used_today", "limit_today", "stars", "payments")


def users_csv(app: App) -> str:
    payments = app.payments.by_user() if hasattr(app.payments, "by_user") else {}
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";", lineterminator="\n")
    writer.writerow(HEADER)
    total = app.quota.users_total()
    page = 0
    seen = 0
    while seen < total:
        rows = app.quota.users_page(page * PAGE, PAGE)
        if not rows:
            break
        for user_id, plan in rows:
            stars, count = payments.get(user_id, (0, 0))
            writer.writerow(
                [
                    user_id,
                    plan,
                    app.quota.first_day(user_id) or "",
                    app.quota.used_today(user_id),
                    app.quota.limit_for(plan),
                    stars,
                    count,
                ]
            )
            seen += 1
        page += 1
    return "\ufeff" + buffer.getvalue()
