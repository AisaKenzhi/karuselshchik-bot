"""R11.1: сгенерированные видео-гайды лежат в docs/guide и валидны."""
import subprocess
from pathlib import Path

import pytest

GUIDE = Path(__file__).resolve().parent.parent / "docs" / "guide"
NAMES = ["text-to-carousel", "circle", "pro"]

pytestmark = pytest.mark.fast


@pytest.mark.parametrize("name", NAMES)
def test_guide_video_valid(name):
    mp4 = GUIDE / f"{name}.mp4"
    gif = GUIDE / f"{name}.gif"
    assert mp4.exists() and mp4.stat().st_size > 50_000, f"{mp4} отсутствует или пуст"
    assert gif.exists() and gif.stat().st_size > 50_000
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
        capture_output=True, text=True, check=True,
    )
    duration = float(out.stdout.strip())
    assert 3.0 < duration < 30.0, f"странная длительность {name}: {duration}"
