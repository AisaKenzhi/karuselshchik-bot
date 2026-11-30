from __future__ import annotations

import hashlib

import pytest
from PIL import Image

from cardbot.cards.render import CardRenderer, render_deck, watermark_label
from cardbot.cards.themes import THEMES, get_theme
from cardbot.textsplit import Slide, build_deck

CARD_SIZE = (1080, 1350)


@pytest.fixture
def deck(sample_text):
    return build_deck(sample_text)


@pytest.mark.parametrize("theme", list(THEMES))
def test_every_card_is_1080x1350_png(deck, tmp_path, theme):
    paths = render_deck(deck, tmp_path / theme, theme=theme, handle="@carouselbot")
    assert len(paths) == len(deck)
    for path in paths:
        assert path.suffix == ".png"
        with Image.open(path) as image:
            assert image.size == CARD_SIZE
            assert image.mode == "RGB"
        assert path.stat().st_size > 20_000


def test_rendering_is_deterministic(deck, tmp_path):
    first = render_deck(deck, tmp_path / "a", theme="dark", handle="@carouselbot")
    second = render_deck(deck, tmp_path / "b", theme="dark", handle="@carouselbot")
    digests_first = [hashlib.sha256(p.read_bytes()).hexdigest() for p in first]
    digests_second = [hashlib.sha256(p.read_bytes()).hexdigest() for p in second]
    assert digests_first == digests_second


def test_each_theme_paints_its_own_background(tmp_path):
    theme = get_theme("brutal")
    deck = build_deck(
        "Тариф для жёлтой карусели\n\n"
        + "Брутальная тема держит фон жёлтым, а текст чёрным, поэтому её узнают с первого кадра. "
        + "Акцент оставляем для номера и последней кнопки. " * 4
    )
    paths = render_deck(deck, tmp_path, theme="brutal")
    with Image.open(paths[0]) as image:
        corner = image.convert("RGB").getpixel((8, 8))
    assert corner == theme.bg


def test_watermark_only_on_last_card(deck, tmp_path):
    paths = render_deck(deck, tmp_path, theme="minimal", handle="@carouselbot")
    with_watermark = render_deck(
        deck, tmp_path / "plain", theme="minimal", handle="@carouselbot", with_watermark=False
    )
    for index, (a, b) in enumerate(zip(paths, with_watermark, strict=True), start=1):
        same = a.read_bytes() == b.read_bytes()
        if index == len(paths):
            assert not same, "на последней карточке должна быть подпись"
        else:
            assert same, f"карточка {index} не должна отличаться"


def test_cover_uses_theme_background(tmp_path):
    theme = get_theme("dark")
    deck = build_deck(
        "Тёмная карусель про ночной режим\n\n"
        + "Ночью белый экран бьёт по глазам, поэтому тёмный шаблон читают охотнее. "
        + "Контраст держим на акценте, а основной текст оставляем спокойным. " * 4
    )
    paths = render_deck(deck, tmp_path, theme="dark")
    with Image.open(paths[0]) as image:
        corner = image.getpixel((12, 12))
    assert corner == theme.bg


def test_long_word_does_not_overflow(tmp_path):
    deck = build_deck(
        "Проверка переносов в вёрстке\n\n"
        "Сверхдлинноесловобезпробеловкотороенужноправильноперенестиинарисовать "
        "внутри карточки, чтобы оно не вылезло за поля и не сломало макет. " * 4
    )
    paths = render_deck(deck, tmp_path, theme="minimal")
    for path in paths:
        with Image.open(path) as image:
            assert image.size == CARD_SIZE
        assert path.stat().st_size > 15_000


def test_notes_template_uses_handwritten_title():
    renderer = CardRenderer(get_theme("notes"), handle="@bot")
    slide = Slide("cover", "Заметки на полях", "Короткое пояснение", (), 1, 5)
    image = renderer.cover(slide)
    assert image.size == CARD_SIZE


def test_closing_card_without_watermark_renders(tmp_path):
    renderer = CardRenderer(get_theme("minimal"), handle="@bot")
    slide = Slide("closing", "", "", (), 5, 5)
    image = renderer.closing(slide, "Сохрани", None)
    assert image.size == CARD_SIZE


def test_watermark_label_is_readable():
    expected = "@carouselbot · карусели за 10 секунд"
    assert watermark_label("carouselbot") == expected
    assert watermark_label("@carouselbot") == expected


def test_deck_of_seven_cards_fits_footer(sample_text):
    deck = build_deck(sample_text * 2, max_cards=7)
    assert 5 <= len(deck) <= 7
    renderer = CardRenderer(get_theme("minimal"), handle="@bot")
    paths = renderer.render_deck(deck, __import__("pathlib").Path("/tmp") / "cards7")
    assert len(paths) == len(deck)


def _luminance(rgb: tuple[int, int, int]) -> float:
    channels = []
    for value in rgb:
        c = value / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


@pytest.mark.parametrize("theme", list(THEMES))
def test_muted_body_text_passes_wcag_aa(theme):
    t = get_theme(theme)
    darker, lighter = sorted((_luminance(t.bg), _luminance(t.muted)))
    contrast = (lighter + 0.05) / (darker + 0.05)
    assert contrast >= 4.5, f"{theme}: muted text contrast {contrast:.2f} < 4.5"
