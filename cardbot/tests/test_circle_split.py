"""R5.4: нарезка длинного видео — план, тайминги субтитров, реальный ffmpeg."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from cardbot.circle.clip import split_plan
from cardbot.circle.render import probe
from cardbot.circle.subs import Cue, Word, make_cues, shift_cues, slice_words

pytestmark = pytest.mark.filterwarnings("ignore")


def test_plan_even_split():
    plan = split_plan(180, 60)
    assert len(plan) == 3
    # равномерно: не 60+60+60 хвостом, а ровные доли; тайминги сходятся без дыр
    for index, (offset, length) in enumerate(plan):
        assert abs(offset + length - (index + 1) * 60) < 0.01
    assert abs(plan[0][0]) < 0.01
    assert abs(plan[-1][0] + plan[-1][1] - 180) < 0.01


def test_plan_short_video_single():
    assert split_plan(30, 60) == [(0.0, 30.0)]


def test_plan_uneven_tail_balanced():
    """70 секунд → 2 сегмента по 35, а не 60+10."""
    plan = split_plan(70, 60)
    assert len(plan) == 2
    assert abs(plan[0][1] - 35) < 0.01
    assert abs(plan[1][1] - 35) < 0.01


def test_plan_degenerate():
    assert split_plan(0, 60) == []
    assert split_plan(60, 0) == []


def test_slice_words_window():
    words = [
        Word("привет", 0.0, 1.0),
        Word("мир", 1.0, 2.0),
        Word("далеко", 5.0, 6.0),
    ]
    sliced = slice_words(words, 1.0, 2.0)
    assert [w.text for w in sliced] == ["мир"]
    # локальное время сегмента: слово с 1.0–2.0 становится 0.0–1.0
    assert sliced[0].start == 0.0
    assert sliced[0].end == 1.0


def test_slice_words_clips_edges():
    """Слово на границе обрезается по границе сегмента."""
    words = [Word("край", 0.5, 2.5)]
    sliced = slice_words(words, 1.0, 2.0)
    assert len(sliced) == 1
    assert sliced[0].start == 0.0       # max(0, 0.5-1)
    assert sliced[0].end == 1.0         # min(2, 2.5) - 1


def test_shift_cues_nonnegative():
    cues = [Cue(0.5, 1.5, (Word("а", 0.5, 1.5),))]
    shifted = shift_cues(cues, -1.0)
    assert shifted[0].start == 0.0
    assert shifted[0].end == 0.5


def _make_video(path: Path, seconds: float) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", f"testsrc=duration={seconds}:size=320x240:rate=10",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}",
            "-pix_fmt", "yuv420p", str(path),
        ],
        check=True,
        capture_output=True,
    )


def test_segment_render_real_ffmpeg(tmp_path):
    """3-минутная нарезка в миниатюре: 9-секундное видео → 3 сегмента по 3.

    Тайминги: ffprobe каждого сегмента показывает ~3 с, а не исходные 9.
    """
    from cardbot.circle.render import build_video_note

    source = tmp_path / "long.mp4"
    _make_video(source, 9.0)
    plan = split_plan(9.0, 3.0)
    assert len(plan) == 3
    for index, (offset, length) in enumerate(plan):
        out = tmp_path / f"seg{index}.mp4"
        cues = make_cues([])  # без речи — только рамка и тайминги
        build_video_note(
            source, out, cues, size=240, max_seconds=length + 1,
            work_dir=tmp_path, offset=offset, length=length,
        )
        info = probe(out)
        assert info["duration"] == pytest.approx(length, abs=0.6), (
            f"сегмент {index}: {info['duration']} вместо ~{length}"
        )
