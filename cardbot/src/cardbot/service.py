"""Слой приложения: генерация карусели и кружка без привязки к Telegram."""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .audit import AuditLog
from .brand import BrandStore, logo_signature, parse_color
from .broadcast import Broadcast
from .cards.render import render_deck as render_cards
from .cards.themes import DEFAULT_THEME
from .circle.render import build_video_note, probe
from .circle.subs import Cue, SubStyle, make_cues
from .circle.transcribe import CachedTranscriber, Transcriber, get_transcriber
from .config import Settings
from .errorlog import ErrorLog
from .errors import CardBotError
from .flags import Flags
from .i18n import Languages
from .library import Library
from .limits import Guard
from .metrics import Metrics
from .migrations import upgrade as upgrade_schema
from .monitoring import ErrorSpike
from .nudges import Nudges
from .payments import Payments
from .quota import QuotaStore
from .referral import Referrals
from .spam import SpamGuard
from .teams import TeamStore
from .textsplit import Deck, build_deck
from .workspace import TeamQuota

CIRCLE_ACCENT = "#B6FF3C"

BONUS_INVITES = 3
BONUS_DAYS = 30


@dataclass(frozen=True)
class CarouselResult:
    deck: Deck
    paths: tuple[Path, ...]
    theme: str
    watermark: str | None


@dataclass(frozen=True)
class CircleResult:
    path: Path
    cues: tuple[Cue, ...]
    frame: str
    transcript: str


def _cache_key(
    text: str,
    theme: str,
    handle: str,
    size: tuple[int, int],
    with_watermark: bool,
    min_chars: int,
    max_cards: int,
    min_short_chars: int,
    cta: str | None = None,
    title: str | None = None,
    accent: str | None = None,
    logo: str = "",
    background: str = "",
) -> str:
    payload = json.dumps(
        [
            text,
            theme,
            handle,
            size,
            with_watermark,
            min_chars,
            max_cards,
            min_short_chars,
            cta,
            title,
            accent,
            logo,
            background,
        ],
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:32]


class BlockedTheme(CardBotError):
    user_text = "Эта тема сейчас недоступна. Попробуй другой текст."
    """Тема заблокирована модерацией (R7.7)."""

    def __init__(self, theme: str) -> None:
        super().__init__(theme)
        self.theme = theme


def build_carousel(
    text: str,
    *,
    out_dir: Path,
    theme: str = DEFAULT_THEME,
    blocked_check: Callable[[str], bool] | None = None,
    handle: str = "@cardbot",
    with_watermark: bool = True,
    min_chars: int = 180,
    max_cards: int = 7,
    min_short_chars: int = 40,
    size: tuple[int, int] = (1080, 1350),
    cache_dir: Path | None = None,
    cta: str | None = None,
    title: str | None = None,
    accent: str | None = None,
    logo: Path | None = None,
    background: Path | None = None,
) -> CarouselResult:
    if blocked_check is not None and blocked_check(theme):
        raise BlockedTheme(theme)
    deck = build_deck(
        text,
        min_chars=min_chars,
        max_cards=max_cards,
        min_short_chars=min_short_chars,
        title=title,
    )
    watermark = None
    if with_watermark:
        from .cards.render import watermark_label

        watermark = watermark_label(handle)

    target = out_dir
    marker: Path | None = None
    if cache_dir is not None:
        key = _cache_key(
            text,
            theme,
            handle,
            size,
            with_watermark,
            min_chars,
            max_cards,
            min_short_chars,
            cta,
            title,
            accent,
            logo_signature(logo),
            logo_signature(background),
        )
        target = cache_dir / key
        marker = target / ".ready"
        if marker.exists():
            cached = tuple(sorted(target.glob("*.png")))
            if cached:
                # Файлы библиотеки и «Переделать карточку» живут в out_dir,
                # поэтому кэш отдаём копией, а не ссылками на каталог кэша.
                out_dir.mkdir(parents=True, exist_ok=True)
                paths = []
                for source in cached:
                    destination = out_dir / source.name
                    shutil.copy2(source, destination)
                    paths.append(destination)
                return CarouselResult(deck, tuple(paths), theme, watermark)

    paths = render_cards(
        deck,
        target,
        theme=theme,
        handle=handle,
        size=size,
        with_watermark=with_watermark,
        cta=cta,
        accent=parse_color(accent) if accent else None,
        logo=logo,
        background=background,
    )
    if marker is not None:
        marker.write_text("1", encoding="utf-8")
    if target != out_dir:
        # Кэш — только источник: наружу отдаём файлы из рабочей папки вызывающего.
        out_dir.mkdir(parents=True, exist_ok=True)
        delivered = []
        for source in paths:
            destination = out_dir / Path(source).name
            shutil.copy2(source, destination)
            delivered.append(destination)
        paths = delivered
    return CarouselResult(deck, tuple(paths), theme, watermark)


