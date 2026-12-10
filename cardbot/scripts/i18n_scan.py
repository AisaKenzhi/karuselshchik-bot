#!/usr/bin/env python3
"""R10.12: сканер русских литералов в пользовательских сообщениях.

Считает строки в вызовах answer/edit_text/reply, которые идут пользователю
напрямую, минуя каталог i18n. Печатает worklist и общее число — оно же
метрика прогресса локализации и ратчет в тесте.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

CYRILLIC = re.compile(r"[а-яА-ЯёЁ]")
METHODS = ("answer", "edit_text", "reply", "answer_photo", "answer_document", "edit_caption")


def scan(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text())
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in METHODS:
            continue
        # уже локализовано: первый аргумент — вызов t(...)
        first = node.args[0] if node.args else None
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name) and first.func.id == "t":
            continue
        if isinstance(first, ast.Constant) and isinstance(first.value, str) and CYRILLIC.search(first.value):
            found.append((node.lineno, first.value))
        elif isinstance(first, ast.JoinedStr):
            text = "".join(
                v.value for v in first.values if isinstance(v, ast.Constant) and isinstance(v.value, str)
            )
            if CYRILLIC.search(text):
                found.append((node.lineno, "f:" + text[:60]))
    return found


def main() -> int:
    root = Path(__file__).parent.parent / "src" / "cardbot"
    total = 0
    for path in sorted(root.rglob("*.py")):
        found = scan(path)
        if found:
            print(f"{path.name}: {len(found)}")
            total += len(found)
            if "-v" in sys.argv:
                for ln, txt in found:
                    print(f"  {ln}: {txt[:70]}")
    print(f"итого литералов вне каталога: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
