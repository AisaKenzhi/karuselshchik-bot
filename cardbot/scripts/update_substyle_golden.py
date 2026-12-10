#!/usr/bin/env python3
"""Обновляет golden-эталоны пресетов субтитров (R5.2).

Запускать осознанно, когда раскладка менялась намеренно:
    python scripts/update_substyle_golden.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cardbot.circle.render import build_video_note
from cardbot.circle.subs import SUB_STYLES, Word, make_cues

GOLDEN_DIR = Path(__file__).parent.parent / "tests" / "data" / "substyles"
PRESETS = ["classic", "big", "minimal", "keywords"]
WORDS = [
    Word("смотри", 0.2, 0.7),
    Word("как", 0.7, 0.9),
    Word("карусель", 0.9, 1.5),
    Word("собирается", 1.5, 2.2),
]


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="golden-"))
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    source = tmp / "src.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=3:size=320x240:rate=10",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
            "-pix_fmt", "yuv420p", str(source),
        ],
        check=True, capture_output=True,
    )
    cues = make_cues(WORDS)
    for preset in PRESETS:
        out = tmp / f"{preset}.mp4"
        build_video_note(
            source, out, cues, size=320, max_seconds=5,
            work_dir=tmp, style=SUB_STYLES[preset],
        )
        png = tmp / f"{preset}.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", "1.2", "-i", str(out), "-frames:v", "1", str(png),
            ],
            check=True, capture_output=True,
        )
        shutil.copy(png, GOLDEN_DIR / f"{preset}.png")
        print(f"эталон обновлён: {preset}.png")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
