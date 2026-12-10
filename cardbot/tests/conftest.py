from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

SAMPLE_TEXT = """Почему твои посты не читают до конца

Карусель в соцсетях — это не про дизайн, а про ритм. Человек листает в метро одной рукой, и если первый слайд не даёт причину остаться, второй он уже не увидит.
Главная ошибка — пытаться впихнуть в один слайд весь смысл. Зритель не читает, он сканирует: три слова, цифра, контраст.
Второе — шрифт меньше 40 пикселей. На телефоне это не текст, а серая полоса.
Третье — нет последнего слайда с действием. Люди доходят до конца и не знают, что делать дальше.
Что работает: один слайд = одна мысль. Заголовок в 3-5 слов, тело в 2-3 строки, воздух вокруг.
И финал: «сохрани» работает лучше, чем «подпишись».
"""


@pytest.fixture
def sample_text() -> str:
    return SAMPLE_TEXT


def _ffmpeg(*args: str) -> None:
    result = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True
    )
    if result.returncode != 0:
        pytest.skip(f"ffmpeg недоступен: {result.stderr[:200]}")


@pytest.fixture(scope="session")
def source_video(tmp_path_factory) -> Path:
    """4 секунды тестового видео 9:16 со звуком — стабильный вход для кружка."""
    path = tmp_path_factory.mktemp("src") / "source.mp4"
    _ffmpeg(
        "-f",
        "lavfi",
        "-i",
        "testsrc2=size=720x1280:rate=30:duration=4",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=440:duration=4",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-shortest",
        str(path),
    )
    return path


@pytest.fixture(scope="session")
def silent_video(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("src") / "silent.mp4"
    _ffmpeg(
        "-f",
        "lavfi",
        "-i",
        "testsrc2=size=480x480:rate=25:duration=2",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(path),
    )
    return path


@pytest.fixture(scope="session")
def long_video(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("src") / "long.mp4"
    _ffmpeg(
        "-f",
        "lavfi",
        "-i",
        "testsrc2=size=160x120:rate=10:duration=61",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(path),
    )
    return path


def frame_at(video: Path, moment: float, out: Path) -> Path:
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-ss",
            f"{moment}",
            "-i",
            str(video),
            "-frames:v",
            "1",
            str(out),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return out


def pytest_collection_modifyitems(items):
    """R10.6: всё, что не помечено slow, — быстрое. Маркер fast ставится сам,
    не нужно размечать сотни тестов руками; перестать быть fast можно только
    осознанно, поставив slow."""
    import pytest

    for item in items:
        if item.get_closest_marker("slow") is None:
            item.add_marker(pytest.mark.fast)
