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
    "neon": Theme(
        key="neon",
        name="Неон",
        label="⚡️ Неон",
        bg=(8, 10, 22),
        fg=(232, 240, 255),
        accent=(0, 229, 255),
        muted=(150, 170, 205),
        style="dark",
        title_family="inter",
        title_weight=800,
    ),
    "sunset": Theme(
        key="sunset",
        name="Закат",
        label="🌅 Закат",
        bg=(255, 236, 224),
        fg=(58, 26, 40),
        accent=(232, 74, 74),
        muted=(122, 92, 86),
        style="minimal",
        title_family="inter",
        title_weight=800,
    ),
    "brutal": Theme(
        key="brutal",
        name="Брутал",
        label="🧱 Брутал",
        bg=(255, 214, 10),
        fg=(16, 16, 16),
        accent=(255, 45, 60),
        muted=(72, 60, 10),
        style="blocks",
        title_family="inter",
        title_weight=800,
        cta="Сохрани — это работает",
    ),
    "terminal": Theme(
        key="terminal",
        name="Терминал",
        label="💻 Терминал",
        bg=(7, 14, 10),
        fg=(178, 255, 190),
        accent=(57, 255, 120),
        muted=(120, 165, 130),
        style="grid",
        title_family="inter",
        title_weight=700,
    ),
    "pastel": Theme(
        key="pastel",
        name="Пастель",
        label="🌸 Пастель",
        bg=(244, 239, 255),
        fg=(48, 32, 86),
        accent=(147, 92, 255),
        muted=(98, 88, 130),
        style="soft",
        title_family="inter",
        title_weight=800,
    ),
}

DEFAULT_THEME = "minimal"


def get_theme(key: str) -> Theme:
    return THEMES.get(key, THEMES[DEFAULT_THEME])
