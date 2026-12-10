"""Края эксплуатационных проверок: healthcheck, шрифты и очистка сирот."""

from __future__ import annotations

import os
import runpy
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from cardbot import fonts, healthcheck
from cardbot.retention import purge_orphans


def _database(root):
    root.mkdir(parents=True, exist_ok=True)
    path = root / "cardbot.sqlite3"
    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS t (id INTEGER)")
    return path


def test_healthcheck_reports_quick_check_failure(tmp_path, monkeypatch):
    root = tmp_path / "data"
    _database(root)

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def execute(self, query):
            return self

        def fetchone(self):
            return ("corruption",)

    monkeypatch.setattr(healthcheck.sqlite3, "connect", lambda *args, **kwargs: FakeConnection())

    assert any("quick_check" in problem for problem in healthcheck.check(root))


def test_healthcheck_reports_disk_stat_write_probe_and_preload_errors(tmp_path, monkeypatch):
    root = tmp_path / "data"
    _database(root)
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: "/usr/bin/ffmpeg")

    def broken_usage(path):
        raise OSError("I/O error")

    monkeypatch.setattr(healthcheck.shutil, "disk_usage", broken_usage)
    monkeypatch.setenv("WHISPER_PRELOAD", "1")
    monkeypatch.setenv("WHISPER_MODEL", "tiny")

    problems = healthcheck.check(root)

    assert any("не удалось узнать свободное место" in problem for problem in problems)
    assert any("модель whisper tiny" in problem for problem in problems)


def test_healthcheck_reports_unwritable_data_dir(tmp_path, monkeypatch):
    root = tmp_path / "data"
    _database(root)
    monkeypatch.setattr(healthcheck.shutil, "which", lambda name: "/usr/bin/ffmpeg")
    original_write = healthcheck.Path.write_text

    def refusing_write(self, *args, **kwargs):
        if self.name == ".healthcheck":
            raise OSError("read-only filesystem")
        return original_write(self, *args, **kwargs)

    monkeypatch.setattr(healthcheck.Path, "write_text", refusing_write)

    assert any("нельзя писать" in problem for problem in healthcheck.check(root))


def test_healthcheck_main_and_module_entrypoint_return_failure(monkeypatch, tmp_path, capsys):
    missing = tmp_path / "missing-data"
    monkeypatch.setenv("DATA_DIR", str(missing))

    assert healthcheck.main() == 1
    assert "нет папки данных" in capsys.readouterr().err

    with pytest.raises(SystemExit) as caught:
        runpy.run_path(str(healthcheck.__file__), run_name="__main__")
    assert caught.value.code == 1


def test_emoji_font_missing_broken_and_loadable_paths(monkeypatch, tmp_path):
    fonts.emoji_font.cache_clear()
    monkeypatch.setattr(fonts, "EMOJI_FONTS", (tmp_path / "missing.ttf",))
    assert fonts.emoji_font() is None

    broken = tmp_path / "broken.ttf"
    broken.write_bytes(b"not a font")
    monkeypatch.setattr(fonts, "EMOJI_FONTS", (broken,))

    def broken_truetype(path, size):
        raise OSError("bad font")

    monkeypatch.setattr(fonts.ImageFont, "truetype", broken_truetype)
    fonts.emoji_font.cache_clear()
    assert fonts.emoji_font() is None

    sentinel = object()
    monkeypatch.setattr(fonts.ImageFont, "truetype", lambda path, size: sentinel)
    fonts.emoji_font.cache_clear()
    assert fonts.emoji_font() is sentinel
    fonts.emoji_font.cache_clear()


def test_font_rejects_tiny_size_and_uses_nonvariable_or_fallback_fonts(monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="слишком мелкий"):
        fonts.font("inter", 4)

    class NonVariableFont:
        def get_variation_axes(self):
            return []

    loaded = NonVariableFont()
    monkeypatch.setattr(fonts.ImageFont, "truetype", lambda path, size: loaded)
    fonts.font.cache_clear()
    assert fonts.font("inter", 20) is loaded

    monkeypatch.setattr(fonts, "ASSETS", tmp_path / "empty-fonts")
    fonts.font.cache_clear()
    assert fonts.font("inter", 21) is loaded
    fonts.font.cache_clear()


def test_purge_orphans_skips_known_fresh_and_broken_entries(tmp_path):
    root = tmp_path / "library"
    user = root / "7"
    user.mkdir(parents=True)
    stamp = (datetime.now(UTC) - timedelta(days=40)).timestamp()

    known = user / "known"
    known.mkdir()
    os.utime(known, (stamp, stamp))
    fresh = user / "fresh-file"
    fresh.write_text("new", encoding="utf-8")
    stale_file = user / "stale-file"
    stale_file.write_text("old", encoding="utf-8")
    os.utime(stale_file, (stamp, stamp))
    broken = user / "broken-link"
    os.symlink(tmp_path / "missing-target", broken)
    top_file = root / "not-a-user-dir"
    top_file.write_text("x", encoding="utf-8")

    removed = purge_orphans(root, {str(known)}, ttl_days=30)

    assert removed == [stale_file]
    assert known.exists()
    assert fresh.exists()
    assert broken.is_symlink()
    assert top_file.exists()
    assert purge_orphans(tmp_path / "missing-root", set(), ttl_days=30) == []
