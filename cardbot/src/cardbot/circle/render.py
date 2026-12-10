"""Сборка кружка (video note) через ffmpeg: квадрат, субтитры, рамка."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from ..errors import CardBotError
from .facetrack import FaceTrack, crop_expressions, detect_track, escape_expression, window
from .frames import render_frame
from .subs import DEFAULT_STYLE, SUB_STYLES, Cue, SubStyle, to_ass

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"
FONTS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "assets" / "fonts"


class VideoNoteError(CardBotError, RuntimeError):
    user_text = "Не получилось сделать кружок из этого видео."
    pass


class VideoTooLong(VideoNoteError):
    user_text = "Видео слишком длинное."
    def __init__(self, duration: float, limit: float) -> None:
        super().__init__(f"видео длиннее {limit:.0f} с ({duration:.1f} с)")
        self.duration = duration
        self.limit = limit


def probe(path: Path) -> dict:
    result = subprocess.run(
        [
            FFPROBE,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise VideoNoteError(f"ffprobe не прочитал файл: {result.stderr.strip()[:300]}")
    payload = json.loads(result.stdout)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None:
        raise VideoNoteError("в файле нет видеодорожки")
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    duration = float(payload.get("format", {}).get("duration") or video.get("duration") or 0.0)
    return {
        "duration": duration,
        "width": int(video.get("width", 0)),
        "height": int(video.get("height", 0)),
        "has_audio": has_audio,
    }


def build_video_note(
    source: Path,
    out_path: Path,
    cues: tuple[Cue, ...] | list[Cue],
    *,
    frame: str = "ring",
    accent: str = "#B6FF3C",
    handle: str = "@cardbot",
    size: int = 640,
    max_seconds: float = 60.0,
    work_dir: Path | None = None,
    offset: float = 0.0,
    length: float | None = None,
    style: SubStyle | None = None,
    music: Path | None = None,
    mute: bool = False,
    track_face: bool = True,
    face_track: FaceTrack | None = None,
) -> Path:
    """Режет видео в квадрат, вжигает субтитры и рамку, отдаёт mp4 под video_note.

    offset/length — сегмент длинного видео (R5.4): субтитры при этом уже должны
    быть в локальном времени сегмента. Переданный face_track всегда живёт
    во времени исходного видео; окно сегмента вырезается здесь.
    """
    info = probe(source)
    if length is None and info["duration"] > max_seconds + 0.5:
        raise VideoTooLong(info["duration"], max_seconds)

    tmp = Path(tempfile.mkdtemp(prefix="circle-", dir=str(work_dir) if work_dir else None))
    try:
        ass_path = tmp / "subs.ass"
        sub_style = style or SUB_STYLES[DEFAULT_STYLE]
        ass_path.write_text(
            to_ass(
                cues,
                width=size,
                height=size,
                accent=_rgb(accent),
                size=sub_style.size,
                outline=sub_style.outline,
                margin_v=sub_style.margin_v,
                uppercase=sub_style.uppercase,
                alignment=sub_style.position,
                keywords_only=sub_style.keywords_only,
            )
        )
        frame_path = render_frame(
            frame, tmp / "frame.png", size=size, accent=accent, handle=handle
        )

        frame_index = 2 if (music is not None and not mute) else 1
        video_len = length if length is not None else min(info["duration"] - offset, max_seconds)
        track = face_track
        if track is None and track_face:
            track = detect_track(source, duration=min(info["duration"], offset + video_len))
        if track is not None and offset > 0:
            track = window(track, offset, video_len)
        crop_x, crop_y = crop_expressions(
            track,
            width=info["width"],
            height=info["height"],
            size=size,
            duration=max(video_len, 0.1),
        )
        crop = (
            f"crop={size}:{size}:"
            f"{escape_expression(crop_x)}:{escape_expression(crop_y)}"
        )
        filters = (
            f"[0:v]scale={size}:{size}:force_original_aspect_ratio=increase,"
            f"{crop},fps=30,ass=filename=subs.ass"
            + (f":fontsdir='{_escape_filter_path(FONTS_DIR)}'" if FONTS_DIR.exists() else "")
            + f"[bg];[bg][{frame_index}:v]overlay=0:0,format=yuv420p[v]"
        )
        audio_map: list[str] = []
        if mute:
            pass  # без аудиодорожки — выбор «без звука»
        elif music is not None and info["has_audio"]:
            from .music import ducking_filter

            filters += ";" + ducking_filter(video_len)
            audio_map = ["-map", "[aout]"]
        else:
            audio_map = ["-map", "0:a?"]
        command = [
            FFMPEG,
            "-y",
            "-loglevel",
            "error",
        ]
        if offset > 0:
            command += ["-ss", f"{offset:.3f}"]
        command += ["-i", str(source)]
        if music is not None and not mute:
            command += ["-i", str(music)]
        command += [
            "-loop",
            "1",
            "-i",
            str(frame_path),
            "-filter_complex",
            filters,
            "-map",
            "[v]",
            *audio_map,
            "-t",
            f"{video_len:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-profile:v",
            "high",
            "-pix_fmt",
            "yuv420p",
        ]
        if not mute:
            command += [
                "-c:a",
                "aac",
                "-b:a",
                "96k",
                "-ar",
                "44100",
            ]
        command += [
            "-movflags",
            "+faststart",
            str(out_path),
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False, cwd=tmp)
        if result.returncode != 0 or not out_path.exists():
            raise VideoNoteError(f"ffmpeg упал: {result.stderr.strip()[:500]}")
        return out_path
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _escape_filter_path(path: Path) -> str:
    return str(path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
