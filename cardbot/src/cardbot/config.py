from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} должен быть числом, получено {raw!r}") from exc


@dataclass(frozen=True)
class Settings:
    bot_token: str = ""
    bot_username: str = "cardbot"
    data_dir: Path = Path("./data")
    free_daily_limit: int = 5
    pro_daily_limit: int = 200
    pro_code: str = ""
    whisper_model: str = "small"
    public_base_url: str = ""
    card_width: int = 1080
    card_height: int = 1350
    circle_size: int = 640
    max_circle_seconds: float = 60.0
    max_voice_seconds: float = 300.0
    min_source_chars: int = 180
    max_cards: int = 7

    @property
    def db_path(self) -> Path:
        return self.data_dir / "cardbot.sqlite3"

    @property
    def work_dir(self) -> Path:
        return self.data_dir / "work"

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.work_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            bot_token=os.getenv("BOT_TOKEN", "").strip(),
            bot_username=os.getenv("BOT_USERNAME", "cardbot").strip().lstrip("@") or "cardbot",
            data_dir=Path(os.getenv("DATA_DIR", "./data")),
            free_daily_limit=_int_env("FREE_DAILY_LIMIT", 5),
            pro_daily_limit=_int_env("PRO_DAILY_LIMIT", 200),
            pro_code=os.getenv("PRO_CODE", "").strip(),
            whisper_model=os.getenv("WHISPER_MODEL", "small").strip() or "small",
            public_base_url=os.getenv("PUBLIC_BASE_URL", "").strip().rstrip("/"),
            min_source_chars=_int_env("MIN_SOURCE_CHARS", 180),
            max_cards=_int_env("MAX_CARDS", 7),
            max_voice_seconds=_int_env("MAX_VOICE_SECONDS", 300),
        )
