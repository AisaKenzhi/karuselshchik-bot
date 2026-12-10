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
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from .cards.formats import CARD_FORMATS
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


@dataclass(frozen=True)
class BrandKit:
    """Именованный бренд-кит (R6.6): акцент, логотип и свой шаблон с форматом.

    Владелец — пользователь (`user`) или команда (`team`); у владельца может
    быть несколько китов, активен один. Активный кит важнее legacy-полей.
    """

    kit_id: int
    owner_kind: str
    owner_id: int
    name: str
    accent: str | None
    logo: str | None
    template: str | None
    fmt: str | None
    active: bool
    created: str


KITS_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS brand_kits ("
    " kit_id INTEGER PRIMARY KEY AUTOINCREMENT,"
    " owner_kind TEXT NOT NULL,"
    " owner_id INTEGER NOT NULL,"
    " name TEXT NOT NULL,"
    " accent TEXT,"
    " logo TEXT,"
    " template TEXT,"
    " fmt TEXT,"
    " active INTEGER NOT NULL DEFAULT 0,"
    " created TEXT NOT NULL)"
)
MAX_KIT_NAME = 48
OWNER_KINDS = ("user", "team")


def _check_kit_name(name: str) -> str:
    cleaned = " ".join((name or "").split())
    if not cleaned:
        raise ValueError("название кита пустое")
    if len(cleaned) > MAX_KIT_NAME:
        raise ValueError(f"название длиннее {MAX_KIT_NAME} символов")
    return cleaned


