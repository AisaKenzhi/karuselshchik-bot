"""A/B финального призыва к действию.

Вариант закреплён за пользователем по чётности id: каждый видит один и тот же
CTA, поэтому «сколько забрали» сравнивается честно, без пересечения групп.
"""

from __future__ import annotations

CTA_A = "custom"  # призыв темы, как раньше
CTA_B = "Сделай такую же — просто пришли текст в этот бот"
VARIANTS = ("A", "B")


def cta_variant(user_id: int) -> str:
    return "A" if (user_id or 0) % 2 == 0 else "B"


def cta_text(variant: str, default: str) -> str:
    return default if variant == "A" else CTA_B


def metric_rendered(variant: str) -> str:
    return f"ab_render_{variant}"


def metric_taken(variant: str) -> str:
    return f"ab_taken_{variant}"
