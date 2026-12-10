"""Проверка живости для docker healthcheck: база, ffmpeg, место, модель."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

try:
    from .db import DatabaseError, open_db
except ImportError:  # прямой запуск файла как скрипта
    from cardbot.db import DatabaseError, open_db

MIN_FREE_BYTES = 200 * 1024 * 1024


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
    else:
        try:
            with open_db(database, timeout=5) as conn:
                result = conn.execute("PRAGMA quick_check").fetchone()
        except DatabaseError as exc:
            problems.append(f"база не открылась: {exc}")
        else:
            if not result or result[0] != "ok":
                problems.append(f"quick_check вернул {result!r}")
    problems.extend(_runtime_checks(root))
    return problems


def _runtime_checks(root: Path) -> list[str]:
    problems: list[str] = []
    if shutil.which("ffmpeg") is None:
        problems.append("ffmpeg не найден в PATH — кружки не соберутся")
    try:
        free = shutil.disk_usage(root).free
    except OSError as exc:
        problems.append(f"не удалось узнать свободное место: {exc}")
    else:
        if free < MIN_FREE_BYTES:
            problems.append(f"мало места: {free // (1024 * 1024)} МБ свободно")
    try:
        probe = root / ".healthcheck"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
    except OSError as exc:
        problems.append(f"в папку данных нельзя писать: {exc}")
    model = os.getenv("WHISPER_MODEL", "small").strip() or "small"
    models = root / "models"
    if os.getenv("WHISPER_PRELOAD") and not any(models.glob(f"*{model}*")):
        problems.append(f"модель whisper {model} не загружена, а предзагрузка включена")
    return problems


def main() -> int:
    problems = check()
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
