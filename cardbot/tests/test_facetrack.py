"""R5.1: лицо держится в круге, а не уползает за центральный кроп."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from cardbot.circle.facetrack import (
    FaceTrack,
    TrackPoint,
    crop_expressions,
    detect_track,
    escape_expression,
    point_at,
    scaled_dimensions,
    window,
)
from cardbot.circle.render import build_video_note


def test_track_interpolates_and_windows_points():
    track = FaceTrack((TrackPoint(1.0, 0.2, 0.4), TrackPoint(3.0, 0.8, 0.6)))
    assert point_at(track, 2.0) == pytest.approx((0.5, 0.5))
    assert point_at(track, 0.0) == pytest.approx((0.2, 0.4))
    part = window(track, 1.0, 2.0, step=0.5)
    assert part.points[0] == TrackPoint(0.0, 0.2, 0.4)
    assert point_at(part, 2.0) == pytest.approx((0.8, 0.6))


def test_crop_expression_follows_face_inside_scaled_bounds():
    track = FaceTrack((TrackPoint(0.0, 0.1, 0.5), TrackPoint(4.0, 0.9, 0.5)))
    x_expr, y_expr = crop_expressions(
        track, width=960, height=540, size=640, duration=4.0
    )
    assert "if(lt(t," in x_expr
    assert y_expr == "0"  # кадр 960×540 после scale не даёт вертикального запаса
    assert scaled_dimensions(960, 540, 640) == (1138, 640)
    assert "\\," in escape_expression(x_expr)
    assert ",\\" not in escape_expression(x_expr)


def _moving_face_video(root: Path) -> Path:
    base = Image.open("docs/circle.png").convert("RGB").crop((260, 110, 570, 420))
    base = base.resize((170, 170))
    frames = root / "frames"
    frames.mkdir()
    for index in range(40):
        image = Image.new("RGB", (960, 540), (45, 65, 75))
        draw = ImageDraw.Draw(image)
        for x in range(0, 960, 80):
            draw.line((x, 0, x, 540), fill=(52, 73, 84), width=2)
        for y in range(0, 540, 80):
            draw.line((0, y, 960, y), fill=(52, 73, 84), width=2)
        x = int(30 + (760 - 30) * index / 39)
        image.paste(base, (x, 150))
        image.save(frames / f"{index:04d}.png")
    video = root / "moving-face.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", "10",
            "-i", str(frames / "%04d.png"),
            "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-shortest", str(video),
        ],
        check=True,
        capture_output=True,
    )
    return video


def _detected_faces(image: Path) -> int:
    import cv2

    frame = cv2.imread(str(image))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    return len(cascade.detectMultiScale(gray, 1.08, 3, minSize=(24, 24)))


def _extract(video: Path, moment: float, out: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(moment), "-i", str(video),
         "-frames:v", "1", str(out)],
        check=True,
        capture_output=True,
    )
    return out


@pytest.mark.slow
def test_face_stays_inside_circle_on_synthetic_video(tmp_path):
    source = _moving_face_video(tmp_path)
    track = detect_track(source, duration=4.0)
    assert track is not None and len(track.points) >= 4
    assert track.points[-1].x - track.points[0].x > 0.4

    tracked = build_video_note(
        source, tmp_path / "tracked.mp4", [], frame="none", max_seconds=5
    )
    plain = build_video_note(
        source, tmp_path / "plain.mp4", [], frame="none", max_seconds=5, track_face=False
    )
    tracked_frame = _extract(tracked, 3.5, tmp_path / "tracked.png")
    plain_frame = _extract(plain, 3.5, tmp_path / "plain.png")

    assert _detected_faces(tracked_frame) >= 1
    assert _detected_faces(plain_frame) == 0


@pytest.mark.slow
def test_face_tracking_slows_render_less_than_30_percent(tmp_path):
    source = _moving_face_video(tmp_path)

    def render(track_face: bool, name: str) -> float:
        started = time.perf_counter()
        build_video_note(
            source,
            tmp_path / name,
            [],
            frame="none",
            max_seconds=5,
            track_face=track_face,
        )
        return time.perf_counter() - started

    # Первый прогон прогревает шрифты/кодеки и каскад OpenCV; дальше берём минимум,
    # чтобы планировщик CI не превращал шум в ложное падение.
    render(True, "warm.mp4")
    ratios = []
    for index in range(2):
        plain = render(False, f"plain-{index}.mp4")
        tracked = render(True, f"tracked-{index}.mp4")
        ratios.append(tracked / plain)
    assert min(ratios) < 1.3, f"трекинг стоит ×{min(ratios):.2f} времени кадра"
