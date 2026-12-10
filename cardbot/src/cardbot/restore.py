"""Восстановление базы из сжатого снимка — с проверкой, что снимок живой.

Снимок пишется онлайн-backup API и сжат gzip. Восстановление сначала
распаковывает его во временный файл, прогоняет `PRAGMA integrity_check`,
и только потом подменяет базу. Живую базу без явного разрешения не трогает:
оператор должен понимать, что бот в этот момент пишет.
"""

from __future__ import annotations

import gzip
import shutil
import sqlite3
from pathlib import Path

from .errors import CardBotError


class RestoreError(CardBotError, RuntimeError):
    user_text = "Не получилось восстановить данные из бэкапа."
    """Снимок битый или восстанавливать его нельзя."""


def latest_backup(backup_dir: Path | str) -> Path | None:
    folder = Path(backup_dir)
    if not folder.is_dir():
        return None
    files = sorted(folder.glob("cardbot-*.sqlite3.gz"), reverse=True)
    return files[0] if files else None


def unpack(snapshot: Path | str, target: Path | str) -> Path:
    """Распаковывает снимок в target и проверяет целостность базы."""
    source = Path(snapshot)
    if not source.exists():
        raise RestoreError(f"нет снимка {source}")
    destination = Path(target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with gzip.open(source, "rb") as fin, destination.open("wb") as fout:
            shutil.copyfileobj(fin, fout)
    except (OSError, EOFError) as exc:
        destination.unlink(missing_ok=True)
        raise RestoreError(f"снимок не распаковался: {exc}") from exc
    check(destination)
    return destination


def check(path: Path | str) -> None:
    """PRAGMA integrity_check по распакованной базе."""
    try:
        conn = sqlite3.connect(path)
        try:
            row = conn.execute("PRAGMA integrity_check").fetchone()
        finally:
            conn.close()
    except sqlite3.DatabaseError as exc:
        raise RestoreError(f"это не база sqlite: {exc}") from exc
    verdict = str(row[0]) if row else ""
    if verdict.lower() != "ok":
        raise RestoreError(f"база битая: {verdict}")


def restore(
    snapshot: Path | str,
    db_path: Path | str,
    *,
    force: bool = False,
) -> Path:
    """Подменяет базу содержимым снимка; живой файл требует force=True."""
    database = Path(db_path)
    staging = database.with_suffix(database.suffix + ".restore")
    unpack(snapshot, staging)
    if database.exists() and not force:
        staging.unlink(missing_ok=True)
        raise RestoreError("база уже есть — передай force=True, чтобы заменить")
    database.parent.mkdir(parents=True, exist_ok=True)
    for suffix in ("-wal", "-shm"):
        database.with_suffix(database.suffix + suffix).unlink(missing_ok=True)
    staging.replace(database)
    return database
