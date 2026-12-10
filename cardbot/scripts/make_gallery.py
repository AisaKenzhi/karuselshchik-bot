#!/usr/bin/env python3
"""R10.5: контактный лист всех тем и форматов в docs/gallery/.

Собирает каждую тему (cover + body) и все форматы, склеивает в контактные
листы-гриды — регрессии видно глазами в PR-диффе. Запуск:
    python scripts/make_gallery.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from PIL import Image, ImageDraw  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from update_card_golden import BODY_SLIDE, COVER_TITLE, FORMATS  # noqa: E402

from cardbot.cards.formats import CARD_FORMATS  # noqa: E402
from cardbot.cards.render import render_slide  # noqa: E402
from cardbot.cards.themes import THEMES  # noqa: E402
from cardbot.textsplit import Deck, Slide  # noqa: E402

OUT = Path(__file__).parent.parent / "docs" / "gallery"
THUMB_W = 270  # четверть ширины — вся тема влезает в строку грида


def contact_sheet(images: list[tuple[str, Path]], target: Path, cols: int) -> None:
    """Грид из превью с подписями: (подпись, файл) → один PNG."""
    thumbs = []
    for label, path in images:
        with Image.open(path) as img:
            ratio = THUMB_W / img.width
            thumb = img.resize((THUMB_W, int(img.height * ratio)), Image.LANCZOS).convert("RGB")
        thumbs.append((label, thumb))
    label_h = 24
    cell_h = max(t.height for _, t in thumbs) + label_h
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * THUMB_W, rows * cell_h), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    for i, (label, thumb) in enumerate(thumbs):
        x, y = (i % cols) * THUMB_W, (i // cols) * cell_h
        sheet.paste(thumb, (x, y + label_h))
        draw.text((x + 6, y + 5), label, fill=(230, 230, 230))
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        # 1) все темы: обложка + контентная карточка в портрете
        cover_title = Slide(kind="cover", title=COVER_TITLE, index=0, total=3)
        theme_cards = []
        for theme in sorted(THEMES):
            for kind, slide in (("cover", cover_title), ("body", BODY_SLIDE)):
                deck = Deck(slides=(slide,), title=slide.title)
                path = render_slide(deck, Path(tmp), 0, theme=theme, handle="@cardbot")
                theme_cards.append((f"{theme} · {kind}", Path(path)))
                # copy: render_slide кладёт в tmp под одинаковым именем
                keep = Path(tmp) / f"{theme}-{kind}.png"
                keep.write_bytes(Path(path).read_bytes())
                theme_cards[-1] = (f"{theme} · {kind}", keep)
        contact_sheet(theme_cards, OUT / "themes.png", cols=4)

        # 2) форматы: одна тема во всех размерах
        fmt_cards = []
        for fmt in FORMATS:
            _, size = CARD_FORMATS[fmt]
            deck = Deck(slides=(BODY_SLIDE,), title=BODY_SLIDE.title)
            path = render_slide(deck, Path(tmp), 0, theme="minimal", size=size, handle="@cardbot")
            keep = Path(tmp) / f"fmt-{fmt}.png"
            keep.write_bytes(Path(path).read_bytes())
            fmt_cards.append((f"{fmt} · {size[0]}×{size[1]}", keep))
        contact_sheet(fmt_cards, OUT / "formats.png", cols=3)

    print(f"контактные листы: {OUT}/themes.png, {OUT}/formats.png")


if __name__ == "__main__":
    main()
