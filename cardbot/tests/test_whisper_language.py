from __future__ import annotations

from pathlib import Path

import numpy as np

from cardbot.circle import transcribe as mod
from cardbot.circle.transcribe import FasterWhisperTranscriber, get_transcriber


class _FakeModel:
    def __init__(self) -> None:
        self.calls: dict = {}

    def transcribe(self, audio, **kwargs):
        self.calls.update(kwargs)
        return [], None


def _run(monkeypatch, language):
    monkeypatch.setattr(mod, "decode_audio", lambda path: np.ones(1600, np.float32))
    transcriber = FasterWhisperTranscriber("tiny", language=language)
    model = _FakeModel()
    transcriber._model = model
    transcriber.words(Path("x.wav"))
    return model.calls["language"]


def test_auto_language_passes_none(monkeypatch):
    assert _run(monkeypatch, None) is None


def test_fixed_language_is_passed(monkeypatch):
    assert _run(monkeypatch, "pl") == "pl"


def test_default_stays_russian():
    assert get_transcriber("small").language == "ru"
