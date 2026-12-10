"""R10.2: планы и платёжные типы как Enum — строковые литералы живут только здесь.

str-Enum: `Plan.PRO == "pro"` истинно в обе стороны, sqlite хранит значение
как текст — миграция инкрементальная и не ломает старые данные.
"""

from __future__ import annotations

from enum import StrEnum


class Plan(StrEnum):
    FREE = "free"
    PRO = "pro"


class PaymentKind(StrEnum):
    """Префиксы инвойс-payload: что именно продаём."""

    PRO = "pro"
    PACK = "pack"
    TPRO = "tpro"


# имя slash-команды продажи PRO — единственный владелец литерала
PRO_COMMAND = "pro"
