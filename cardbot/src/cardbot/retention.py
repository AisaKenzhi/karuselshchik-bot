"""Автоочистка диска: старые карточки, папки-сироты, рабочие файлы и бэкапы.

Обещание из /history — «храню 20 штук, старые уходят сами» — держится на двух
правилах: по количеству (последние 20 на пользователя) и по сроку (LIBRARY_TTL_DAYS).
"""

from __future__ import annotations

import asyncio
import logging
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .backup import prune_backups
from .config import Settings
from .library import Library
from .service import purge_work

log = logging.getLogger(__name__)

DEFAULT_INTERVAL = 24 * 3600.0


def _drop_folder(folder: Path) -> None:
    shutil.rmtree(folder, ignore_errors=True)
    for sibling in (".zip", ".pdf"):
        (folder.parent / f"{folder.name}{sibling}").unlink(missing_ok=True)


def purge_orphans(
    root: Path | str,
    known: set[str],
    *,
    ttl_days: int,
    now: datetime | None = None,
) -> list[Path]:
    """Каталоги каруселей, на которые нет записи в базе, старше срока удаляются.

    Такие папки остаются после падения между рендером и записью в историю.
    """
    moment = (now or datetime.now(UTC)).timestamp()
    base = Path(root)
    removed: list[Path] = []
    if not base.is_dir():
        return removed
    known_set = {str(Path(path)) for path in known}
    for user_dir in base.iterdir():
        if not user_dir.is_dir():
            continue
        for entry in user_dir.iterdir():
            if str(entry) in known_set:
                continue
            try:
                age = moment - entry.stat().st_mtime
            except OSError:
                continue
            if age <= ttl_days * 86400:
                continue
            if entry.is_dir():
                _drop_folder(entry)
            else:
                entry.unlink(missing_ok=True)
            removed.append(entry)
    return removed


def purge_library(
    library: Library,
    root: Path | str,
    *,
    ttl_days: int,
    now: datetime | None = None,
) -> list[int]:
    """Удаляет записи старше ttl_days вместе с файлами; возвращает их id."""
    if ttl_days < 1:
        raise ValueError("ttl_days должен быть не меньше 1")
    instant = now or datetime.now(UTC)
    cutoff = (instant - timedelta(days=ttl_days)).isoformat(timespec="seconds")
    removed: list[int] = []
    for item in library.expired(cutoff):
        if item.dir:
            _drop_folder(Path(item.dir))
        library.remove(item.id)
        removed.append(item.id)
    purge_orphans(root, library.all_dirs(), ttl_days=ttl_days, now=instant)
    return removed


def purge_all(
    library: Library, settings: Settings, *, now: datetime | None = None
) -> dict[str, int]:
    """Полный проход: история, рабочие каталоги, бэкапы. Возвращает счётчики."""
    items = purge_library(
        library, settings.library_dir, ttl_days=settings.library_ttl_days, now=now
    )
    work = purge_work(settings.work_dir, ttl_hours=settings.work_ttl_hours)
    backups = prune_backups(settings.data_dir / "backups", keep=settings.backup_keep)
    counts = {
        "library": len(items),
        "work": len(work),
        "backups": len(backups),
    }
    if any(counts.values()):
        log.info(
            "retention: карточек удалено %s, рабочих папок %s, бэкапов осталось %s",
            counts["library"],
            counts["work"],
            counts["backups"],
        )
    return counts


async def run_retention(
    library: Library, settings: Settings, *, interval: float = DEFAULT_INTERVAL
) -> None:
    while True:
        try:
            await asyncio.to_thread(purge_all, library, settings)
        except Exception:  # noqa: BLE001 - фоновый цикл не должен умирать
            log.exception("retention failed")
        await asyncio.sleep(interval)
