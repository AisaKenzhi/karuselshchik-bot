"""R5.2: пресеты субтитров — golden-кадры для 4 пресетов.

Эталоны лежат в tests/data/substyles/. Сравнение перцепционное: средняя
модульная разность уменьшенного кадра — устойчиво к minor-версиям ffmpeg,
но ловит любую смену раскладки, цвета или размера субтитров.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from cardbot.circle.render import build_video_note
from cardbot.circle.subs import SUB_STYLES, Word, make_cues

GOLDEN_DIR = Path(__file__).parent / "data" / "substyles"
TOLERANCE = 12.0  # средняя модульная разность 0..255 на уменьшенном кадре

PRESETS = ["classic", "big", "minimal", "keywords"]

WORDS = [
    Word("смотри", 0.2, 0.7),
    Word("как", 0.7, 0.9),
    Word("карусель", 0.9, 1.5),
    Word("собирается", 1.5, 2.2),
]


def _make_source(path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=3:size=320x240:rate=10",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
            "-pix_fmt", "yuv420p", str(path),
        ],
        check=True, capture_output=True,
    )


def _render_frame(video: Path, png: Path, at: float = 1.2) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", str(at), "-i", str(video),
            "-frames:v", "1", str(png),
        ],
        check=True, capture_output=True,
    )


def _thumb(png: Path, size: int = 64) -> list[int]:
    """Уменьшенный серый кадр как список байт — перцепционный отпечаток."""
    out = subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(png),
            "-vf", f"scale={size}:{size},format=gray",
            "-f", "rawvideo", "-",
        ],
        check=True, capture_output=True,
    )
    return list(out.stdout)


def _mean_abs_diff(a: list[int], b: list[int]) -> float:
    assert len(a) == len(b) and len(a) > 0
    return sum(abs(x - y) for x, y in zip(a, b, strict=True)) / len(a)


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    """Отрендеренные кадры всех пресетов — один раз на модуль."""
    tmp = tmp_path_factory.mktemp("substyles")
    source = tmp / "src.mp4"
    _make_source(source)
    cues = make_cues(WORDS)
    frames = {}
    for preset in PRESETS:
        out = tmp / f"{preset}.mp4"
        build_video_note(
            source, out, cues, size=320, max_seconds=5,
            work_dir=tmp, style=SUB_STYLES[preset],
        )
        png = tmp / f"{preset}.png"
        _render_frame(out, png)
        frames[preset] = png
    return frames


def test_golden_frames_match(rendered):
    """Кадры совпадают с эталонами. Обновить эталон: pytest --update-golden."""
    missing = []
    for preset, png in rendered.items():
        golden = GOLDEN_DIR / f"{preset}.png"
        if not golden.exists():
            missing.append(preset)
            continue
        diff = _mean_abs_diff(_thumb(png), _thumb(golden))
        assert diff <= TOLERANCE, f"{preset}: кадр уехал от эталона на {diff:.1f}"
    if missing:
        pytest.fail(
            f"нет эталонов для {missing} — сгенерируй: python scripts/update_substyle_golden.py"
        )


def test_presets_actually_differ(rendered):
    """Пресеты реально различаются на кадре — иначе golden бессмысленны."""
    big = _thumb(rendered["big"])
    minimal = _thumb(rendered["minimal"])
    assert _mean_abs_diff(big, minimal) > 1.0, "big и minimal неотличимы"
    keywords = _thumb(rendered["keywords"])
    classic = _thumb(rendered["classic"])
    # keywords отбрасывает стоп-слова → меньше текста на кадре
    assert _mean_abs_diff(keywords, classic) > 0.5


def test_render_deterministic(tmp_path):
    """Один и тот же вход даёт одинаковый кадр — иначе эталоны нестабильны."""
    _make_source(tmp_path / "src.mp4")
    cues = make_cues(WORDS)
    frames = []
    for run in range(2):
        out = tmp_path / f"r{run}.mp4"
        build_video_note(
            tmp_path / "src.mp4", out, cues, size=320, max_seconds=5,
            work_dir=tmp_path, style=SUB_STYLES["classic"],
        )
        png = tmp_path / f"r{run}.png"
        _render_frame(out, png)
        frames.append(png)
    diff = _mean_abs_diff(_thumb(frames[0]), _thumb(frames[1]))
    assert diff <= 1.0, f"рендер недетерминирован: {diff}"
