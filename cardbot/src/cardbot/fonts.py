from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

ASSETS = Path(__file__).resolve().parent.parent.parent / "assets" / "fonts"
FALLBACK_DIR = Path("/usr/share/fonts/truetype/liberation")

FAMILIES = {
    "inter": ("Inter.ttf", "LiberationSans-Regular.ttf"),
    "caveat": ("Caveat.ttf", "LiberationSans-Italic.ttf"),
}

EMOJI_FONTS = (
    ASSETS / "NotoColorEmoji.ttf",
    Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),
)


@lru_cache(maxsize=1)
def emoji_font() -> ImageFont.FreeTypeFont | None:
    """Цветной шрифт эмодзи — только в его штатном кегле 109; рисуем и уменьшаем."""
    for path in EMOJI_FONTS:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), 109)
            except OSError:
                return None
    return None


@lru_cache(maxsize=256)
def font(family: str, size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    """Загружает вариативный шрифт и выставляет вес. Детерминировано, кэшируется."""
    if size < 8:
        raise ValueError(f"слишком мелкий кегль: {size}")
    variable, fallback = FAMILIES.get(family, FAMILIES["inter"])
    path = ASSETS / variable
    if path.exists():
        loaded = ImageFont.truetype(str(path), size)
        axes = loaded.get_variation_axes()
        if axes:
            values = []
            for axis in axes:
                name = axis["name"]
                if isinstance(name, bytes):
                    name = name.decode("utf-8", "ignore")
                if "weight" in name.lower():
                    values.append(max(axis["minimum"], min(axis["maximum"], weight)))
                else:
                    values.append(axis.get("default", axis["minimum"]))
            loaded.set_variation_by_axes(values)
            return loaded
        return loaded
    return ImageFont.truetype(str(FALLBACK_DIR / fallback), size)
