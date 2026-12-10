from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageChops

from cardbot.circle.frames import render_frame
from cardbot.circle.render import VideoNoteError, VideoTooLong, build_video_note, probe
from cardbot.circle.subs import Word, make_cues


def _cues():
    source = "привет это тест кружка с крупными субтитрами".split()
    return make_cues([Word(word, 0.2 + i * 0.45, 0.2 + i * 0.45 + 0.4) for i, word in enumerate(source)])


def _extract(video: Path, moment: float, out: Path) -> Image.Image:
    import subprocess

    result = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{moment}", "-i", str(video),
         "-frames:v", "1", str(out)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return Image.open(out).convert("RGB")


@pytest.mark.slow
def test_note_is_square_and_keeps_duration(source_video, tmp_path):
    out = build_video_note(source_video, tmp_path / "note.mp4", _cues(), frame="ring")
    info = probe(out)
    assert (info["width"], info["height"]) == (640, 640)
    assert info["duration"] == pytest.approx(4.0, abs=0.25)
    assert info["has_audio"] is True
    assert out.stat().st_size > 20_000


@pytest.mark.slow
def test_subtitles_are_burned_into_pixels(source_video, tmp_path):
    with_subs = build_video_note(source_video, tmp_path / "with.mp4", _cues(), frame="none")
    without = build_video_note(source_video, tmp_path / "without.mp4", [], frame="none")

    a = _extract(with_subs, 0.5, tmp_path / "a.png")
    b = _extract(without, 0.5, tmp_path / "b.png")
    diff = ImageChops.difference(a, b).convert("L")
    mask = diff.point(lambda value: 255 if value > 40 else 0)
    changed = mask.histogram()[255]
    assert changed > 2000, f"субтитры не вожглись: изменено {changed} пикселей"


@pytest.mark.slow
def test_frame_style_changes_pixels(source_video, tmp_path):
    ring = build_video_note(source_video, tmp_path / "ring.mp4", _cues(), frame="ring")
    none = build_video_note(source_video, tmp_path / "none.mp4", _cues(), frame="none")
    a = _extract(ring, 0.5, tmp_path / "a.png")
    b = _extract(none, 0.5, tmp_path / "b.png")
    assert ImageChops.difference(a, b).getbbox() is not None


@pytest.mark.slow
def test_long_video_is_rejected(long_video, tmp_path):
    with pytest.raises(VideoTooLong) as info:
        build_video_note(long_video, tmp_path / "long.mp4", [], max_seconds=60)
    assert info.value.duration > 60


@pytest.mark.slow
def test_silent_video_works(silent_video, tmp_path):
    out = build_video_note(silent_video, tmp_path / "silent.mp4", _cues(), size=384)
    info = probe(out)
    assert (info["width"], info["height"]) == (384, 384)
    assert info["has_audio"] is False


def test_broken_file_raises_domain_error(tmp_path):
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"not a video")
    with pytest.raises(VideoNoteError):
        probe(broken)


@pytest.mark.parametrize("style", ["none", "ring", "neon", "sticker"])
def test_frames_render_transparent_png(style, tmp_path):
    path = render_frame(style, tmp_path / f"{style}.png", size=640, handle="@carouselbot")
    with Image.open(path) as image:
        assert image.size == (640, 640)
        assert image.mode == "RGBA"
        assert image.getpixel((0, 0))[3] == 0
    pixels = Image.open(path).convert("RGBA")
    if style == "none":
        assert pixels.getbbox() is None
    else:
        assert pixels.getbbox() is not None


def test_unknown_frame_falls_back_to_ring(tmp_path):
    path = render_frame("что-то", tmp_path / "x.png", size=320)
    assert path.exists()
