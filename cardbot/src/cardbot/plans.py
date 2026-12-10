"""R10.2: планы и платёжные типы как Enum — строковые литералы живут только здесь.

str-Enum: `Plan.PRO == "pro"` истинно в обе стороны, sqlite хранит значение
как текст — миграция инкрементальная и не ломает старые данные.
"""

from __future__ import annotations

from enum import Enum


class Plan(str, Enum):
    FREE = "free"
    PRO = "pro"

    def __str__(self) -> str:
        return self.value


class PaymentKind(str, Enum):
    """Префиксы инвойс-payload: что именно продаём."""

    PRO = "pro"
    PACK = "pack"

    def __str__(self) -> str:
        return self.value


# имя slash-команды продажи PRO — единственный владелец литерала
PRO_COMMAND = "pro"
