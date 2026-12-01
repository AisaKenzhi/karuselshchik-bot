"""Рендер карточек карусели в PNG 1080x1350 без браузера (Pillow)."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from ..brand import LOGO_MAX_SHARE, brand_theme
from ..fonts import font as load_font
from ..textsplit import Deck, Slide
from .text import draw_lines, fit, line_height, text_height, wrap
from .themes import Theme, get_theme

MARGIN = 96
WATERMARK_TEXT = "{handle} · карусели за 10 секунд"

BODY_MAX = 46
BODY_MIN = 28
BODY_STEP = 2
BULLET_GAP = 26


def _radial_mask(radius: int, alpha: int) -> Image.Image:
    """Мягкое пятно: непрозрачно в центре, ровно 0 на границе радиуса."""
    steps = 96
    half = (steps - 1) / 2
    mask = Image.new("L", (steps, steps))
    mask.putdata(
        [
            int(max(0.0, 1.0 - math.hypot(x - half, y - half) / half) ** 2 * alpha)
            for y in range(steps)
            for x in range(steps)
        ]
    )
    return mask.resize((radius * 2, radius * 2), Image.LANCZOS)


class CardRenderer:
    def __init__(
        self,
        theme: Theme,
        *,
        size: tuple[int, int] = (1080, 1350),
        handle: str = "@cardbot",
        accent: tuple[int, int, int] | None = None,
        logo: Path | str | None = None,
        background: Path | str | None = None,
    ) -> None:
        self.accent = accent
        self.theme = brand_theme(theme, accent)
        self.size = size
        self.handle = handle if handle.startswith("@") else f"@{handle}"
        self.logo = Path(logo) if logo is not None else None
        self.background = Path(background) if background is not None else None
        self.body_size: int | None = None

    # ---------------------------------------------------------------- утилиты
    @property
    def width(self) -> int:
        return self.size[0]

    @property
    def height(self) -> int:
        return self.size[1]

    @property
    def inner_width(self) -> int:
        return self.width - MARGIN * 2

    @property
    def bottom_limit(self) -> int:
        return self.height - MARGIN - 70

    def _page(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        r, g, b = self.theme.bg
        image = Image.new("RGBA", self.size, (r, g, b, 255))
        return image, ImageDraw.Draw(image, "RGBA")

    def _photo_page(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        """Фон-фото обложки: кадр заполняется целиком, сверху затемнение и градиент."""
        with Image.open(self.background) as raw:
            photo = raw.convert("RGB")
        scale = max(self.width / photo.width, self.height / photo.height)
        photo = photo.resize(
            (round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS
        )
        left = (photo.width - self.width) // 2
        top = (photo.height - self.height) // 2
        image = photo.crop((left, top, left + self.width, top + self.height)).convert(
            "RGBA"
        )
        image.alpha_composite(Image.new("RGBA", self.size, (12, 12, 14, 150)))
        shade = Image.new("RGBA", (1, self.height))
        for y in range(self.height):
            alpha = int(40 + 150 * (y / self.height) ** 2)
            shade.putpixel((0, y), (8, 8, 10, alpha))
        image.alpha_composite(shade.resize(self.size))
        return image, ImageDraw.Draw(image, "RGBA")

    def _glow(self, image: Image.Image, center: tuple[int, int], radius: int, alpha: int) -> None:
        r, g, b = self.theme.accent
        layer = Image.new("RGBA", (radius * 2, radius * 2), (r, g, b, 0))
        layer.putalpha(_radial_mask(radius, alpha))
        image.alpha_composite(layer, (center[0] - radius, center[1] - radius))

    def _mix(self, color: tuple[int, int, int], alpha: int) -> tuple[int, int, int, int]:
        """Цвет color поверх фона с прозрачностью alpha (0–255).

        ImageDraw не смешивает альфу, поэтому полупрозрачные линии и рамки
        считаем вручную — иначе они ложатся на карточку сплошным цветом.
        """
        k = max(0, min(255, alpha)) / 255
        mixed = tuple(
            round(bg + (c - bg) * k) for bg, c in zip(self.theme.bg, color, strict=True)
        )
        return (*mixed, 255)

    def _decor(self, image: Image.Image, draw: ImageDraw.ImageDraw, kind: str) -> None:
        style = self.theme.style
        fr, fg_, fb = self.theme.fg
        if style == "minimal":
            draw.rectangle(
                [40, 40, self.width - 41, self.height - 41], outline=(fr, fg_, fb, 38), width=2
            )
        elif style == "notes":
            line_color = (228, 224, 205, 255)
            y = 300
            while y < self.height - 40:
                draw.line(
                    [(MARGIN - 24, y), (self.width - MARGIN + 24, y)], fill=line_color, width=2
                )
                y += 78
            draw.line([(56, 0), (56, self.height)], fill=(230, 168, 158, 255), width=2)
        elif style == "dark":
            if kind == "cover":
                self._glow(image, (self.width - 60, 120), 420, 40)
                self._glow(image, (80, self.height - 80), 380, 26)
            else:
                self._glow(image, (self.width - 30, 80), 360, 26)
        elif style == "grid":
            line = self._mix(self.theme.accent, 26)
            step = 90
            for x in range(0, self.width, step):
                draw.line([(x, 0), (x, self.height)], fill=line, width=1)
            for y in range(0, self.height, step):
                draw.line([(0, y), (self.width, y)], fill=line, width=1)
            draw.rectangle(
                [40, 40, self.width - 41, self.height - 41],
                outline=self._mix(self.theme.accent, 90),
                width=2,
            )
        elif style == "blocks":
            draw.rectangle(
                [34, 34, self.width - 35, self.height - 35],
                outline=(*self.theme.fg, 255),
                width=10,
            )
            draw.rectangle(
                [self.width - 196, 34, self.width - 35, 196], fill=(*self.theme.fg, 255)
            )
            draw.rectangle(
                [self.width - 186, 44, self.width - 45, 186], fill=(*self.theme.bg, 255)
            )
            draw.rectangle(
                [self.width - 156, 74, self.width - 75, 155], fill=(*self.theme.accent, 255)
            )
            draw.rectangle(
                [34, self.height - 196, 196, self.height - 35], fill=(*self.theme.fg, 255)
            )
        elif style == "soft":
            if kind == "cover":
                self._glow(image, (self.width - 70, 140), 430, 52)
                self._glow(image, (70, self.height - 90), 360, 30)
            else:
                self._glow(image, (self.width - 40, 90), 330, 32)
            draw.rectangle(
                [40, 40, self.width - 41, self.height - 41],
                outline=self._mix(self.theme.fg, 30),
                width=2,
            )

    def _footer(self, draw: ImageDraw.ImageDraw, slide: Slide) -> None:
        total = max(slide.total, 1)
        index = max(slide.index, 1)
        y = self.height - MARGIN - 6
        x = MARGIN
        for position in range(1, total + 1):
            active = position == index
            width = 42 if active else 12
            color = (*self.theme.accent, 255) if active else (*self.theme.muted, 110)
            draw.rounded_rectangle([x, y - 6, x + width, y + 6], radius=6, fill=color)
            x += width + 14
        counter = load_font("inter", 26, 600)
        draw.text(
            (self.width - MARGIN, y),
            f"{index} / {total}",
            font=counter,
            fill=(*self.theme.muted, 255),
            anchor="rm",
        )

    def _kicker(self, draw: ImageDraw.ImageDraw, text: str) -> None:
        fnt = load_font("inter", 26, 700)
        spaced = " ".join(char for char in text.upper())
        draw.text((MARGIN, MARGIN), spaced, font=fnt, fill=(*self.theme.accent, 255))
        bar_y = MARGIN + 40
        draw.rectangle([MARGIN, bar_y, MARGIN + 56, bar_y + 4], fill=(*self.theme.accent, 255))

    # ------------------------------------------------------- геометрия текста
    def _title_block(self, slide: Slide) -> tuple[int, object, list[str]]:
        is_notes = self.theme.style == "notes"
        title_font, lines = fit(
            slide.title,
            family=self.theme.title_family,
            weight=self.theme.title_weight,
            max_size=96 if is_notes else 84,
            min_size=48,
            max_width=self.inner_width,
            max_lines=3,
            max_height=300,
            line_factor=1.2,
        )
        return 232, title_font, lines

    def _body_top(self, slide: Slide) -> int:
        if not slide.title:
            return 232
        start, title_font, lines = self._title_block(slide)
        return int(start + text_height(lines, title_font, 1.2) + 44)

    def _body_blocks(self, slide: Slide, size: int):
        if slide.bullets:
            fnt = load_font("inter", size, 500)
            return fnt, [wrap(item, fnt, self.inner_width - 46) for item in slide.bullets]
        fnt = load_font("inter", size, 400)
        return fnt, [wrap(slide.body, fnt, self.inner_width)]

    def _body_height(self, slide: Slide, size: int) -> int:
        fnt, blocks = self._body_blocks(slide, size)
        step = line_height(fnt, 1.5 if not slide.bullets else 1.4)
        total = sum(len(block) * step for block in blocks)
        if slide.bullets:
            total += (len(blocks) - 1) * BULLET_GAP
        return int(total)

    def _needed_size(self, slide: Slide) -> int:
        top = self._body_top(slide)
        available = self.bottom_limit - top
        for size in range(BODY_MAX, BODY_MIN - 1, -BODY_STEP):
            if self._body_height(slide, size) <= available:
                return size
        return BODY_MIN

    # ----------------------------------------------------------------- карточки
    def cover(self, slide: Slide) -> Image.Image:
        base = self.theme
        if self.background is not None:
            try:
                image, draw = self._photo_page()
            except (OSError, ValueError):
                image, draw = self._page()
                self._decor(image, draw, "cover")
            else:
                self.theme = brand_theme(
                    replace(
                        base,
                        bg=(12, 12, 14),
                        fg=(246, 246, 246),
                        muted=(212, 212, 214),
                    ),
                    self.accent,
                )
        else:
            image, draw = self._page()
            self._decor(image, draw, "cover")
        self._kicker(draw, "карусель")

        title_font, lines = fit(
            slide.title or "Без заголовка",
            family=self.theme.title_family,
            weight=self.theme.title_weight,
            max_size=112,
            min_size=58,
            max_width=self.inner_width,
            max_lines=5,
            max_height=600,
            line_factor=1.16,
        )
        bottom = draw_lines(
            draw, lines, title_font, (MARGIN, 330), (*self.theme.fg, 255), line_factor=1.16
        )

        rule_y = bottom + 40
        draw.rectangle([MARGIN, rule_y, MARGIN + 120, rule_y + 10], fill=(*self.theme.accent, 255))

        if slide.body:
            sub_font, sub_lines = fit(
                slide.body,
                weight=400,
                max_size=44,
                min_size=32,
                max_width=self.inner_width,
                max_lines=3,
                max_height=210,
                line_factor=1.45,
            )
            draw_lines(
                draw,
                sub_lines,
                sub_font,
                (MARGIN, rule_y + 46),
                (*self.theme.muted, 255),
                line_factor=1.45,
            )

        self._footer(draw, slide)
        self.theme = base
        return image

    def point(self, slide: Slide) -> Image.Image:
        image, draw = self._page()
        self._decor(image, draw, "point")

        number_font = load_font("inter", 24, 700)
        draw.text(
            (MARGIN, MARGIN),
            f"{slide.index:02d}",
            font=number_font,
            fill=(*self.theme.accent, 255),
        )
        draw.text(
            (MARGIN + 58, MARGIN),
            f"из {slide.total:02d}",
            font=number_font,
            fill=(*self.theme.muted, 255),
        )

        y = 232
        if slide.title:
            start, title_font, title_lines = self._title_block(slide)
            y = draw_lines(
                draw,
                title_lines,
                title_font,
                (MARGIN, start),
                (*self.theme.fg, 255),
                line_factor=1.2,
            )
            y += 44

        size = self.body_size or self._needed_size(slide)
        fnt, blocks = self._body_blocks(slide, size)
        if slide.bullets:
            self._draw_bullets(draw, blocks, fnt, y, size)
        else:
            draw_lines(
                draw, blocks[0], fnt, (MARGIN, y), (*self.theme.fg, 235), line_factor=1.5
            )

        self._footer(draw, slide)
        return image

    def _draw_bullets(
        self,
        draw: ImageDraw.ImageDraw,
        blocks: list[list[str]],
        fnt,
        start_y: int,
        size: int,
    ) -> None:
        dot_x = MARGIN + 6
        text_x = MARGIN + 46
        y = start_y
        radius = max(6, size // 5)
        for block in blocks:
            center_y = y + size * 0.46
            draw.ellipse(
                [dot_x, center_y - radius, dot_x + 2 * radius, center_y + radius],
                fill=(*self.theme.accent, 255),
            )
            draw_lines(draw, block, fnt, (text_x, y), (*self.theme.fg, 235), line_factor=1.4)
            y += text_height(block, fnt, 1.4) + BULLET_GAP

    def closing(self, slide: Slide, cta: str, watermark: str | None) -> Image.Image:
        fr, fg_, fb = self.theme.fg
        image = Image.new("RGBA", self.size, (fr, fg_, fb, 255))
        draw = ImageDraw.Draw(image, "RGBA")
        accent = (*self.theme.accent, 255)
        bg = (*self.theme.bg, 255)

        cta_font, lines = fit(
            cta,
            family=self.theme.title_family,
            weight=self.theme.title_weight,
            max_size=96,
            min_size=46,
            max_width=self.inner_width - 40,
            max_lines=4,
            max_height=700,
            line_factor=1.22,
        )
        step = line_height(cta_font, 1.22)
        block_height = step * len(lines)
        top = (self.height - block_height) // 2 - 40

        draw.rectangle([MARGIN, top - 90, MARGIN + 96, top - 82], fill=accent)
        y = top
        for line in lines:
            draw.text((MARGIN, y), line, font=cta_font, fill=bg)
            y += step

        if watermark:
            wm_font = load_font("inter", 28, 600)
            text_width = wm_font.getlength(watermark)
            pill_top = self.height - MARGIN - 64
            draw.rounded_rectangle(
                [MARGIN, pill_top, MARGIN + text_width + 48, pill_top + 62],
                radius=31,
                outline=(bg[0], bg[1], bg[2], 90),
                width=2,
            )
            draw.text(
                (MARGIN + 24, pill_top + 31),
                watermark,
                font=wm_font,
                fill=(bg[0], bg[1], bg[2], 220),
                anchor="lm",
            )
        self._draw_logo(image)
        return image

    def _draw_logo(self, image: Image.Image) -> None:
        """Логотип пользователя в правом нижнем углу: не больше 12% ширины."""
        if self.logo is None:
            return
        try:
            with Image.open(self.logo) as raw:
                mark = raw.convert("RGBA")
        except (OSError, ValueError):
            return
        max_side = int(self.width * LOGO_MAX_SHARE)
        mark.thumbnail((max_side, max_side), Image.LANCZOS)
        radius = max(8, min(mark.size) // 8)
        corners = Image.new("L", mark.size, 0)
        ImageDraw.Draw(corners).rounded_rectangle(
            [0, 0, mark.size[0] - 1, mark.size[1] - 1], radius=radius, fill=255
        )
        mark.putalpha(ImageChops.multiply(mark.getchannel("A"), corners))
        image.paste(
            mark,
            (self.width - MARGIN - mark.size[0], self.height - MARGIN - mark.size[1]),
            mark,
        )

    # ------------------------------------------------------------------- пачка
    def deck_body_size(self, deck: Deck) -> int | None:
        """Один кегль тела на всю карусель: по самой тесной карточке-пункту."""
        points = [s for s in deck.slides if s.kind == "point"]
        return min(self._needed_size(slide) for slide in points) if points else None

    def _render_slide(
        self,
        slide: Slide,
        path: Path,
        *,
        watermark: str | None,
        cta: str | None,
    ) -> Path:
        if slide.kind == "cover":
            image = self.cover(slide)
        elif slide.kind == "closing":
            image = self.closing(slide, cta or self.theme.cta, watermark)
        else:
            image = self.point(slide)
        image.convert("RGB").save(path, "PNG", optimize=True)
        return path

    def render_deck(
        self,
        deck: Deck,
        out_dir: Path,
        *,
        watermark: str | None = None,
        cta: str | None = None,
    ) -> list[Path]:
        body_size = self.deck_body_size(deck)
        if body_size is not None:
            self.body_size = body_size

        out_dir.mkdir(parents=True, exist_ok=True)
        return [
            self._render_slide(
                slide,
                out_dir / f"card_{position:02d}.png",
                watermark=watermark,
                cta=cta,
            )
            for position, slide in enumerate(deck.slides, start=1)
        ]

    def render_one(
        self,
        deck: Deck,
        out_dir: Path,
        position: int,
        *,
        body_size: int | None = None,
        watermark: str | None = None,
        cta: str | None = None,
    ) -> Path:
        """Перерисовывает одну карточку, не трогая остальные файлы.

        `body_size` берётся от исходной карусели: тот же кегль, чтобы вёрстка
        соседних карточек осталась прежней.
        """
        if body_size is None:
            body_size = self.deck_body_size(deck)
        if body_size is not None:
            self.body_size = body_size
        out_dir.mkdir(parents=True, exist_ok=True)
        return self._render_slide(
            deck.slides[position - 1],
            out_dir / f"card_{position:02d}.png",
            watermark=watermark,
            cta=cta,
        )


def watermark_label(handle: str) -> str:
    handle = handle if handle.startswith("@") else f"@{handle}"
    return WATERMARK_TEXT.format(handle=handle)


def render_deck(
    deck: Deck,
    out_dir: Path,
    *,
    theme: str = "minimal",
    handle: str = "@cardbot",
    size: tuple[int, int] = (1080, 1350),
    with_watermark: bool = True,
    cta: str | None = None,
    accent: tuple[int, int, int] | None = None,
    logo: Path | str | None = None,
    background: Path | str | None = None,
) -> list[Path]:
    renderer = CardRenderer(
        get_theme(theme),
        size=size,
        handle=handle,
        accent=accent,
        logo=logo,
        background=background,
    )
    label = watermark_label(handle) if with_watermark else None
    return renderer.render_deck(deck, out_dir, watermark=label, cta=cta)


def render_slide(
    deck: Deck,
    out_dir: Path,
    position: int,
    *,
    theme: str = "minimal",
    handle: str = "@cardbot",
    size: tuple[int, int] = (1080, 1350),
    with_watermark: bool = True,
    cta: str | None = None,
    body_size: int | None = None,
    accent: tuple[int, int, int] | None = None,
    logo: Path | str | None = None,
    background: Path | str | None = None,
) -> Path:
    """Одна карточка из готовой колоды: остальные файлы в `out_dir` не трогаются."""
    renderer = CardRenderer(
        get_theme(theme),
        size=size,
        handle=handle,
        accent=accent,
        logo=logo,
        background=background,
    )
    label = watermark_label(handle) if with_watermark else None
    return renderer.render_one(
        deck, out_dir, position, body_size=body_size, watermark=label, cta=cta
    )
