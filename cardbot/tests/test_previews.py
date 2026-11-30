"""Превью шаблонов: миниатюры есть для каждой темы и отдаются альбомом."""

from __future__ import annotations

from cardbot.cards.previews import PREVIEW_SIZE, preview_paths
from cardbot.cards.themes import THEMES


def test_every_theme_has_a_bundled_preview():
    items = preview_paths()
    assert [key for key, _path in items] == list(THEMES)
    assert all(path.stat().st_size > 0 for _key, path in items)


def test_previews_are_small_thumbnails():
    from PIL import Image

    for _key, path in preview_paths():
        with Image.open(path) as image:
            assert image.size == PREVIEW_SIZE


def test_missing_previews_are_skipped(tmp_path):
    (tmp_path / "dark.png").write_bytes(b"x")
    assert [key for key, _path in preview_paths(tmp_path)] == ["dark"]
    assert preview_paths(tmp_path / "nope") == []
