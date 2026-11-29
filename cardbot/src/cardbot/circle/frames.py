"""Рамки и подпись для кружка.

Всё рисуется внутри вписанного круга: клиент Telegram сам обрезает квадрат по кругу,
поэтому декор в углах был бы срезан.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

from ..fonts import font as load_font

FRAMES = ("none", "ring", "neon", "sticker")
SUPERSAMPLE = 2


def _hex(rgb: str) -> tuple[int, int, int]:
    value = rgb.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def render_frame(
    style: str,
    out_path: Path,
    *,
    size: int = 640,
    accent: str = "#B6FF3C",
    handle: str = "@cardbot",
) -> Path:
    """PNG с прозрачным фоном: кольцо, свечение и аккуратная подпись."""
    if style not in FRAMES:
        style = "ring"
    scale = SUPERSAMPLE
    canvas = size * scale
    image = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image, "RGBA")
    center = canvas / 2
    radius = canvas / 2 - 24 * scale
    color = _hex(accent)

    if style == "none":
        pass
    elif style == "ring":
        draw.ellipse(
            [center - radius, center - radius, center + radius, center + radius],
            outline=(255, 255, 255, 232),
            width=int(4 * scale),
        )
        inner = radius - 14 * scale
        draw.ellipse(
            [center - inner, center - inner, center + inner, center + inner],
            outline=(255, 255, 255, 40),
            width=int(2 * scale),
        )
    elif style == "neon":
        draw.ellipse(
            [center - radius, center - radius, center + radius, center + radius],
            outline=(*color, 255),
            width=int(6 * scale),
        )
        inner = radius - 20 * scale
        draw.ellipse(
            [center - inner, center - inner, center + inner, center + inner],
            outline=(*color, 90),
            width=int(3 * scale),
        )
    elif style == "sticker":
        draw.ellipse(
            [center - radius, center - radius, center + radius, center + radius],
            outline=(*color, 220),
            width=int(4 * scale),
        )
        _star(draw, (center + radius * 0.74, center - radius * 0.74), 30 * scale, color, scale)

    if style != "none" and handle:
        fnt = load_font("inter", 24 * scale, 600)
        label = handle if handle.startswith("@") else f"@{handle}"
        text_width = fnt.getlength(label)
        baseline = 74 * scale
        draw.rounded_rectangle(
            [center - text_width / 2 - 16 * scale, baseline - 22 * scale,
             center + text_width / 2 + 16 * scale, baseline + 16 * scale],
            radius=19 * scale,
            fill=(0, 0, 0, 110),
        )
        draw.text(
            (center, baseline - 3 * scale),
            label,
            font=fnt,
            fill=(255, 255, 255, 230),
            anchor="mm",
        )

    image = image.resize((size, size), Image.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, "PNG", optimize=True)
    return out_path


def _star(
    draw: ImageDraw.ImageDraw,
    center: tuple[float, float],
    radius: float,
    color: tuple[int, int, int],
    scale: int,
) -> None:
    points = []
    for index in range(8):
        angle = math.pi / 4 * index - math.pi / 2
        r = radius if index % 2 == 0 else radius * 0.36
        points.append((center[0] + math.cos(angle) * r, center[1] + math.sin(angle) * r))
    draw.polygon(points, fill=(*color, 255))
    draw.ellipse(
        [
            center[0] - 3 * scale,
            center[1] - 3 * scale,
            center[0] + 3 * scale,
            center[1] + 3 * scale,
        ],
        fill=(255, 255, 255, 255),
    )
