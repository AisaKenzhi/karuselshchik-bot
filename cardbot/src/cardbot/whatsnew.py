"""R11.6: «что нового» для пользователей — короткие строки по версиям."""

from __future__ import annotations

from datetime import UTC, datetime

from .db import open_db

VERSION = "0.5.0"

NEWS: tuple[str, ...] = (
    "✂️ Длинное видео теперь не отвергается — нарежу на кружки сам",
    "🎁 Триал PRO на 3 дня по кнопке в разделе PRO",
    "🎟 Пакеты генераций: 20 штук без подписки, не сгорают",
)


def news_line() -> str:
    return "Новое: " + " · ".join(NEWS)


class SeenNews:
    """Кому уже показали строку новшеств этой версии — не спамим при каждом /start."""

    def __init__(self, path) -> None:
        self.path = path
        with open_db(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS seen_news ("
                " user_id INTEGER NOT NULL,"
                " version TEXT NOT NULL,"
                " seen_at TEXT NOT NULL,"
                " PRIMARY KEY (user_id, version))"
            )

    def fresh(self, user_id: int, version: str = VERSION) -> bool:
        with open_db(self.path) as conn:
            row = conn.execute(
                "SELECT 1 FROM seen_news WHERE user_id = ? AND version = ?",
                (user_id, version),
            ).fetchone()
        return row is None

    def mark(self, user_id: int, version: str = VERSION) -> None:
        moment = datetime.now(UTC).isoformat(timespec="seconds")
        with open_db(self.path) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO seen_news (user_id, version, seen_at) VALUES (?, ?, ?)",
                (user_id, version, moment),
            )
