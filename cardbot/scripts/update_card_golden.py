#!/usr/bin/env python3
"""R10.4: перегенерация эталонных карточек tests/data/cards_golden/.

Запускать осознанно, когда раскладка/шрифт меняется нарочно:
    python scripts/update_card_golden.py
После — обязательно глазами посмотреть дифф в git.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cardbot.cards.formats import CARD_FORMATS
from cardbot.cards.render import render_slide
from cardbot.cards.themes import THEMES
from cardbot.textsplit import Deck, Slide

GOLDEN_DIR = Path(__file__).parent.parent / "tests" / "data" / "cards_golden"

# Сложные строки: эмодзи, длинное слово без пробелов, кириллица+латынь+цифры,
# каПс, пункты с переносом. Если раскладка поедет — поедет здесь.
COVER_TITLE = "Как поднять охваты x10 в 2026 году"
BODY_SLIDE = Slide(
    kind="point",
    title="Retention vs Reach",
    body="Оченьдлинноесловобезпробеловкотороеневлезаетвстроку и ломает перенос",
    bullets=(
        "Эмодзи в тексте 🚀 и цифры 42",
        "Кириллица КАПСОМ рядом с latin",
        "Последний пункт с переносом: " + "слово " * 12,
    ),
    index=1,
    total=3,
)

FORMATS = list(CARD_FORMATS)  # portrait, square, story


def matrix() -> list[tuple[str, str, Slide, str]]:
    """(тема, формат, слайд, имя файла) — ровно 20 комбинаций."""
    themes = sorted(THEMES)
    assert len(themes) == 8, f"ожидали 8 тем, стало {len(themes)} — пересмотри матрицу"
    jobs = []
    for theme in themes:
        jobs.append((theme, "portrait", Slide(kind="cover", title=COVER_TITLE, index=0, total=3), f"{theme}-cover"))
    for theme in themes:
        jobs.append((theme, "portrait", BODY_SLIDE, f"{theme}-body"))
    # форматы: квадрат и сторис на двух контрастных темах
    for theme, fmt in (("minimal", "square"), ("dark", "square"), ("neon", "story"), ("pastel", "story")):
        jobs.append((theme, fmt, BODY_SLIDE, f"{theme}-{fmt}"))
    return jobs


def render_all(out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered = []
    with tempfile.TemporaryDirectory() as tmp:
        for theme, fmt, slide, name in matrix():
            deck = Deck(slides=(slide,), title=slide.title)
            _, size = CARD_FORMATS[fmt]
            path = render_slide(
                deck, Path(tmp), 0,
                theme=theme, size=size, handle="@cardbot",
            )
            target = out_dir / f"{name}.png"
            target.write_bytes(Path(path).read_bytes())
            rendered.append(target)
    return rendered


def main() -> None:
    rendered = render_all(GOLDEN_DIR)
    print(f"обновлено эталонов: {len(rendered)} в {GOLDEN_DIR}")


if __name__ == "__main__":
    main()
