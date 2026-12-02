"""Экспорт всех данных пользователя одним JSON-файлом для /mydata.

В файл попадает только то, что относится к самому человеку: профиль, действия по
дням, карусели (без сырых file_id), платежи, реферальные итоги и настройки.
Чужие id и чеки не выгружаются — связи с реферером только как число друзей.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .service import App

EXPORT_VERSION = 1


def export_user(app: App, user_id: int) -> dict:
    until = app.quota.plan_until(user_id)
    payments = [
        {
            "charge_id": receipt.charge_id,
            "stars": receipt.stars,
            "days": receipt.days,
            "created_at": receipt.created_at,
        }
        for receipt in app.payments.for_user(user_id)
    ]
    carousels = []
    for item in app.library.recent(user_id, limit=100):
        carousels.append(
            {
                "id": item.id,
                "title": item.title,
                "theme": item.theme,
                "created_at": item.created_at,
                "cards": len(item.file_ids),
                "folder": item.dir,
            }
        )
    return {
        "version": EXPORT_VERSION,
        "user_id": user_id,
        "username": app.quota.username(user_id),
        "first_seen": app.quota.first_seen(user_id),
        "language": app.languages.get(user_id) if app.languages is not None else None,
        "plan": app.quota.plan(user_id),
        "pro_until": until.isoformat() if until else None,
        "usage": [
            {"day": day, "carousels": used}
            for day, used in app.quota.usage_rows(user_id)
        ],
        "carousels": carousels,
        "payments": payments,
        "referral": {
            "friends_joined": app.referrals.invited(user_id),
            "bonus_received": app.referrals.bonus(user_id),
            "came_by_invite": app.referrals.inviter_of(user_id) is not None,
        },
    }


def export_json(app: App, user_id: int) -> str:
    return json.dumps(export_user(app, user_id), ensure_ascii=False, indent=2)


def export_name(user_id: int) -> str:
    return f"my-data-{user_id}.json"
