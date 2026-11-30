from __future__ import annotations

import re
from pathlib import Path

import pytest

from cardbot import service
from cardbot.service import build_carousel, carousel_pdf
from cardbot.textsplit import MIN_SHORT_CHARS, TextTooShort, build_deck

LONG = (
    "Карусель — это способ рассказать историю по кадрам. Первый кадр держит внимание, "
    "остальные объясняют. Люди листают быстро, поэтому на карточке должна быть одна мысль. "
    "Цифры лучше слов: 5 карточек читают до конца чаще, чем 10. Финальная карточка просит "
    "действие."
)
SHORT = "Пять карточек читают до конца чаще, чем десять. Люди листают быстро."


def test_short_text_becomes_one_quote_card():
    assert len(SHORT) >= MIN_SHORT_CHARS
    deck = build_deck(SHORT, min_chars=180)
    assert len(deck.slides) == 1
    slide = deck.slides[0]
    assert slide.kind == "point"
    assert slide.body == SHORT
    assert deck.title.startswith("Пять карточек")


def test_text_shorter_than_minimum_is_still_rejected():
    with pytest.raises(TextTooShort):
        build_deck("Слишком мало", min_chars=180)


def test_long_text_still_makes_a_full_carousel():
    deck = build_deck(LONG, min_chars=180)
    assert len(deck.slides) >= 3


def test_carousel_cache_renders_once(tmp_path: Path, monkeypatch):
    calls: list[int] = []
    original = service.render_cards

    def counting(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(service, "render_cards", counting)
    cache = tmp_path / "cache"

    first = build_carousel(
        LONG, out_dir=tmp_path / "out1", min_chars=180, cache_dir=cache
    )
    second = build_carousel(
        LONG, out_dir=tmp_path / "out2", min_chars=180, cache_dir=cache
    )

    assert len(calls) == 1
    assert first.paths == second.paths
    assert all(path.exists() for path in second.paths)


def test_cache_is_per_theme(tmp_path: Path):
    cache = tmp_path / "cache"
    first = build_carousel(
        LONG, out_dir=tmp_path / "a", min_chars=180, cache_dir=cache, theme="minimal"
    )
    second = build_carousel(
        LONG, out_dir=tmp_path / "b", min_chars=180, cache_dir=cache, theme="dark"
    )
    assert first.paths != second.paths


def test_pdf_has_one_page_per_card(tmp_path: Path):
    result = build_carousel(LONG, out_dir=tmp_path / "cards", min_chars=180)
    pdf = carousel_pdf(result.paths, tmp_path / "carousel.pdf")

    data = pdf.read_bytes()
    assert data.startswith(b"%PDF")
    pages = re.findall(rb"/Type\s*/Page(?![s])", data)
    assert len(pages) == len(result.paths)
