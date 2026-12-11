"""Видео-карусель: сборка mp4 из карточек (cards/video.py)."""
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from cardbot.cards.video import MAX_SLIDES, build_video, video_duration

pytestmark = pytest.mark.fast


def _cards(tmp: Path, n: int) -> list[Path]:
    paths = []
    for i in range(n):
        img = Image.new("RGB", (540, 675), (30 + i * 40, 60, 120))
        p = tmp / f"card{i}.png"
        img.save(p)
        paths.append(p)
    return paths


def test_build_video_valid_mp4(tmp_path):
    out = build_video(_cards(tmp_path, 3), tmp_path / "out.mp4")
    assert out.exists() and out.stat().st_size > 3_000
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
        capture_output=True, text=True, check=True,
    )
    duration = float(probe.stdout.strip())
    assert abs(duration - video_duration(3)) < 0.6


def test_build_video_needs_two_cards(tmp_path):
    with pytest.raises(ValueError):
        build_video(_cards(tmp_path, 1), tmp_path / "out.mp4")


def test_duration_capped_at_max_slides():
    assert video_duration(100) == video_duration(MAX_SLIDES)
