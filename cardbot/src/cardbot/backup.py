"""Ежедневные бэкапы sqlite: копия через онлайн-backup API и ротация.

Файл базы копируется через sqlite3.Connection.backup, поэтому бэкап консистентен
даже когда бот пишет: обычное копирование файла на живой базе может дать битый снимок.
"""

from __future__ import annotations

import asyncio
import gzip
import logging
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

log = logging.getLogger(__name__)

DEFAULT_KEEP = 7
DEFAULT_INTERVAL = 24 * 3600.0


def backup_database(
    db_path: Path | str,
    backup_dir: Path | str,
    *,
    keep: int = DEFAULT_KEEP,
    now: datetime | None = None,
) -> Path:
    """Делает сжатый снимок базы и оставляет keep последних файлов."""
    source = Path(db_path)
    if not source.exists():
        raise FileNotFoundError(f"нет базы {source}")
    folder = Path(backup_dir)
    folder.mkdir(parents=True, exist_ok=True)
    moment = (now or datetime.now(UTC)).strftime("%Y%m%d-%H%M%S")
    target = folder / f"cardbot-{moment}.sqlite3.gz"
    raw = folder / f".{target.stem}.tmp"

    with sqlite3.connect(source) as src, sqlite3.connect(raw) as dst:
        src.backup(dst)

    with raw.open("rb") as fin, gzip.open(target, "wb") as fout:
        while chunk := fin.read(1 << 20):
            fout.write(chunk)
    raw.unlink(missing_ok=True)

    prune_backups(folder, keep=keep)
    return target


def prune_backups(backup_dir: Path | str, *, keep: int = DEFAULT_KEEP) -> list[Path]:
    """Удаляет старые снимки, возвращает то, что осталось."""
    if keep < 1:
        raise ValueError("нужно оставлять хотя бы один бэкап")
    folder = Path(backup_dir)
    if not folder.is_dir():
        return []
    files = sorted(folder.glob("cardbot-*.sqlite3.gz"), reverse=True)
    for stale in files[keep:]:
        stale.unlink(missing_ok=True)
    return files[:keep]


async def run_backups(
    db_path: Path | str,
    backup_dir: Path | str,
    *,
    interval: float = DEFAULT_INTERVAL,
    keep: int = DEFAULT_KEEP,
    offsite_remote: str = "",
    offsite_key: str = "",
) -> None:
    while True:
        try:
            path = await asyncio.to_thread(
                backup_database, db_path, backup_dir, keep=keep
            )
            log.info("backup written: %s", path)
            if offsite_remote and offsite_key:
                try:
                    from .offsite import prune_remote, target_from_env, upload_backup

                    target = target_from_env(offsite_remote)
                    await asyncio.to_thread(upload_backup, path, target, offsite_key)
                    await asyncio.to_thread(prune_remote, target)
                except Exception:  # noqa: BLE001 - сеть отвалилась: локальная копия есть
                    log.exception("offsite backup failed — локальная копия на месте")
        except Exception:  # noqa: BLE001 - фоновый цикл не должен умирать
            log.exception("backup failed")
        await asyncio.sleep(interval)
