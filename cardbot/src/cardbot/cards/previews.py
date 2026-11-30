"""Превью шаблонов: картинки-миниатюры для быстрого выбора без рендера."""

from __future__ import annotations

from pathlib import Path

from .themes import THEMES

PREVIEWS_DIR = Path(__file__).resolve().parents[3] / "assets" / "previews"

PREVIEW_SIZE = (540, 675)


def preview_paths(root: Path = PREVIEWS_DIR) -> list[tuple[str, Path]]:
    """Только существующие миниатюры, в порядке THEMES."""
    found: list[tuple[str, Path]] = []
    for key in THEMES:
        path = root / f"{key}.png"
        if path.exists():
            found.append((key, path))
    return found
