from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from cardbot.circle.subs import Word, make_cues
from cardbot.circle.transcribe import (
    FasterWhisperTranscriber,
    TranscriberUnavailable,
    decode_audio,
)
from cardbot.service import build_circle

SPEECH = Path(__file__).parent / "data" / "speech.wav"


def test_decode_audio_is_mono_16k_float():
    audio = decode_audio(SPEECH)
    assert audio.dtype == np.float32
    assert abs(len(audio) / 16_000 - 6.47) < 0.3
    assert np.abs(audio).max() > 0.01


def test_decode_missing_file_raises(tmp_path):
    with pytest.raises(TranscriberUnavailable):
        decode_audio(tmp_path / "нет.wav")


@pytest.mark.slow
def test_whisper_transcribes_russian_speech():
    transcriber = FasterWhisperTranscriber("tiny")
    words = transcriber.words(SPEECH)

    assert len(words) >= 5
    assert words[0].start < 0.5
    assert 4.5 < words[-1].end < 9
    for previous, current in zip(words, words[1:], strict=False):
        assert current.start >= previous.start
        assert current.end >= current.start
    joined = " ".join(word.text for word in words).lower().replace("ё", "е")
    assert "тест" in joined


class FakeTranscriber:
    def words(self, path: Path) -> tuple[Word, ...]:
        text = "нужно сделать кружок с субтитрами прямо сейчас".split()
        return tuple(Word(word, 0.2 + i * 0.4, 0.55 + i * 0.4) for i, word in enumerate(text))


@pytest.mark.slow
def test_service_builds_note_from_transcript(source_video, tmp_path):
    result = build_circle(
        source_video,
        out_dir=tmp_path,
        transcriber=FakeTranscriber(),
        frame="neon",
        handle="@carouselbot",
        size=640,
    )
    assert result.path == tmp_path / "circle-neon.mp4"
    assert result.path.exists()
    assert len(result.cues) >= 3
    assert result.transcript.startswith("нужно сделать")


def test_cues_from_transcript_fit_three_words():
    words = FakeTranscriber().words(Path("x"))
    cues = make_cues(words)
    assert all(len(cue.words) <= 3 for cue in cues)
    assert cues[0].start <= 0.25


def test_whisper_download_failure_is_a_readable_error(monkeypatch):
    import sys
    import types

    fake = types.ModuleType("faster_whisper")

    def _boom(*args, **kwargs):
        raise RuntimeError("CAS Client Error: file reconstruction failed")

    fake.WhisperModel = _boom
    monkeypatch.setitem(sys.modules, "faster_whisper", fake)

    transcriber = FasterWhisperTranscriber("small", attempts=1)
    assert transcriber.warm() is False
    with pytest.raises(TranscriberUnavailable) as err:
        transcriber._load()
    message = str(err.value)
    assert "small" in message
    assert "huggingface.co" in message
    assert "CAS Client Error" in message


def test_whisper_retries_before_giving_up(monkeypatch):
    import sys
    import types

    calls = []

    def _flaky(*args, **kwargs):
        calls.append(1)
        raise RuntimeError("timeout")

    fake = types.ModuleType("faster_whisper")
    fake.WhisperModel = _flaky
    monkeypatch.setitem(sys.modules, "faster_whisper", fake)
    monkeypatch.setattr("cardbot.circle.transcribe.time.sleep", lambda _s: None)

    transcriber = FasterWhisperTranscriber("small", attempts=3)
    with pytest.raises(TranscriberUnavailable):
        transcriber._load()
    assert len(calls) == 3
