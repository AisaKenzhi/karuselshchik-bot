"""R10.2: типы вместо словарей — строковые литералы планов живут только в plans.py."""

from __future__ import annotations

import ast
from pathlib import Path

from cardbot.plans import PRO_COMMAND, PaymentKind, Plan

SRC = Path(__file__).parent.parent / "src" / "cardbot"
LITERALS = {"pro", "free", "pack"}


def test_str_enum_backward_compatible():
    """str-Enum сравнивается со строками — старые данные и sqlite не ломаются."""
    assert Plan.PRO == "pro"
    assert "pro" == Plan.PRO
    assert str(Plan.PRO) == "pro"
    assert Plan.FREE == "free"
    assert PaymentKind.PACK == "pack"
    assert PRO_COMMAND == "pro"


def test_no_plan_literals_outside_plans_module():
    """Приёмка: grep по "pro" вне одного модуля пуст — проверка через AST.

    Любой точный литерал "pro"/"free"/"pack" в src вне plans.py — падение.
    Докстринги пропускаем: это текст, а не идентификатор.
    """
    violations = []
    for path in sorted(SRC.rglob("*.py")):
        if path.name == "plans.py":
            continue
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value in LITERALS
            ):
                # docstring — первый Expr модуля/класса/функции: не литерал-идентификатор
                violations.append(f"{path.name}:{node.lineno} → {node.value!r}")
    assert not violations, "литералы планов вне plans.py:\n" + "\n".join(violations)
