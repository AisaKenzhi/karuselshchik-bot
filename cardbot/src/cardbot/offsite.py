"""R8.8: внешнее хранилище бэкапов — шифрование, провайдер-нейтрально.

Локальная копия пишется всегда (backup.py), сюда попадает уже шифрованная:
Fernet (AES-128-CBC + HMAC) ключом из окружения. Провайдер — любой, кого умеет
rclone (S3/B2/Яндекс/ Drive); для тестов и простых серверов — каталог.
"""

from __future__ import annotations

import logging
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Protocol

log = logging.getLogger(__name__)

RETENTION_DAYS = 30


def generate_key() -> str:
    """Новый ключ для BACKUP_ENCRYPTION_KEY: python -m cardbot.offsite."""
    from cryptography.fernet import Fernet

    return Fernet.generate_key().decode()


def encrypt_file(source: Path, target: Path, key: str) -> Path:
    from cryptography.fernet import Fernet

    fernet = Fernet(key.encode())
    target.write_bytes(fernet.encrypt(source.read_bytes()))
    return target


def decrypt_file(source: Path, target: Path, key: str) -> Path:
    from cryptography.fernet import Fernet

    fernet = Fernet(key.encode())
    target.write_bytes(fernet.decrypt(source.read_bytes()))
    return target


class OffsiteTarget(Protocol):
    """Куда складывать шифрованные бэкапы."""

    def put(self, path: Path, remote_name: str) -> None: ...
    def get(self, remote_name: str, target: Path) -> None: ...
    def names(self) -> list[str]: ...
    def remove(self, remote_name: str) -> None: ...


class LocalDirTarget:
    """Каталог — для тестов и простых серверов с примонтированным ведром."""

    def __init__(self, directory: Path | str) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def put(self, path: Path, remote_name: str) -> None:
        (self.directory / remote_name).write_bytes(path.read_bytes())

    def get(self, remote_name: str, target: Path) -> None:
        target.write_bytes((self.directory / remote_name).read_bytes())

    def names(self) -> list[str]:
        return sorted(p.name for p in self.directory.glob("cardbot-*.enc"))

    def remove(self, remote_name: str) -> None:
        (self.directory / remote_name).unlink(missing_ok=True)


class RcloneTarget:
    """Любой провайдер через rclone: `remote:bucket/path` из конфига rclone."""

    def __init__(self, remote: str) -> None:
        self.remote = remote.rstrip("/")

    def put(self, path: Path, remote_name: str) -> None:
        subprocess.run(
            ["rclone", "copyto", str(path), f"{self.remote}/{remote_name}"],  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            check=True, capture_output=True,
        )

    def get(self, remote_name: str, target: Path) -> None:
        subprocess.run(
            ["rclone", "copyto", f"{self.remote}/{remote_name}", str(target)],  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            check=True, capture_output=True,
        )

    def names(self) -> list[str]:
        result = subprocess.run(
            ["rclone", "lsf", self.remote, "--files-only"],  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            check=True, capture_output=True, text=True,
        )
        return sorted(
            line for line in result.stdout.splitlines() if line.endswith(".enc")
        )

    def remove(self, remote_name: str) -> None:
        subprocess.run(
            ["rclone", "deletefile", f"{self.remote}/{remote_name}"],  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            check=True, capture_output=True,
        )


def upload_backup(
    backup: Path,
    target: OffsiteTarget,
    key: str,
    *,
    work_dir: Path | None = None,
) -> str:
    """Шифрует локальный бэкап и уходит в хранилище. Возвращает имя в хранилище."""
    work = work_dir or backup.parent
    encrypted = work / (backup.name + ".enc")
    encrypt_file(backup, encrypted, key)
    try:
        target.put(encrypted, encrypted.name)
    finally:
        encrypted.unlink(missing_ok=True)
    log.info("offsite backup uploaded: %s", encrypted.name)
    return encrypted.name


def verify_backup(
    remote_name: str,
    target: OffsiteTarget,
    key: str,
    *,
    work_dir: Path,
) -> bool:
    """Скачивает и расшифровывает: бэкап реально читается, а не просто лежит."""
    encrypted = work_dir / "verify.enc"
    decrypted = work_dir / "verify.sqlite3.gz"
    try:
        target.get(remote_name, encrypted)
        decrypt_file(encrypted, decrypted, key)
        return decrypted.stat().st_size > 100 and decrypted.read_bytes()[:2] == b"\x1f\x8b"
    except Exception as exc:  # noqa: BLE001 - проверка честно отвечает «не читается»
        log.warning("offsite verify failed: %s", exc)
        return False
    finally:
        encrypted.unlink(missing_ok=True)
        decrypted.unlink(missing_ok=True)


def prune_remote(target: OffsiteTarget, *, retention_days: int = RETENTION_DAYS) -> int:
    """Удаляет шифрованные бэкапы старше срока. Возвращает число удалённых."""
    cutoff = datetime.now(UTC) - timedelta(days=retention_days)
    removed = 0
    for name in target.names():
        # cardbot-YYYYMMDD-HHMMSS.sqlite3.gz.enc
        stamp = name.removeprefix("cardbot-")[:15]
        try:
            moment = datetime.strptime(stamp, "%Y%m%d-%H%M%S").replace(tzinfo=UTC)
        except ValueError:
            continue
        if moment < cutoff:
            target.remove(name)
            removed += 1
    return removed


def target_from_env(remote: str) -> OffsiteTarget:
    """`remote:bucket` — rclone; путь с каталогом или ./ — локальный каталог."""
    if ":" in remote and not remote.startswith(("/", ".")):
        return RcloneTarget(remote)
    return LocalDirTarget(Path(remote))
