"""Транскрибация речи для субтитров.

Основной движок — faster-whisper (CPU, int8): не нужна видеокарта,
на коротком кружке модель small укладывается в несколько секунд.
"""

from __future__ import annotations

import logging
import subprocess
import threading
import time
from pathlib import Path
from typing import Protocol

import numpy as np

from ..errors import CardBotError
from .subs import Word

SAMPLE_RATE = 16_000
log = logging.getLogger(__name__)


def decode_audio(path: Path) -> np.ndarray:
    """Декодирует файл в моно float32 16 кГц: так faster-whisper не зависит от версии PyAV."""
    result = subprocess.run(
        [  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(path),
            "-f",
            "f32le",
            "-ac",
            "1",
            "-ar",
            str(SAMPLE_RATE),
            "-",
        ],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise TranscriberUnavailable(
            f"ffmpeg не смог прочитать аудио: {result.stderr.decode('utf-8', 'ignore')[:300]}"
        )
    return np.frombuffer(result.stdout, dtype=np.float32)


class TranscriberUnavailable(CardBotError, RuntimeError):
    user_text = "Распознавание речи сейчас недоступно."
    pass


class Transcriber(Protocol):
    def words(self, path: Path) -> tuple[Word, ...]:
        ...


class FasterWhisperTranscriber:
    """Ленивая загрузка модели: без faster-whisper бот работает, кружки — нет."""

    def __init__(
        self,
        model_size: str = "small",
        *,
        device: str = "cpu",
        download_root: Path | None = None,
        attempts: int = 2,
        language: str | None = "ru",
    ) -> None:
        self.model_size = model_size
        self.device = device
        self.download_root = download_root
        self.attempts = max(1, attempts)
        self.language = language
        self._model = None
        self._lock = threading.Lock()

    def _load(self):
        if self._model is not None:
            return self._model
        with self._lock:
            if self._model is not None:
                return self._model
            return self._download()

    def _download(self):
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:  # pragma: no cover - зависит от окружения
            raise TranscriberUnavailable(
                "faster-whisper не установлен: pip install 'cardbot[whisper]'"
            ) from exc
        if self.download_root is not None:
            self.download_root.mkdir(parents=True, exist_ok=True)
        last: Exception | None = None
        for attempt in range(1, self.attempts + 1):
            try:
                self._model = WhisperModel(
                    self.model_size,
                    device=self.device,
                    compute_type="float16" if self.device == "cuda" else "int8",
                    download_root=str(self.download_root) if self.download_root else None,
                )
                return self._model
            except Exception as exc:  # noqa: BLE001 - сеть, диск и кэш HF падают по-разному
                last = exc
                log.warning(
                    "whisper: модель %s не загрузилась (попытка %s из %s): %s",
                    self.model_size,
                    attempt,
                    self.attempts,
                    exc,
                )
                if attempt < self.attempts:
                    time.sleep(min(2 * attempt, 5))
        raise TranscriberUnavailable(
            f"не удалось загрузить модель whisper «{self.model_size}»: проверь сеть до "
            f"huggingface.co или прогрей модель заранее. Последняя ошибка: {last}"
        ) from last

    def warm(self) -> bool:
        """Заранее грузит модель; False — если не вышло, бот продолжает работать."""
        already = self._model is not None
        try:
            self._load()
        except TranscriberUnavailable as exc:
            log.warning("whisper недоступен: %s", exc)
            return False
        if not already:
            log.info("whisper: модель %s загружена", self.model_size)
        return True

    def words(self, path: Path) -> tuple[Word, ...]:
        model = self._load()
        audio = decode_audio(path)
        if audio.size == 0:
            return ()
        segments, _info = model.transcribe(
            audio,
            language=self.language,
            word_timestamps=True,
            vad_filter=True,
            beam_size=1,
            condition_on_previous_text=False,
        )
        collected: list[Word] = []
        for segment in segments:
            for word in getattr(segment, "words", None) or ():
                text = (word.word or "").strip()
                if not text:
                    continue
                collected.append(Word(text, float(word.start), float(word.end)))
        return tuple(collected)


def get_transcriber(
    model_size: str = "small",
    download_root: Path | None = None,
    language: str | None = "ru",
    device: str = "cpu",
) -> Transcriber:
    return FasterWhisperTranscriber(
        model_size, download_root=download_root, language=language, device=device
    )


class CachedTranscriber:
    """Кэш транскрибации по хешу аудио (R5.5).

    Ключ — sha256 декодированного PCM, а не файла: одинаковая речь в разных
    контейнерах даёт один ключ. Повторная заливка того же видео (а пользователи
    пересылают одно и то же часто) не трогает whisper вообще.
    """

    def __init__(self, inner: Transcriber, cache_dir: Path) -> None:
        self.inner = inner
        self.cache_dir = cache_dir

    def _key(self, pcm: np.ndarray) -> str:
        import hashlib

        return hashlib.sha256(pcm.tobytes()).hexdigest()

    def words(self, path: Path) -> tuple[Word, ...]:
        import json

        pcm = decode_audio(path)
        key = self._key(pcm)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        cached = self.cache_dir / f"{key}.json"
        if cached.exists():
            try:
                payload = json.loads(cached.read_text())
                return tuple(Word(str(t), float(a), float(b)) for t, a, b in payload)
            except (ValueError, KeyError, TypeError):
                cached.unlink(missing_ok=True)  # битый кэш — не судьба
        words = self.inner.words(path)
        payload = [[w.text, w.start, w.end] for w in words]
        tmp = cached.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload))
        tmp.replace(cached)
        return tuple(words)
