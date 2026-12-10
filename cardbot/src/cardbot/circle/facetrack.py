"""Лёгкий трекинг лица для квадратного кропа кружка.

OpenCV ищет лицо на редких опорных кадрах, а ffmpeg получает уже готовое
выражение для crop: сам рендер не разбираем по кадрам и почти не замедляемся.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TrackPoint:
    t: float
    x: float
    y: float


@dataclass(frozen=True)
class FaceTrack:
    """Нормализованный центр лица по времени; fallback — центр/контрастная зона."""

    points: tuple[TrackPoint, ...]
    fallback: tuple[float, float] = (0.5, 0.5)


def _cv2():
    try:
        import cv2  # type: ignore[import-not-found]
    except ImportError:
        return None
    return cv2


def available() -> bool:
    return _cv2() is not None


def _fallback_center(cv2, frame) -> tuple[float, float]:
    """Центр, если он контрастный; иначе лучшая из соседних зон.

    Равномерный фон по центру — плохой кружок даже без лица. Смотрим несколько
    кандидатов вокруг центра и берём их только при действительно большом выигрыше
    контраста, чтобы не дёргать обычные кадры.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape[:2]
    candidates = ((0.5, 0.5), (0.42, 0.48), (0.58, 0.48), (0.5, 0.42), (0.5, 0.58))
    scored = []
    side = min(width, height)
    for x_norm, y_norm in candidates:
        cx, cy = int(width * x_norm), int(height * y_norm)
        x0 = max(0, min(width - side, cx - side // 2))
        y0 = max(0, min(height - side, cy - side // 2))
        roi = gray[y0 : y0 + side, x0 : x0 + side]
        scored.append((float(roi.std()), x_norm, y_norm))
    center = scored[0]
    best = max(scored)
    if center[0] >= 18.0 or best[0] < center[0] * 1.8:
        return (0.5, 0.5)
    return (best[1], best[2])


def detect_track(
    source: Path,
    *,
    duration: float,
    fps: float = 1.0,
    max_width: int = 320,
) -> FaceTrack | None:
    """Опорные точки лица в координатах 0..1. None — OpenCV/видео недоступны."""
    cv2 = _cv2()
    if cv2 is None or duration <= 0:
        return None
    capture = cv2.VideoCapture(str(source))
    if not capture.isOpened():
        return None
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(cascade_path)
    if cascade.empty():
        capture.release()
        return None

    video_fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(video_fps / max(fps, 0.2))))
    raw: list[TrackPoint] = []
    fallback = (0.5, 0.5)
    frame_index = -1
    try:
        while True:
            if not capture.grab():
                break
            frame_index += 1
            moment = frame_index / video_fps
            if moment > duration + 0.2:
                break
            if frame_index % step:
                continue
            ok, frame = capture.retrieve()
            if not ok:
                continue
            if frame_index == 0:
                fallback = _fallback_center(cv2, frame)
            height, width = frame.shape[:2]
            scale = min(1.0, max_width / max(width, height))
            small = frame
            if scale < 1.0:
                small = cv2.resize(frame, (int(width * scale), int(height * scale)))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            faces = cascade.detectMultiScale(
                gray, scaleFactor=1.08, minNeighbors=3, minSize=(24, 24)
            )
            if len(faces) == 0:
                continue
            x, y, w, h = max(faces, key=lambda item: int(item[2]) * int(item[3]))
            cx = (float(x) + float(w) / 2) / max(1, small.shape[1])
            cy = (float(y) + float(h) / 2) / max(1, small.shape[0])
            raw.append(TrackPoint(moment, cx, cy))
    finally:
        capture.release()

    if not raw:
        return FaceTrack((), fallback)

    # Лёгкое экспоненциальное сглаживание: единичная ложная находка Haar
    # не должна резко дёргать кроп, но настоящее движение догоняется за секунды.
    smoothed = [raw[0]]
    for point in raw[1:]:
        previous = smoothed[-1]
        alpha = 0.7
        smoothed.append(
            TrackPoint(
                point.t,
                previous.x * (1 - alpha) + point.x * alpha,
                previous.y * (1 - alpha) + point.y * alpha,
            )
        )
    return FaceTrack(tuple(smoothed), fallback)


def point_at(track: FaceTrack, moment: float) -> tuple[float, float]:
    """Линейная интерполяция нормализованной точки; вне диапазона — край."""
    points = track.points
    if not points:
        return track.fallback
    if moment <= points[0].t:
        return (points[0].x, points[0].y)
    if moment >= points[-1].t:
        return (points[-1].x, points[-1].y)
    for left, right in zip(points, points[1:], strict=True):
        if left.t <= moment <= right.t:
            share = (moment - left.t) / max(right.t - left.t, 1e-6)
            return (
                left.x + (right.x - left.x) * share,
                left.y + (right.y - left.y) * share,
            )
    return (points[-1].x, points[-1].y)


def window(track: FaceTrack, start: float, duration: float, *, step: float = 1.0) -> FaceTrack:
    """Кусок трека для сегмента длинного видео с локальным временем от нуля."""
    if duration <= 0:
        return track
    count = max(2, int(math.ceil(duration / max(step, 0.2))) + 1)
    points = []
    for index in range(count):
        local = min(duration, index * step)
        x, y = point_at(track, start + local)
        points.append(TrackPoint(local, x, y))
    return FaceTrack(tuple(points), track.fallback)


def scaled_dimensions(width: int, height: int, size: int) -> tuple[int, int]:
    """Размеры после scale=size:size:force_original_aspect_ratio=increase."""
    factor = max(size / max(width, 1), size / max(height, 1))
    return max(size, int(round(width * factor))), max(size, int(round(height * factor)))


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _samples(track: FaceTrack, duration: float, *, count: int = 13) -> list[TrackPoint]:
    count = max(2, count)
    edge = max(duration, 0.1)
    return [
        TrackPoint(edge * index / (count - 1), *point_at(track, edge * index / (count - 1)))
        for index in range(count)
    ]


def _piecewise(points: list[tuple[float, float]]) -> str:
    def render(index: int) -> str:
        if index >= len(points) - 1:
            return f"{points[-1][1]:.2f}"
        t0, v0 = points[index]
        t1, v1 = points[index + 1]
        current = f"{v0:.2f}+({v1 - v0:.2f})*(t-{t0:.3f})/{max(t1 - t0, 0.001):.3f}"
        if index == len(points) - 2:
            rest = f"{v1:.2f}"
        else:
            rest = render(index + 1)
        return f"if(lt(t,{t1:.3f}),{current},{rest})"

    return render(0)


def _axis_expression(
    positions: list[tuple[float, float]], limit: float
) -> str:
    if limit <= 0:
        return "0"
    positions = [(t, _clamp(v, 0.0, limit)) for t, v in positions]
    low = min(v for _, v in positions)
    high = max(v for _, v in positions)
    if high - low < 3.0:
        return f"{positions[len(positions) // 2][1]:.2f}"
    return _piecewise(positions)


def crop_expressions(
    track: FaceTrack | None,
    *,
    width: int,
    height: int,
    size: int,
    duration: float,
) -> tuple[str, str]:
    """x/y для ffmpeg crop, в пикселях уже масштабированного кадра."""
    scaled_w, scaled_h = scaled_dimensions(width, height, size)
    max_x, max_y = scaled_w - size, scaled_h - size
    if track is None:
        return f"{max_x / 2:.2f}", f"{max_y / 2:.2f}"
    samples = _samples(track, duration)
    xs = []
    ys = []
    for point in samples:
        xs.append((point.t, point.x * scaled_w - size / 2))
        ys.append((point.t, point.y * scaled_h - size / 2))
    return _axis_expression(xs, max_x), _axis_expression(ys, max_y)


def escape_expression(expression: str) -> str:
    """Запятые функций выражения не должны разрезать filtergraph на фильтры."""
    return expression.replace(",", "\\,")
