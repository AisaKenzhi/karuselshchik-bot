from __future__ import annotations

from dataclasses import dataclass

RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    label: str
    bg: RGB
    fg: RGB
    accent: RGB
    muted: RGB
    style: str
    title_family: str
    title_weight: int = 700
    cta: str = "Сохрани, чтобы вернуться, когда понадобится"


THEMES: dict[str, Theme] = {
    "minimal": Theme(
        key="minimal",
        name="Минимализм",
        label="🗒 Минимализм",
        bg=(250, 249, 245),
        fg=(17, 17, 17),
        accent=(255, 74, 46),
        muted=(110, 110, 102),
        style="minimal",
        title_family="inter",
        title_weight=800,
    ),
    "notes": Theme(
        key="notes",
        name="Заметки",
        label="📱 Заметки",
        bg=(255, 252, 240),
        fg=(30, 42, 68),
        accent=(226, 136, 42),
        muted=(116, 114, 104),
        style="notes",
        title_family="caveat",
        title_weight=700,
        cta="Сохрани — пригодится",
    ),
    "dark": Theme(
        key="dark",
        name="Тёмный",
        label="🌙 Тёмный",
        bg=(14, 14, 18),
        fg=(245, 245, 247),
        accent=(182, 255, 60),
        muted=(140, 140, 152),
        style="dark",
        title_family="inter",
        title_weight=800,
    ),
}

DEFAULT_THEME = "minimal"


def get_theme(key: str) -> Theme:
    return THEMES.get(key, THEMES[DEFAULT_THEME])
