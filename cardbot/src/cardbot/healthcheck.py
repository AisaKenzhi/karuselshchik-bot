"""Проверка живости для docker healthcheck: база открывается, данные на месте."""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path


def check(data_dir: Path | None = None) -> list[str]:
    """Возвращает список проблем; пустой список — всё в порядке."""
    root = data_dir or Path(os.getenv("DATA_DIR", "data"))
    problems: list[str] = []
    if not root.is_dir():
        problems.append(f"нет папки данных {root}")
        return problems
    database = root / "cardbot.sqlite3"
    if not database.exists():
        problems.append(f"нет базы {database}")
        return problems
    try:
        with sqlite3.connect(database, timeout=5) as conn:
            result = conn.execute("PRAGMA quick_check").fetchone()
    except sqlite3.Error as exc:
        problems.append(f"база не открылась: {exc}")
        return problems
    if not result or result[0] != "ok":
        problems.append(f"quick_check вернул {result!r}")
    return problems


def main() -> int:
    problems = check()
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
