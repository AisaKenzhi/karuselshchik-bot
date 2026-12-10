"""R5.3: фоновая музыка для кружков.

Луп синтезируется на лету (простые аккорды из синусов) — никаких лицензий,
никаких бинарников в репозитории. Ducking честный: sidechaincompress,
речь придавливает музыку, а не статичное ослабление.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

FFMPEG = "ffmpeg"

# Мягкий лающий пэд: Am — F — C — G по 4 секунды, без резких атак.
_CHORDS = [
    (220.0, 261.63, 329.63),   # Am
    (174.61, 220.0, 261.63),   # F
    (261.63, 329.63, 392.0),   # C
    (196.0, 246.94, 293.66),   # G
]


def ensure_music_loop(cache_dir: Path, *, seconds: float = 16.0) -> Path:
    """Генерирует (один раз) фоновый луп и возвращает путь. Кэшируется в cache_dir."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    out = cache_dir / "music-loop.m4a"
    if out.exists() and out.stat().st_size > 1000:
        return out
    # каждый аккорд — три синуса, сложенные amix; аккорды склеены concat
    chord_wavs = []
    for index, chord in enumerate(_CHORDS):
        wav = cache_dir / f"chord{index}.wav"
        inputs = []
        for freq in chord:
            inputs += ["-f", "lavfi", "-i", f"sine=frequency={freq}:duration=4"]
        subprocess.run(
            [
                FFMPEG, "-y", "-loglevel", "error",
                *inputs,
                "-filter_complex",
                "amix=inputs=3:duration=longest,volume=0.25,"
                "afade=t=in:d=0.8,afade=t=out:st=3.2:d=0.8",
                str(wav),
            ],
            check=True, capture_output=True,
        )
        chord_wavs.append(wav)
    concat = cache_dir / "concat.txt"
    concat.write_text("".join(f"file '{w}'\n" for w in chord_wavs))
    subprocess.run(
        [
            FFMPEG, "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat),
            "-c:a", "aac", "-b:a", "64k", str(out),
        ],
        check=True, capture_output=True,
    )
    for wav in chord_wavs:
        wav.unlink(missing_ok=True)
    concat.unlink(missing_ok=True)
    return out


def ducking_filter(length: float) -> str:
    """Filtergraph: голос придавливает музыку (честный ducking).

    Входы: [0:a] — речь/оригинал, [1:a] — музыкальный луп. Выход: [aout].
    ratio 8 с медленным release — музыка возвращается плавно, без pumping.
    """
    return (
        "[0:a]asplit=2[voice][sc];"
        f"[1:a]aloop=loop=-1:size=2147483647,atrim=duration={length:.3f},"
        "volume=0.9[mus];"
        "[mus][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[duck];"
        "[voice][duck]amix=inputs=2:duration=first:normalize=0[aout]"
    )
