"""Восстановление базы бота из снимка.

    python scripts/restore.py                       # проверить последний снимок
    python scripts/restore.py --apply               # заменить базу последним снимком
    python scripts/restore.py data/backups/X.gz --apply

Перед `--apply` останови бота: база подменяется целиком.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from cardbot.config import Settings
from cardbot.restore import RestoreError, latest_backup, restore, unpack


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("snapshot", nargs="?", help="файл снимка; по умолчанию последний")
    parser.add_argument("--apply", action="store_true", help="заменить базу снимком")
    args = parser.parse_args(argv)

    settings = Settings.from_env()
    snapshot = Path(args.snapshot) if args.snapshot else latest_backup(settings.backup_dir)
    if snapshot is None:
        print("снимков нет", file=sys.stderr)
        return 1
    try:
        if args.apply:
            restore(snapshot, settings.db_path, force=True)
            print(f"база восстановлена из {snapshot}")
        else:
            with tempfile.TemporaryDirectory() as folder:
                unpack(snapshot, Path(folder) / "check.sqlite3")
            print(f"снимок {snapshot} цел (integrity_check ok)")
    except RestoreError as exc:
        print(f"ошибка: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
