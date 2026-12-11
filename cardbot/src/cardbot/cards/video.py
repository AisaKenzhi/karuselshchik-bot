"""Видео-карусель: mp4-слайдшоу из готовых карточек (R12.2, первый срез — без озвучки).

ffmpeg собирает кадры цепочкой xfade-переходов; размеры приводятся к чётным
для yuv420p. Детерминированно: одинаковые карточки — одинаковое видео.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"

SLIDE_SECONDS = 2.5
XFADE_SECONDS = 0.5
MAX_SLIDES = 12


def build_video(card_paths: list[Path], out_path: Path) -> Path:
    """Слайдшоу mp4 из карточек: fade-переходы, ~2.5 с на слайд.

    Лимит MAX_SLIDES — иначе filtergraph раздувается, а зритель устаёт.
    """
    paths = [Path(p) for p in card_paths[:MAX_SLIDES]]
    if len(paths) < 2:
        raise ValueError("нужно хотя бы две карточки")
    for p in paths:
        if not p.exists():
            raise FileNotFoundError(str(p))

    inputs: list[str] = []
    for p in paths:
        inputs += ["-loop", "1", "-t", str(SLIDE_SECONDS), "-i", str(p)]

    n = len(paths)
    filters: list[str] = []
    # нормализация: чётные размеры и единый SAR — xfade капризен к входам
    for i in range(n):
        # карточки колоды одного размера — достаточно чётных граней для yuv420p
        filters.append(f"[{i}:v]scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1,fps=24[s{i}]")
    step = SLIDE_SECONDS - XFADE_SECONDS  # чистое время показа между переходами
    prev = "s0"
    for i in range(1, n):
        out = f"x{i}" if i < n - 1 else "vout"
        # xfade отсчитывает offset по первой дорожке: накопленный стык минус перекрытие
        offset = step * i
        filters.append(
            f"[{prev}][s{i}]xfade=transition=fade:duration={XFADE_SECONDS}:offset={offset:.2f}[{out}]"
        )
        prev = out

    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [FFMPEG, "-y", "-loglevel", "error", *inputs,
         "-filter_complex", ";".join(filters), "-map", "[vout]",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(out_path)],
        check=True,
    )
    return out_path


def video_duration(card_count: int) -> float:
    """Ожидаемая длительность: слайды минус перекрытия переходов."""
    n = min(card_count, MAX_SLIDES)
    return SLIDE_SECONDS * n - XFADE_SECONDS * (n - 1)