def carousel_pdf(paths: tuple[Path, ...], out_path: Path) -> Path:
    """Карусель → PDF: по странице на карточку, для LinkedIn и рассылок."""
    from PIL import Image

    images = []
    for path in paths:
        with Image.open(path) as image:
            images.append(image.convert("RGB").copy())
    if not images:
        raise ValueError("нечего сохранять: нет карточек")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    images[0].save(out_path, "PDF", save_all=True, append_images=images[1:], resolution=150)
    return out_path


def build_circle(
    source: Path,
    *,
    out_dir: Path,
    transcriber: Transcriber,
    frame: str = "ring",
    handle: str = "@cardbot",
    accent: str = CIRCLE_ACCENT,
    size: int = 640,
    max_seconds: float = 60.0,
    work_dir: Path | None = None,
    style: SubStyle | None = None,
    music: Path | None = None,
    mute: bool = False,
) -> CircleResult:
    words = transcriber.words(source)
    cues = make_cues(words)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"circle-{frame}.mp4"
    build_video_note(
        source,
        out_path,
        cues,
        frame=frame,
        accent=accent,
        handle=handle,
        size=size,
        max_seconds=max_seconds,
        work_dir=work_dir,
        style=style,
        music=music,
        mute=mute,
    )
    return CircleResult(out_path, cues, frame, " ".join(word.text for word in words))


def build_circle_segments(
    source: Path,
    plan: list[tuple[float, float]],
    *,
    out_dir: Path,
    transcriber: Transcriber,
    frame: str = "ring",
    handle: str = "@cardbot",
    accent: str = CIRCLE_ACCENT,
    size: int = 640,
    work_dir: Path | None = None,
) -> list[CircleResult]:
    """R5.4: длинное видео → несколько кружков. Речь распознаётся один раз."""
    from .circle.facetrack import detect_track
    from .circle.render import build_video_note as render_note
    from .circle.subs import make_cues as build_cues
    from .circle.subs import shift_cues, slice_words

    words = transcriber.words(source)
    duration = max((offset + length for offset, length in plan), default=0.0)
    face_track = detect_track(source, duration=duration)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for index, (offset, length) in enumerate(plan):
        segment_words = slice_words(words, offset, offset + length)
        cues = shift_cues(build_cues(segment_words), 0.0)
        out_path = out_dir / f"circle-{frame}-{index + 1}.mp4"
        render_note(
            source,
            out_path,
            cues,
            frame=frame,
            accent=accent,
            handle=handle,
            size=size,
            max_seconds=length + 1,
            work_dir=work_dir,
            offset=offset,
            length=length,
            face_track=face_track,
        )
        results.append(
            CircleResult(
                out_path, tuple(cues), frame, " ".join(w.text for w in segment_words)
            )
        )
    return results


def cleanup(directory: Path) -> None:
    shutil.rmtree(directory, ignore_errors=True)


def purge_work(root: Path, *, ttl_hours: float, now: float | None = None) -> list[Path]:
    """Убирает рабочие каталоги старше ttl: после падения они остаются сиротами."""
    removed: list[Path] = []
    if not root.is_dir():
        return removed
    moment = time.time() if now is None else now
    for entry in root.iterdir():
        try:
            age = moment - entry.stat().st_mtime
        except OSError:
            continue
        if age <= ttl_hours * 3600:
            continue
        if entry.is_dir():
            shutil.rmtree(entry, ignore_errors=True)
        else:
            entry.unlink(missing_ok=True)
        removed.append(entry)
    return removed


