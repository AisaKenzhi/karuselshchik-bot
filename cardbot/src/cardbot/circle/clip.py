"""R5.4: нарезка длинного видео на кружки."""

from __future__ import annotations

import math


def split_plan(duration: float, max_seconds: float) -> list[tuple[float, float]]:
    """План нарезки: список (offset, length) сегментов, каждый не длиннее max_seconds.

    Длительность делится на равные сегменты (а не 60+60+12) — короткий хвост
    в конце смотрится обрезанным, равномерная нарезка честнее.
    """
    if duration <= 0 or max_seconds <= 0:
        return []
    parts = max(1, math.ceil(duration / max_seconds))
    step = duration / parts
    plan = []
    for index in range(parts):
        offset = round(index * step, 3)
        end = round((index + 1) * step, 3)
        plan.append((offset, round(end - offset, 3)))
    return plan
