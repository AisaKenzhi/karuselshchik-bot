from __future__ import annotations

from cardbot.ab import (
    VARIANTS,
    cta_text,
    cta_variant,
    metric_rendered,
    metric_taken,
)
from cardbot.cards.themes import THEMES
from cardbot.service import _cache_key


def test_variant_is_stable_and_split_evenly():
    assert cta_variant(42) == cta_variant(42)
    assert {cta_variant(1), cta_variant(2)} == set(VARIANTS)


def test_variant_a_keeps_theme_cta():
    default = THEMES["minimal"].cta
    assert cta_text("A", default) == default


def test_variant_b_has_its_own_cta():
    default = THEMES["minimal"].cta
    other = cta_text("B", default)
    assert other != default
    assert "Сделай такую же" in other


def test_metrics_are_named_per_variant():
    assert metric_rendered("A") == "ab_render_A"
    assert metric_taken("B") == "ab_taken_B"


def test_cache_key_differs_between_variants():
    def key(cta):
        return _cache_key("текст", "minimal", "@bot", (1080, 1350), True, 180, 7, 40, cta)

    assert key("one") != key("two")
    assert key(None) != key("")
    assert key("one") == key("one")


def test_stats_show_ab_lines_when_measured():
    from cardbot.metrics import format_stats

    text = format_stats(
        {"ab_render_A": 10, "ab_taken_A": 2, "ab_render_B": 4, "ab_taken_B": 0},
        payments=0,
        pro=0,
        free=0,
    )

    assert "CTA A: показан 10, забрали 2 (20 %)" in text
    assert "CTA B: показан 4, забрали 0" in text


def test_stats_hide_ab_lines_until_measured():
    from cardbot.metrics import format_stats

    text = format_stats({}, payments=0, pro=0, free=0)

    assert "CTA" not in text
