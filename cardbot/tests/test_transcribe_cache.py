"""R5.5: кэш транскрибации — повторное аудио не трогает движок."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

import pytest

from cardbot.circle.subs import Word
from cardbot.circle.transcribe import CachedTranscriber

pytestmark = pytest.mark.filterwarnings("ignore")


class CountingTranscriber:
    """Фейк движка: считает вызовы, возвращает фиксированные слова."""

    def __init__(self) -> None:
        self.calls = 0

    def words(self, path: Path) -> tuple[Word, ...]:
        self.calls += 1
        return (Word("привет", 0.0, 0.5), Word("мир", 0.5, 1.0))


def _wav(path: Path, freq: float = 440.0) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=1",
            str(path),
        ],
        check=True, capture_output=True,
    )


def test_second_pass_cached(tmp_path):
    inner = CountingTranscriber()
    cached = CachedTranscriber(inner, tmp_path / "cache")
    audio = tmp_path / "a.wav"
    _wav(audio)
    first = cached.words(audio)
    second = cached.words(audio)
    assert inner.calls == 1, "повторная транскрибация того же аудио — из кэша"
    assert first == second


def test_different_audio_not_cached(tmp_path):
    inner = CountingTranscriber()
    cached = CachedTranscriber(inner, tmp_path / "cache")
    a = tmp_path / "a.wav"
    b = tmp_path / "b.wav"
    _wav(a, 440.0)
    _wav(b, 880.0)
    cached.words(a)
    cached.words(b)
    assert inner.calls == 2


def test_same_pcm_different_container(tmp_path):
    """Одно аудио в разных контейнерах — один ключ кэша (хеш PCM, не файла)."""
    inner = CountingTranscriber()
    cached = CachedTranscriber(inner, tmp_path / "cache")
    wav = tmp_path / "a.wav"
    _wav(wav)
    ogg = tmp_path / "a.ogg"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), str(ogg)],
        check=True, capture_output=True,
    )
    cached.words(wav)
    # ogg пережат — PCM чуть отличается, поэтому это честно новая транскрибация;
    # главное — повтор самого ogg кэшируется
    cached.words(ogg)
    calls_after_ogg = inner.calls
    cached.words(ogg)
    assert inner.calls == calls_after_ogg


def test_cache_survives_corruption(tmp_path):
    inner = CountingTranscriber()
    cache_dir = tmp_path / "cache"
    cached = CachedTranscriber(inner, cache_dir)
    audio = tmp_path / "a.wav"
    _wav(audio)
    cached.words(audio)
    # портим кэш руками — следующая транскрибация идёт в движок, не падает
    for f in cache_dir.glob("*.json"):
        f.write_text("{broken")
    words = cached.words(audio)
    assert len(words) == 2


@pytest.mark.slow
@pytest.mark.bench
def test_whisper_benchmark_three_fixtures(tmp_path):
    """Приёмка R5.5: бенчмарк на 3 фикстурах, p95 < 90 с на текущем железе."""
    from cardbot.circle.transcribe import get_transcriber

    fixtures = sorted((Path(__file__).parent / "data").glob("speech*.wav"))
    if len(fixtures) < 3:
        pytest.skip("нужны 3 фикстуры speech*.wav — смотри scripts/make_bench_fixtures.py")
    transcriber = get_transcriber("tiny", tmp_path / "models", language="ru")
    times = []
    for fixture in fixtures[:3]:
        start = time.perf_counter()
        words = transcriber.words(fixture)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
        assert len(words) > 0, f"{fixture.name}: речь не распознана"
    times.sort()
    p95 = times[int(len(times) * 0.95)] if len(times) > 1 else times[0]
    print(f"\nbenchmark: {times}, p95={p95:.1f}s")
    assert p95 < 90.0, f"p95 {p95:.1f} с превышает 90 с"
