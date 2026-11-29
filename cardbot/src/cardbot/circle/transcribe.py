"""Транскрибация речи для субтитров.

Основной движок — faster-whisper (CPU, int8): не нужна видеокарта,
на коротком кружке модель small укладывается в несколько секунд.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Protocol

import numpy as np

from .subs import Word

SAMPLE_RATE = 16_000


def decode_audio(path: Path) -> np.ndarray:
    """Декодирует файл в моно float32 16 кГц: так faster-whisper не зависит от версии PyAV."""
    result = subprocess.run(
        [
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


class TranscriberUnavailable(RuntimeError):
    pass


class Transcriber(Protocol):
    def words(self, path: Path) -> tuple[Word, ...]:
        ...


class FasterWhisperTranscriber:
    """Ленивая загрузка модели: без faster-whisper бот работает, кружки — нет."""

    def __init__(self, model_size: str = "small", *, device: str = "cpu") -> None:
        self.model_size = model_size
        self.device = device
        self._model = None

    def _load(self):
        if self._model is not None:
            return self._model
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:  # pragma: no cover - зависит от окружения
            raise TranscriberUnavailable(
                "faster-whisper не установлен: pip install 'cardbot[whisper]'"
            ) from exc
        self._model = WhisperModel(self.model_size, device=self.device, compute_type="int8")
        return self._model

    def words(self, path: Path) -> tuple[Word, ...]:
        model = self._load()
        audio = decode_audio(path)
        if audio.size == 0:
            return ()
        segments, _info = model.transcribe(
            audio,
            language="ru",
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


def get_transcriber(model_size: str = "small") -> Transcriber:
    return FasterWhisperTranscriber(model_size)
