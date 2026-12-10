from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "on"}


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
    pro_days: int = 30
    trial_days: int = 3
    pro_stars: int = 100
    pro_stars_b: int = 100
    pack_size: int = 20
    pack_stars: int = 50
    referral_days: int = 7
    reminder_hours: int = 24
    admin_ids: str = ""
    required_channel: str = "kenzhiraw"
    whisper_model: str = "small"
    whisper_device: str = "cpu"
    whisper_preload: bool = False
    whisper_language: str = "auto"
    public_base_url: str = ""
    card_width: int = 1080
    card_height: int = 1350
    circle_size: int = 640
    max_circle_seconds: float = 60.0
    max_voice_seconds: float = 300.0
    max_upload_mb: int = 20
    min_source_chars: int = 180
    max_cards: int = 7
    heavy_slots: int = 2
    queue_limit: int = 4
    rate_per_minute: int = 10
    task_timeout_seconds: float = 240.0
    work_ttl_hours: int = 6
    library_ttl_days: int = 30
    backup_keep: int = 7
    backup_offsite: str = ""
    backup_key: str = ""
    send_as_documents: bool = False

    @property
    def db_path(self) -> Path:
        return self.data_dir / "cardbot.sqlite3"

    @property
    def work_dir(self) -> Path:
        return self.data_dir / "work"

    @property
    def backup_dir(self) -> Path:
        return self.data_dir / "backups"

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.library_dir.mkdir(parents=True, exist_ok=True)

    @property
    def library_dir(self) -> Path:
        return self.data_dir / "library"

    @property
    def admins(self) -> frozenset[int]:
        """Список админов из ADMIN_IDS=1,2,3."""
        found = set()
        for part in self.admin_ids.replace(" ", "").split(","):
            if part.isdigit():
                found.add(int(part))
        return frozenset(found)

    def validate(self) -> Settings:
        """Проверяет окружение до запуска: понятная ошибка лучше падения в хендлере."""
        problems: list[str] = []
        if not re.fullmatch(r"[A-Za-z0-9_]{3,32}", self.bot_username):
            problems.append("BOT_USERNAME: только латиница, цифры и _, 3–32 символа")
        if self.required_channel and not re.fullmatch(
            r"[A-Za-z0-9_]{4,64}", self.required_channel
        ):
            problems.append("REQUIRED_CHANNEL: имя канала без @, 4–64 символа")
        if self.public_base_url and not self.public_base_url.startswith(
            ("http://", "https://")
        ):
            problems.append("PUBLIC_BASE_URL: только http:// или https://")
        checks = [
            ("FREE_DAILY_LIMIT", self.free_daily_limit, 0),
            ("PRO_DAILY_LIMIT", self.pro_daily_limit, self.free_daily_limit),
            ("PRO_DAYS", self.pro_days, 1),
            ("PRO_STARS", self.pro_stars, 1),
            ("REFERRAL_DAYS", self.referral_days, 0),
            ("REMINDER_HOURS", self.reminder_hours, 1),
            ("MAX_CARDS", self.max_cards, 1),
            ("MIN_SOURCE_CHARS", self.min_source_chars, 40),
            ("HEAVY_SLOTS", self.heavy_slots, 1),
            ("QUEUE_LIMIT", self.queue_limit, 0),
            ("RATE_PER_MINUTE", self.rate_per_minute, 1),
            ("WORK_TTL_HOURS", self.work_ttl_hours, 1),
            ("LIBRARY_TTL_DAYS", self.library_ttl_days, 1),
            ("BACKUP_KEEP", self.backup_keep, 1),
            ("MAX_UPLOAD_MB", self.max_upload_mb, 1),
        ]
        for name, value, minimum in checks:
            if value < minimum:
                problems.append(f"{name}: {value}, нужно не меньше {minimum}")
        if self.max_cards > 10:
            problems.append("MAX_CARDS: больше 10 карточек не поддерживается")
        if self.task_timeout_seconds <= 0:
            problems.append("TASK_TIMEOUT_SECONDS: должно быть больше 0")
        if problems:
            raise ValueError("неверные настройки:\n- " + "\n- ".join(problems))
        return self

    @classmethod
    def from_env(cls) -> Settings:
        settings = cls(
            bot_token=os.getenv("BOT_TOKEN", "").strip(),
            bot_username=os.getenv("BOT_USERNAME", "cardbot").strip().lstrip("@") or "cardbot",
            data_dir=Path(os.getenv("DATA_DIR", "./data")),
            free_daily_limit=_int_env("FREE_DAILY_LIMIT", 5),
            pro_daily_limit=_int_env("PRO_DAILY_LIMIT", 200),
            pro_code=os.getenv("PRO_CODE", "").strip(),
            pro_days=_int_env("PRO_DAYS", 30),
            trial_days=_int_env("TRIAL_DAYS", 3),
            pro_stars=_int_env("PRO_STARS", 100),
            pro_stars_b=_int_env("PRO_STARS_B", 100),
            pack_size=_int_env("PACK_SIZE", 20),
            pack_stars=_int_env("PACK_STARS", 50),
            referral_days=_int_env("REFERRAL_DAYS", 7),
            reminder_hours=_int_env("REMINDER_HOURS", 24),
            admin_ids=os.getenv("ADMIN_IDS", "").strip(),
            required_channel=os.getenv("REQUIRED_CHANNEL", "kenzhiraw").strip().lstrip("@"),
            whisper_model=os.getenv("WHISPER_MODEL", "small").strip() or "small",
            whisper_device=os.getenv("WHISPER_DEVICE", "cpu").strip() or "cpu",
            whisper_preload=_bool_env("WHISPER_PRELOAD"),
            whisper_language=os.getenv("WHISPER_LANGUAGE", "auto").strip() or "auto",
            public_base_url=os.getenv("PUBLIC_BASE_URL", "").strip().rstrip("/"),
            min_source_chars=_int_env("MIN_SOURCE_CHARS", 180),
            max_cards=_int_env("MAX_CARDS", 7),
            max_voice_seconds=_int_env("MAX_VOICE_SECONDS", 300),
            max_upload_mb=_int_env("MAX_UPLOAD_MB", 20),
            heavy_slots=_int_env("HEAVY_SLOTS", 2),
            queue_limit=_int_env("QUEUE_LIMIT", 4),
            rate_per_minute=_int_env("RATE_PER_MINUTE", 10),
            task_timeout_seconds=float(_int_env("TASK_TIMEOUT_SECONDS", 240)),
            work_ttl_hours=_int_env("WORK_TTL_HOURS", 6),
            library_ttl_days=_int_env("LIBRARY_TTL_DAYS", 30),
            backup_keep=_int_env("BACKUP_KEEP", 7),
            backup_offsite=os.getenv("BACKUP_OFFSITE", "").strip(),
            backup_key=os.getenv("BACKUP_ENCRYPTION_KEY", "").strip(),
            send_as_documents=_bool_env("SEND_AS_DOCUMENTS"),
        )
        return settings.validate()