@dataclass
class App:
    settings: Settings
    quota: QuotaStore
    library: Library
    payments: Payments
    referrals: Referrals
    metrics: Metrics
    languages: Languages | None = None
    transcriber: Transcriber | None = None
    audit: AuditLog | None = None
    errors: ErrorLog = field(default_factory=ErrorLog)
    broadcast: Broadcast = field(default_factory=Broadcast)
    spam: SpamGuard = field(default_factory=SpamGuard)
    flags: Flags | None = None
    brand_store: BrandStore | None = None
    teams_store: TeamStore | None = None
    error_spike: ErrorSpike = field(default_factory=ErrorSpike)
    nudges_store: Nudges | None = None
    guard: Guard = field(default_factory=Guard)
    extra: dict[str, object] = field(default_factory=dict)

    @property
    def handle(self) -> str:
        return f"@{self.settings.bot_username}"

    @property
    def brand(self) -> BrandStore:
        """Акцент и логотип; создаётся по требованию, тестам достаточно стабов."""
        if self.brand_store is None:
            self.brand_store = BrandStore(
                self.settings.db_path, self.settings.data_dir / "brand"
            )
        return self.brand_store

    @property
    def teams(self) -> TeamStore:
        """Команды (B2B); создаются по требованию, тестам достаточно стабов."""
        if self.teams_store is None:
            self.teams_store = TeamStore(self.settings.db_path)
        return self.teams_store

    @property
    def nudges(self) -> Nudges:
        """Отметки сводок и подсказок; создаётся по требованию."""
        if self.nudges_store is None:
            self.nudges_store = Nudges(self.settings.db_path)
        return self.nudges_store

    @property
    def library_dir(self) -> Path:
        """Карусели, которые пользователь может забрать позже."""
        return self.settings.library_dir

    def confirmed_invites(self, owner_id: int) -> int:
        """Приглашённые, которые реально пользуются: у них есть карусель."""
        return sum(
            1
            for user_id in self.referrals.activated_ids(owner_id)
            if self.library.count(user_id) > 0
        )

    def reward_inviter(self, user_id: int) -> int | None:
        """Три активных друга — месяц PRO пригласившему, один раз на аккаунт."""
        owner = self.referrals.inviter_of(user_id)
        if owner is None or self.referrals.bonus(owner) is not None:
            return None
        invites = self.confirmed_invites(owner)
        if invites < BONUS_INVITES:
            return None
        if not self.referrals.mark_bonus(owner, invites):
            return None
        self.quota.extend_pro(owner, BONUS_DAYS)
        if self.audit is not None:
            self.audit.record(
                0, "invite_bonus", owner, f"{invites} приглашений, +{BONUS_DAYS} дней"
            )
        return owner

    def forget_user(self, user_id: int) -> None:
        """Стирает всё личное: квоты, карусели с диска, коды и платежи."""
        for folder in self.library.forget(user_id):
            root = Path(folder)
            shutil.rmtree(root, ignore_errors=True)
            (root.parent / f"{root.name}.zip").unlink(missing_ok=True)
        self.quota.forget(user_id)
        self.referrals.forget(user_id)
        self.payments.forget(user_id)
        self.brand.forget(user_id)
        self.teams.forget_user(user_id)
        if self.languages is not None:
            self.languages.forget(user_id)

    def make_transcriber(self) -> Transcriber:
        if self.transcriber is None:
            code = self.settings.whisper_language.strip().lower()
            language = None if code in {"", "auto", "any"} else code
            inner = get_transcriber(
                self.settings.whisper_model,
                self.settings.data_dir / "models",
                language=language,
                device=self.settings.whisper_device,
            )
            # R5.5: кэш по хешу аудио — повторные заливки не трогают whisper
            self.transcriber = CachedTranscriber(
                inner, self.settings.data_dir / "cache" / "transcribe"
            )
        return self.transcriber

    def work_dir(self, user_id: int, suffix: str) -> Path:
        base = self.settings.work_dir / f"{user_id}-{suffix}"
        cleanup(base)
        base.mkdir(parents=True, exist_ok=True)
        return base

    def media_info(self, path: Path) -> dict[str, object]:
        return probe(path)

    @classmethod
    def from_settings(cls, settings: Settings) -> App:
        settings.ensure_dirs()
        upgrade_schema(settings.db_path)
        purge_work(settings.work_dir, ttl_hours=settings.work_ttl_hours)
        teams = TeamStore(settings.db_path)
        return cls(
            settings=settings,
            quota=TeamQuota(
                settings.db_path,
                teams,
                free_limit=settings.free_daily_limit,
                pro_limit=settings.pro_daily_limit,
            ),
            library=Library(settings.db_path),
            payments=Payments(settings.db_path),
            referrals=Referrals(settings.db_path),
            languages=Languages(settings.db_path),
            metrics=Metrics(settings.db_path),
            audit=AuditLog(settings.db_path),
            flags=Flags(settings.db_path),
            brand_store=BrandStore(settings.db_path, settings.data_dir / "brand"),
            teams_store=teams,
            guard=Guard(
                slots=settings.heavy_slots,
                queue=settings.queue_limit,
                per_minute=settings.rate_per_minute,
                task_timeout=settings.task_timeout_seconds,
            ),
        )
