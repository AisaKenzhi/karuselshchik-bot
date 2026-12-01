"""Бренд пользователя: акцентный цвет и логотип на финальной карточке.

Цвет хранится в таблице `brand`, логотип — файлом `data/brand/<id>.png`,
поэтому файл можно отдать рендеру без похода в Telegram. Акцент ставится
только на те шаблоны, где он читается на фоне (контраст WCAG 4.5:1),
остальные остаются с родным цветом темы.
"""

from __future__ import annotations

import io
import re
import time
from dataclasses import replace
from pathlib import Path

from PIL import Image

from .cards.themes import THEMES, Theme
from .db import open_db

RGB = tuple[int, int, int]

MIN_CONTRAST = 4.5
LOGO_MAX_SHARE = 0.12
LOGO_STORE_PX = 512

_HEX = re.compile(r"^#?([0-9a-fA-F]{6})$")


def parse_color(value: str) -> RGB | None:
    """`#FF4A2E`, `ff4a2e` → (255, 74, 46); всё остальное — None."""
    match = _HEX.match((value or "").strip())
    if not match:
        return None
    digits = match.group(1)
    return (int(digits[0:2], 16), int(digits[2:4], 16), int(digits[4:6], 16))


def _channel(value: int) -> float:
    c = value / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(color: RGB) -> float:
    r, g, b = (_channel(v) for v in color)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(first: RGB, second: RGB) -> float:
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def readable_on(color: RGB, background: RGB) -> bool:
    return contrast_ratio(color, background) >= MIN_CONTRAST


def usable_themes(color: RGB) -> list[str]:
    """Шаблоны, на фоне которых акцент читается."""
    return [key for key, theme in THEMES.items() if readable_on(color, theme.bg)]


def brand_theme(theme: Theme, accent: RGB | None) -> Theme:
    """Тема с акцентом пользователя там, где он читается; иначе родной акцент."""
    if accent is not None and readable_on(accent, theme.bg):
        return replace(theme, accent=tuple(accent))
    return theme


def logo_signature(path: Path | None) -> str:
    """Отпечаток логотипа для ключа кэша: правка файла сбрасывает кэш."""
    if path is None:
        return ""
    try:
        stat = path.stat()
    except OSError:
        return ""
    return f"{path.name}:{stat.st_mtime_ns}:{stat.st_size}"


class BrandStore:
    """Акцент и логотип одного пользователя."""

    def __init__(self, db_path: Path | str, logo_dir: Path | str) -> None:
        self.db_path = Path(db_path)
        self.logo_dir = Path(logo_dir)
        with open_db(self.db_path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS brand ("
                " user_id INTEGER PRIMARY KEY,"
                " accent TEXT NOT NULL,"
                " updated TEXT)"
            )

    def accent(self, user_id: int) -> RGB | None:
        text = self.accent_text(user_id)
        return parse_color(text) if text else None

    def accent_text(self, user_id: int) -> str | None:
        with open_db(self.db_path) as conn:
            row = conn.execute(
                "SELECT accent FROM brand WHERE user_id = ?", (user_id,)
            ).fetchone()
        return str(row["accent"]) if row else None

    def set_accent(self, user_id: int, value: str) -> RGB | None:
        color = parse_color(value)
        if color is None:
            return None
        text = f"#{color[0]:02X}{color[1]:02X}{color[2]:02X}"
        with open_db(self.db_path) as conn:
            conn.execute(
                "INSERT INTO brand(user_id, accent, updated) VALUES(?, ?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET accent = excluded.accent,"
                " updated = excluded.updated",
                (user_id, text, time.strftime("%Y-%m-%d %H:%M:%S")),
            )
        return color

    def clear_accent(self, user_id: int) -> None:
        with open_db(self.db_path) as conn:
            conn.execute("DELETE FROM brand WHERE user_id = ?", (user_id,))

    def logo(self, user_id: int) -> Path | None:
        path = self.logo_dir / f"{user_id}.png"
        return path if path.is_file() else None

    def save_logo(self, user_id: int, data: bytes) -> Path:
        """Проверяет картинку, уменьшает до 512 px и кладёт файлом пользователя."""
        try:
            with Image.open(io.BytesIO(data)) as raw:
                mark = raw.convert("RGBA")
        except Exception as exc:  # Pillow кидает разные типы на битых файлах
            raise ValueError("это не картинка") from exc
        if mark.width < 8 or mark.height < 8:
            raise ValueError("слишком маленькая картинка")
        mark.thumbnail((LOGO_STORE_PX, LOGO_STORE_PX), Image.LANCZOS)
        self.logo_dir.mkdir(parents=True, exist_ok=True)
        path = self.logo_dir / f"{user_id}.png"
        mark.save(path, "PNG", optimize=True)
        return path

    def clear_logo(self, user_id: int) -> None:
        (self.logo_dir / f"{user_id}.png").unlink(missing_ok=True)

    def forget(self, user_id: int) -> None:
        self.clear_accent(user_id)
        self.clear_logo(user_id)
