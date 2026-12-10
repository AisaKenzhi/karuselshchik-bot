"""R5.3: музыка с ducking — под речью тише на 12+ дБ, в паузах слышна."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from cardbot.circle.music import ensure_music_loop
from cardbot.circle.render import build_video_note, probe
from cardbot.circle.subs import make_cues

pytestmark = pytest.mark.filterwarnings("ignore")


def _make_beep_video(path: Path) -> None:
    """Видео с «речью»: громкий синус 0.5–2.5 с, тишина 2.5–5 с."""
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=5:size=240x240:rate=10",
            "-f", "lavfi", "-i",
            "sine=frequency=440:duration=5,volume='if(between(t,0.5,2.5),1,0)':eval=frame",
            "-pix_fmt", "yuv420p", "-shortest", str(path),
        ],
        check=True, capture_output=True,
    )


def _rms_db(video: Path, start: float, duration: float) -> float:
    """Средняя громкость аудиоокна в дБ (ffmpeg volumedetect)."""
    out = subprocess.run(
        [
            "ffmpeg", "-loglevel", "info",
            "-ss", str(start), "-t", str(duration), "-i", str(video),
            "-af", "volumedetect", "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    for line in out.stderr.splitlines():
        if "mean_volume" in line:
            return float(line.split("mean_volume:")[1].strip().split()[0].replace("dB", "").strip())
    raise AssertionError(f"volumedetect не ответил: {out.stderr[-300:]}")


@pytest.fixture(scope="module")
def workspace(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("ducking")
    source = tmp / "beeps.mp4"
    _make_beep_video(source)
    music = ensure_music_loop(tmp / "cache")
    return tmp, source, music


def test_music_loop_generated(workspace):
    _tmp, _source, music = workspace
    assert music.exists() and music.stat().st_size > 10_000


def test_ducking_12db_under_speech(workspace):
    """В окне речи микс ≈ голос (музыка придавлена), в паузе музыка слышна."""
    tmp, source, music = workspace
    cues = make_cues([])

    # микс: голос + музыка с ducking
    mixed = tmp / "mixed.mp4"
    build_video_note(
        source, mixed, cues, size=240, max_seconds=6, work_dir=tmp, music=music,
    )
    # референс: только голос, без музыки
    plain = tmp / "plain.mp4"
    build_video_note(
        source, plain, cues, size=240, max_seconds=6, work_dir=tmp,
    )

    speech = (0.8, 1.4)   # внутри громкого окна
    gap = (3.2, 1.4)      # внутри тишины

    mix_speech = _rms_db(mixed, *speech)
    plain_speech = _rms_db(plain, *speech)
    # музыка придавлена: её вклад в окно речи почти не слышен → микс ≈ голос
    assert abs(mix_speech - plain_speech) < 2.0, (
        f"музыка лезет в речь: микс {mix_speech} против голоса {plain_speech}"
    )
    # в паузе музыка есть: микс заметно громче пустого голоса
    mix_gap = _rms_db(mixed, *gap)
    plain_gap = _rms_db(plain, *gap)
    assert mix_gap - plain_gap > 4.0, (
        f"музыки не слышно в паузе: {mix_gap} против {plain_gap}"
    )
    # сама формулировка приёмки: музыка в миксе тише речи на 12+ дБ
    assert plain_speech - mix_gap >= 12.0, (
        f"музыка ({mix_gap}) не ниже речи ({plain_speech}) на 12 дБ"
    )


def test_mute_has_no_audio(workspace):
    tmp, source, music = workspace
    out = tmp / "muted.mp4"
    build_video_note(
        source, out, make_cues([]), size=240, max_seconds=6, work_dir=tmp, mute=True,
    )
    info = probe(out)
    assert not info["has_audio"], "mute-режим должен отдавать видео без звука"
