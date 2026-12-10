"""R7.7: модерация — жалобы на карусели, скрытие, заблокированные темы."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from .db import open_db


@dataclass(frozen=True)
class Report:
    report_id: int
    item_id: int
    reporter_id: int
    reason: str
    created_at: str


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class Moderation:
    def __init__(self, path) -> None:
        self.path = path
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS reports ("
                " report_id INTEGER PRIMARY KEY AUTOINCREMENT,"
                " item_id INTEGER NOT NULL,"
                " reporter_id INTEGER NOT NULL,"
                " reason TEXT NOT NULL DEFAULT '',"
                " created_at TEXT NOT NULL,"
                " resolved_at TEXT)"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS hidden_items ("
                " item_id INTEGER PRIMARY KEY,"
                " hidden_at TEXT NOT NULL,"
                " by_admin INTEGER NOT NULL)"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS blocked_themes ("
                " theme TEXT PRIMARY KEY,"
                " reason TEXT NOT NULL DEFAULT '',"
                " created_at TEXT NOT NULL)"
            )

    # ── жалобы ──
    def report(self, item_id: int, reporter_id: int, reason: str = "") -> int:
        with open_db(self.path) as conn:
            cursor = conn.execute(
                "INSERT INTO reports (item_id, reporter_id, reason, created_at)"
                " VALUES (?, ?, ?, ?)",
                (item_id, reporter_id, reason[:500], _now()),
            )
            return int(cursor.lastrowid)

    def pending(self, limit: int = 20) -> list[Report]:
        with open_db(self.path) as conn:
            rows = conn.execute(
                "SELECT report_id, item_id, reporter_id, reason, created_at"
                " FROM reports WHERE resolved_at IS NULL ORDER BY report_id LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            Report(int(r["report_id"]), int(r["item_id"]), int(r["reporter_id"]),
                   str(r["reason"]), str(r["created_at"]))
            for r in rows
        ]

    def resolve(self, report_id: int) -> bool:
        with open_db(self.path) as conn:
            cursor = conn.execute(
                "UPDATE reports SET resolved_at = ? WHERE report_id = ? AND resolved_at IS NULL",
                (_now(), report_id),
            )
            return cursor.rowcount == 1

    # ── скрытие каруселей ──
    def hide_item(self, item_id: int, by_admin: int) -> None:
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO hidden_items (item_id, hidden_at, by_admin) VALUES (?, ?, ?)"
                " ON CONFLICT(item_id) DO NOTHING",
                (item_id, _now(), by_admin),
            )

    def unhide_item(self, item_id: int) -> bool:
        with open_db(self.path) as conn:
            cursor = conn.execute(
                "DELETE FROM hidden_items WHERE item_id = ?", (item_id,)
            )
            return cursor.rowcount == 1

    def is_hidden(self, item_id: int) -> bool:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT 1 FROM hidden_items WHERE item_id = ?", (item_id,)
            ).fetchone()
        return row is not None

    # ── заблокированные темы ──
    def block_theme(self, theme: str, reason: str = "") -> None:
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT INTO blocked_themes (theme, reason, created_at) VALUES (?, ?, ?)"
                " ON CONFLICT(theme) DO NOTHING",
                (theme, reason[:300], _now()),
            )

    def unblock_theme(self, theme: str) -> bool:
        with open_db(self.path) as conn:
            cursor = conn.execute(
                "DELETE FROM blocked_themes WHERE theme = ?", (theme,)
            )
            return cursor.rowcount == 1

    def is_blocked(self, theme: str) -> bool:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT 1 FROM blocked_themes WHERE theme = ?", (theme,)
            ).fetchone()
        return row is not None

    def blocked_themes(self) -> list[str]:
        with open_db(self.path) as conn:
            rows = conn.execute(
                "SELECT theme FROM blocked_themes ORDER BY theme"
            ).fetchall()
        return [str(r["theme"]) for r in rows]
