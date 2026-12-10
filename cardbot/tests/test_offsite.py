"""R8.8: внешнее хранилище бэкапов — шифрование, загрузка/скачивание, ретенция."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from cryptography.fernet import Fernet

from cardbot.offsite import (
    LocalDirTarget,
    decrypt_file,
    encrypt_file,
    generate_key,
    prune_remote,
    target_from_env,
    upload_backup,
    verify_backup,
)

KEY = generate_key()


def make_backup(tmp_path, name="cardbot-20260101-120000.sqlite3.gz"):
    backup = tmp_path / name
    backup.write_bytes(b"\x1f\x8b" + b"backup-bytes" * 100)
    return backup


def test_encrypt_roundtrip(tmp_path):
    source = make_backup(tmp_path)
    encrypted = tmp_path / "enc"
    decrypted = tmp_path / "dec"
    encrypt_file(source, encrypted, KEY)
    assert encrypted.read_bytes() != source.read_bytes(), "шифротекст не должен совпадать"
    decrypt_file(encrypted, decrypted, KEY)
    assert decrypted.read_bytes() == source.read_bytes()


def test_wrong_key_fails(tmp_path):
    source = make_backup(tmp_path)
    encrypted = tmp_path / "enc"
    encrypt_file(source, encrypted, KEY)
    import pytest
    from cryptography.fernet import InvalidToken

    with pytest.raises(InvalidToken):
        decrypt_file(encrypted, tmp_path / "dec", generate_key())


def test_upload_and_verify(tmp_path):
    """Приёмка: загрузка и скачивание проверены."""
    backup = make_backup(tmp_path)
    target = LocalDirTarget(tmp_path / "remote")
    name = upload_backup(backup, target, KEY, work_dir=tmp_path)
    assert name.endswith(".enc")
    assert verify_backup(name, target, KEY, work_dir=tmp_path)
    # зашифрованный файл не раскрывает содержимое
    raw = (tmp_path / "remote" / name).read_bytes()
    assert b"backup-bytes" not in raw


def test_prune_remote_30_days(tmp_path):
    target = LocalDirTarget(tmp_path / "remote")
    old_stamp = (datetime.now(UTC) - timedelta(days=40)).strftime("%Y%m%d-%H%M%S")
    new_stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    for stamp in (old_stamp, new_stamp):
        backup = make_backup(tmp_path, f"cardbot-{stamp}.sqlite3.gz")
        upload_backup(backup, target, KEY, work_dir=tmp_path)
    removed = prune_remote(target)
    assert removed == 1
    names = target.names()
    assert len(names) == 1 and new_stamp in names[0]


def test_target_from_env_routing(tmp_path):
    from cardbot.offsite import RcloneTarget

    assert isinstance(target_from_env("b2:mybucket/backups"), RcloneTarget)
    assert isinstance(target_from_env(str(tmp_path)), LocalDirTarget)


def test_key_from_env_documented():
    """Ключи только из окружения: generate_key для первичной генерации."""
    key = generate_key()
    Fernet(key.encode())  # валидный ключ