def _check_owner(owner_kind: str) -> None:
    if owner_kind not in OWNER_KINDS:
        raise ValueError(f"неизвестный владелец кита: {owner_kind}")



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
            conn.execute(KITS_SCHEMA)

    def accent(self, user_id: int) -> RGB | None:
        text = self.accent_text(user_id)
        return parse_color(text) if text else None

    def accent_text(self, user_id: int) -> str | None:
        return self.accent_text_for("user", user_id)

    def accent_text_for(self, owner_kind: str, owner_id: int) -> str | None:
        """Акцент активного кита владельца; для пользователя без китов — legacy."""
        kit = self.active_kit(owner_kind, owner_id)
        if kit is not None:
            return kit.accent
        if owner_kind != "user":
            return None
        with open_db(self.db_path) as conn:
            row = conn.execute(
                "SELECT accent FROM brand WHERE user_id = ?", (owner_id,)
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
        return self.logo_for("user", user_id)

    def logo_for(self, owner_kind: str, owner_id: int) -> Path | None:
        """Логотип активного кита владельца; для пользователя без китов — legacy."""
        kit = self.active_kit(owner_kind, owner_id)
        if kit is not None:
            return self.kit_logo_path(kit)
        if owner_kind != "user":
            return None
        path = self.logo_dir / f"{owner_id}.png"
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
        self.forget_owner("user", user_id)

    # --- бренд-киты (R6.6): несколько брендов у пользователя или команды --

    def _row_to_kit(self, row) -> BrandKit:
        return BrandKit(
            kit_id=int(row["kit_id"]),
            owner_kind=str(row["owner_kind"]),
            owner_id=int(row["owner_id"]),
            name=str(row["name"]),
            accent=str(row["accent"]) if row["accent"] else None,
            logo=str(row["logo"]) if row["logo"] else None,
            template=str(row["template"]) if row["template"] else None,
            fmt=str(row["fmt"]) if row["fmt"] else None,
            active=bool(row["active"]),
            created=str(row["created"]),
        )

    def create_kit(self, owner_kind: str, owner_id: int, name: str) -> int:
        """Новый кит. Первый кит пользователя наследует legacy-акцент и логотип
        и сразу становится активным — переключаться после одного кита не нужно."""
        _check_owner(owner_kind)
        cleaned = _check_kit_name(name)
        first = not self.kits(owner_kind, owner_id)
        accent = self.accent_text(owner_id) if owner_kind == "user" and first else None
        logo_name = None
        with open_db(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO brand_kits"
                " (owner_kind, owner_id, name, accent, logo, active, created)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    owner_kind,
                    owner_id,
                    cleaned,
                    accent,
                    logo_name,
                    1 if first else 0,
                    time.strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            kit_id = int(cursor.lastrowid)
        if first and owner_kind == "user":
            legacy = self.logo_dir / f"{owner_id}.png"
            if legacy.is_file():
                target = self.logo_dir / f"kit{kit_id}.png"
                target.write_bytes(legacy.read_bytes())
                with open_db(self.db_path) as conn:
                    conn.execute(
                        "UPDATE brand_kits SET logo = ? WHERE kit_id = ?",
                        (target.name, kit_id),
                    )
        return kit_id

    def kits(self, owner_kind: str, owner_id: int) -> list[BrandKit]:
        _check_owner(owner_kind)
        with open_db(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM brand_kits WHERE owner_kind = ? AND owner_id = ?"
                " ORDER BY kit_id",
                (owner_kind, owner_id),
            ).fetchall()
        return [self._row_to_kit(row) for row in rows]

    def kit(self, kit_id: int) -> BrandKit | None:
        with open_db(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM brand_kits WHERE kit_id = ?", (kit_id,)
            ).fetchone()
        return self._row_to_kit(row) if row else None

    def rename_kit(self, kit_id: int, name: str) -> None:
        cleaned = _check_kit_name(name)
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET name = ? WHERE kit_id = ?", (cleaned, kit_id)
            )

    def set_active_kit(self, owner_kind: str, owner_id: int, kit_id: int | None) -> None:
        """Включает кит владельца (None — выключить все). Чужой кит — ошибка."""
        _check_owner(owner_kind)
        if kit_id is not None:
            kit = self.kit(kit_id)
            if kit is None or kit.owner_kind != owner_kind or kit.owner_id != owner_id:
                raise ValueError("это не ваш бренд-кит")
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET active = 0 WHERE owner_kind = ? AND owner_id = ?",
                (owner_kind, owner_id),
            )
            if kit_id is not None:
                conn.execute(
                    "UPDATE brand_kits SET active = 1 WHERE kit_id = ?", (kit_id,)
                )

    def active_kit(self, owner_kind: str, owner_id: int) -> BrandKit | None:
        _check_owner(owner_kind)
        with open_db(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM brand_kits WHERE owner_kind = ? AND owner_id = ? AND active = 1",
                (owner_kind, owner_id),
            ).fetchone()
        return self._row_to_kit(row) if row else None

    def set_kit_accent(self, kit_id: int, value: str) -> RGB | None:
        color = parse_color(value)
        if color is None:
            return None
        text = f"#{color[0]:02X}{color[1]:02X}{color[2]:02X}"
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET accent = ? WHERE kit_id = ?", (text, kit_id)
            )
        return color

    def clear_kit_accent(self, kit_id: int) -> None:
        with open_db(self.db_path) as conn:
            conn.execute("UPDATE brand_kits SET accent = NULL WHERE kit_id = ?", (kit_id,))

    def set_kit_template(self, kit_id: int, template: str | None) -> None:
        if template is not None and template not in THEMES:
            raise ValueError(f"неизвестный шаблон: {template}")
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET template = ? WHERE kit_id = ?", (template, kit_id)
            )

    def set_kit_format(self, kit_id: int, fmt: str | None) -> None:
        if fmt is not None and fmt not in CARD_FORMATS:
            raise ValueError(f"неизвестный формат: {fmt}")
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET fmt = ? WHERE kit_id = ?", (fmt, kit_id)
            )

    def kit_logo_path(self, kit: BrandKit) -> Path | None:
        if not kit.logo:
            return None
        path = self.logo_dir / kit.logo
        return path if path.is_file() else None

    def save_kit_logo(self, kit_id: int, data: bytes) -> Path:
        kit = self.kit(kit_id)
        if kit is None:
            raise ValueError(f"кит {kit_id} не найден")
        try:
            with Image.open(io.BytesIO(data)) as raw:
                mark = raw.convert("RGBA")
        except Exception as exc:
            raise ValueError("это не картинка") from exc
        if mark.width < 8 or mark.height < 8:
            raise ValueError("слишком маленькая картинка")
        mark.thumbnail((LOGO_STORE_PX, LOGO_STORE_PX), Image.LANCZOS)
        self.logo_dir.mkdir(parents=True, exist_ok=True)
        path = self.logo_dir / f"kit{kit_id}.png"
        mark.save(path, "PNG", optimize=True)
        with open_db(self.db_path) as conn:
            conn.execute(
                "UPDATE brand_kits SET logo = ? WHERE kit_id = ?", (path.name, kit_id)
            )
        return path

    def clear_kit_logo(self, kit_id: int) -> None:
        kit = self.kit(kit_id)
        if kit and kit.logo:
            (self.logo_dir / kit.logo).unlink(missing_ok=True)
        with open_db(self.db_path) as conn:
            conn.execute("UPDATE brand_kits SET logo = NULL WHERE kit_id = ?", (kit_id,))

    def delete_kit(self, kit_id: int) -> None:
        kit = self.kit(kit_id)
        if kit is None:
            return
        if kit.logo:
            (self.logo_dir / kit.logo).unlink(missing_ok=True)
        with open_db(self.db_path) as conn:
            conn.execute("DELETE FROM brand_kits WHERE kit_id = ?", (kit_id,))

    def forget_owner(self, owner_kind: str, owner_id: int) -> None:
        for kit in self.kits(owner_kind, owner_id):
            self.delete_kit(kit.kit_id)

