"""Пользовательские настройки оформления — пресет субтитров (R5.2)."""

from __future__ import annotations

from .circle.subs import DEFAULT_STYLE, SUB_STYLES
from .db import open_db


class Prefs:
    def __init__(self, path) -> None:
        self.path = path
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS prefs ("
                " user_id INTEGER PRIMARY KEY,"
                " sub_style TEXT NOT NULL DEFAULT '',"
                " music TEXT NOT NULL DEFAULT '')"
            )
            columns = {
                str(row[1]) for row in conn.execute("PRAGMA table_info(prefs)").fetchall()
            }
            if "music" not in columns:
                conn.execute("ALTER TABLE prefs ADD COLUMN music TEXT NOT NULL DEFAULT ''")

    def sub_style(self, user_id: int) -> str:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT sub_style FROM prefs WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["sub_style"] not in SUB_STYLES:
            return DEFAULT_STYLE
        return str(row["sub_style"])

    def music(self, user_id: int) -> str:
        """Режим звука кружков: off — оригинал, on — музыка с ducking, mute — тишина."""
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT music FROM prefs WHERE user_id = ?", (user_id,)
            ).fetchone()
        if row is None or row["music"] not in ("off", "on", "mute"):
            return "off"
        return str(row["music"])

    def set_music(self, user_id: int, mode: str) -> None:
        if mode not in ("off", "on", "mute"):
            raise ValueError(f"неизвестный режим: {mode}")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO prefs (user_id, music) VALUES (?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET music = excluded.music",
                (user_id, mode),
            )

    def set_sub_style(self, user_id: int, style: str) -> None:
        if style not in SUB_STYLES:
            raise ValueError(f"неизвестный пресет: {style}")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO prefs (user_id, sub_style) VALUES (?, ?)"
                " ON CONFLICT(user_id) DO UPDATE SET sub_style = excluded.sub_style",
                (user_id, style),
            )


MUSIC_MODES = ("off", "on", "mute")


def _music_migration_guard() -> None:  # pragma: no cover - документация в комментарии
    pass
