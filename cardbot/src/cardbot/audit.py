"""Журнал действий админа: кто, что и с кем сделал в панели.

Пишется в ту же базу, что и остальные данные, таблицей `audit` (миграция 2).
Нужен, когда один id из ADMIN_IDS снял PRO или стёр пользователя и надо понять,
кто именно.
"""

from __future__ import annotations

import sqlite3
from .plans import Plan
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .db import ClosingConnection

ACTIONS = {
    str(Plan.PRO): "выдал PRO",
    "reset": "сбросил день",
    "forget": "стёр данные",
    "grant_stars": "PRO за звёзды",
    "export": "выгрузил CSV",
    "find": "искал пользователя",
    "ban": "забанил",
    "unban": "разбанил",
    "comp": "компенсировал сбой",
    "dm": "написал пользователю",
    "pro_until": "выдал PRO до даты",
    "broadcast": "сделал рассылку",
    "flag": "переключил флаг",
    "invite_bonus": "бонус за приглашения",
}


@dataclass(frozen=True)
class Entry:
    ts: str
    admin_id: int
    action: str
    target: int | None
    detail: str

    def line(self) -> str:
        when = self.ts.replace("T", " ")[:16]
        label = ACTIONS.get(self.action, self.action)
        who = self.target if self.target is not None else "—"
        tail = f" ({self.detail})" if self.detail else ""
        return f"{when} · {self.admin_id} {label} → {who}{tail}"


class AuditLog:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        with ClosingConnection(str(self.path)) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS audit ("
                " id INTEGER PRIMARY KEY AUTOINCREMENT,"
                " ts TEXT NOT NULL,"
                " admin_id INTEGER NOT NULL,"
                " action TEXT NOT NULL,"
                " target INTEGER,"
                " detail TEXT)"
            )

    def record(
        self,
        admin_id: int,
        action: str,
        target: int | None = None,
        detail: str = "",
        now: datetime | None = None,
    ) -> None:
        moment = (now or datetime.now(UTC)).isoformat(timespec="seconds")
        with ClosingConnection(str(self.path)) as conn:
            conn.execute(
                "INSERT INTO audit (ts, admin_id, action, target, detail) "
                "VALUES (?, ?, ?, ?, ?)",
                (moment, admin_id, action, target, detail or None),
            )

    def recent(self, limit: int = 20) -> list[Entry]:
        with ClosingConnection(str(self.path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT ts, admin_id, action, target, detail FROM audit "
                "ORDER BY id DESC LIMIT ?",
                (max(0, limit),),
            ).fetchall()
        return [
            Entry(
                ts=str(row["ts"]),
                admin_id=int(row["admin_id"]),
                action=str(row["action"]),
                target=int(row["target"]) if row["target"] is not None else None,
                detail=str(row["detail"] or ""),
            )
            for row in rows
        ]
