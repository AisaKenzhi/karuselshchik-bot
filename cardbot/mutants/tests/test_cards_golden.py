"""R10.4: golden-тесты рендера каруселей — 20 эталонов (8 тем × форматы × сложные строки).

Сравнение попиксельное с допуском: средняя модульная разность уменьшенного
серого кадра + доля заметно различающихся пикселей. Устойчиво к minor-версиям
freetype, ломается от смены шрифта, отступов, цветов и раскладки — это и есть
смысл теста. При падении рядом с golden пишется `<name>.actual.png` и
`<name>.diff.png` — сразу видно, что поехало.

Эталоны обновляются осознанно: scripts/update_card_golden.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from update_card_golden import matrix, render_all  # noqa: E402

GOLDEN_DIR = Path(__file__).parent / "data" / "cards_golden"
TOLERANCE_MEAN = 6.0  # средняя модульная разность 0..255 на уменьшенном кадре
TOLERANCE_SHARE = 0.02  # не более 2% пикселей с разностью > 32


def _thumb(img: Image.Image, size: int = 96) -> list[int]:
    return list(img.convert("L").resize((size, size), Image.LANCZOS).tobytes())


def _compare(actual_png: Path, golden_png: Path) -> tuple[float, float]:
    with Image.open(actual_png) as a, Image.open(golden_png) as b:
        assert a.size == b.size, f"размер {a.size} != эталон {b.size}"
        ta, tb = _thumb(a), _thumb(b)
        mean_diff = sum(abs(x - y) for x, y in zip(ta, tb, strict=True)) / len(ta)
        # попиксельная доля заметных различий на полном кадре
        diff = ImageChops.difference(a.convert("L"), b.convert("L"))
        hist = diff.histogram()
        bad = sum(hist[33:])
        share = bad / (diff.width * diff.height)
    return mean_diff, share


def test_golden_cards_match(tmp_path):
    rendered_dir = tmp_path / "rendered"
    rendered = render_all(rendered_dir)
    assert len(rendered) == 20, "матрица должна давать ровно 20 эталонов"
    failures = []
    for actual in rendered:
        golden = GOLDEN_DIR / actual.name
        assert golden.exists(), f"нет эталона {golden} — запусти update_card_golden.py"
        mean_diff, share = _compare(actual, golden)
        if mean_diff > TOLERANCE_MEAN or share > TOLERANCE_SHARE:
            # дифф рядом с эталоном: сразу видно, что поехало
            with Image.open(actual) as a, Image.open(golden) as b:
                diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
                a.save(GOLDEN_DIR / f"{actual.stem}.actual.png")
                diff.save(GOLDEN_DIR / f"{actual.stem}.diff.png")
            failures.append(
                f"{actual.name}: mean={mean_diff:.1f} share={share:.3f} "
                f"(дифф: {GOLDEN_DIR / f'{actual.stem}.diff.png'})"
            )
    assert not failures, "golden-расхождения:\n" + "\n".join(failures)


def test_render_is_deterministic(tmp_path):
    """Один и тот же ввод — бит в бит тот же PNG (Pillow детерминирован)."""
    import hashlib

    a = render_all(tmp_path / "a")
    b = render_all(tmp_path / "b")
    for fa, fb in zip(a, b, strict=True):
        assert hashlib.sha256(fa.read_bytes()).hexdigest() == hashlib.sha256(
            fb.read_bytes()
        ).hexdigest(), f"{fa.name} недетерминирован"


def test_layout_change_breaks_golden(tmp_path):
    """Приёмка: изменение отступа/шрифта ЛОМАЕТ тест — иначе он бессмыслен."""
    import cardbot.cards.render as render_mod

    golden = GOLDEN_DIR / "minimal-cover.png"
    if not golden.exists():
        pytest.skip("эталоны не сгенерированы")
    original_margin = render_mod.MARGIN
    try:
        render_mod.MARGIN = original_margin + 40  # сдвинули отступ
        broken = render_all(tmp_path / "broken")
        target = next(p for p in broken if p.name == "minimal-cover.png")
        mean_diff, share = _compare(target, golden)
        assert mean_diff > TOLERANCE_MEAN or share > TOLERANCE_SHARE, (
            f"смена отступа на 40px НЕ сломала тест (mean={mean_diff:.1f}, "
            f"share={share:.3f}) — golden бессмыслен"
        )
    finally:
        render_mod.MARGIN = original_margin


def test_matrix_covers_themes_and_formats():
    themes = {t for t, _, _, _ in matrix()}
    formats = {f for _, f, _, _ in matrix()}
    assert len(themes) == 8
    assert formats == {"portrait", "square", "story"}
