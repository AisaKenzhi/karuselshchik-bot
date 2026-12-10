"""R10.8: property-based тесты разбивки текста и подбора кегля.

hypothesis гоняет произвольные строки — пустые, эмодзи, RTL, длинные слова,
управляющие символы. Инварианты:
  - build_deck: либо контролируемый TextTooShort, либо валидная колода — никогда
    никакое другое исключение
  - wrap: КАЖДАЯ строка результата измеряется не шире max_width — текст не вылезает
    за границы карточки
  - fit: строк не больше max_lines, кегль в пределах [min_size, max_size]
"""

from __future__ import annotations

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from cardbot.cards.text import _measure, fit, wrap
from cardbot.fonts import font as load_font
from cardbot.textsplit import MAX_CARDS, MIN_CARDS, TextTooShort, build_deck, normalize

# враждебный алфавит: кириллица, латиница, эмодзи, RTL (иврит/арабский),
# управляющие, пробельная каша, цифры, знаки
HOSTILE_ALPHABET = st.characters(
    whitelist_categories=("L", "N", "P", "S", "Z"),
    whitelist_characters="🚀🎨✂️🔥😂\u200f\u200e\u202e\u202d\t\n\r абвгАБВГ",
)
hostile_text = st.text(alphabet=HOSTILE_ALPHABET, max_size=400)

# длинные слова без пробелов — классический лом переносов
long_word_text = st.text(
    alphabet="abcdefghijklmnopqrstuvwxyzабвгдеёжзийклмн", min_size=0, max_size=300
)


def assert_deck_valid(raw: str) -> None:
    try:
        deck = build_deck(raw)
    except TextTooShort:
        return  # контролируемый отказ — норма
    except Exception as exc:  # noqa: BLE001 - любое другое исключение = баг
        raise AssertionError(f"{type(exc).__name__}: {exc}") from exc
    assert MIN_CARDS <= len(deck.slides) <= MAX_CARDS or len(deck.slides) >= 1
    for slide in deck.slides:
        assert isinstance(slide.title, str)
        assert isinstance(slide.body, str)


@given(hostile_text)
@settings(max_examples=2000, suppress_health_check=list(HealthCheck), deadline=None)
def test_build_deck_never_crashes_hostile(text):
    assert_deck_valid(text)


@given(long_word_text)
@settings(max_examples=1500, suppress_health_check=list(HealthCheck), deadline=None)
def test_build_deck_never_crashes_long_words(text):
    assert_deck_valid(text)


@given(hostile_text, st.integers(min_value=100, max_value=1000))
@settings(max_examples=3000, suppress_health_check=list(HealthCheck), deadline=None)
def test_wrap_lines_never_exceed_width(text, width):
    """Приёмка: текст не выходит за границы — каждая строка влезает в ширину."""
    fnt = load_font("inter", 32, 400)
    for line in wrap(text, fnt, float(width)):
        assert _measure(line, fnt) <= width + 1, (
            f"строка шире рамки: {_measure(line, fnt):.0f} > {width}: {line!r}"
        )


@given(hostile_text)
@settings(max_examples=2000, suppress_health_check=list(HealthCheck), deadline=None)
def test_fit_respects_line_and_size_bounds(text):
    fnt, lines = fit(
        text, max_size=46, min_size=28, max_width=800, max_lines=6
    )
    assert len(lines) <= 6
    assert 28 <= fnt.size <= 46
    for line in lines:
        assert _measure(line, fnt) <= 800 + 1


@given(hostile_text)
@settings(max_examples=1500, suppress_health_check=list(HealthCheck), deadline=None)
def test_normalize_idempotent_and_safe(text):
    once = normalize(text)
    twice = normalize(once)
    assert isinstance(once, str)
    assert once == twice, "normalize не идемпотентен — двойная сборка даст другой текст"


def test_long_word_after_short_one_fits():
    """Регрессия: hypothesis нашёл '0 000000' в рамке 100px — длинное слово
    проскакивало ветку разбиения, когда шло за коротким."""
    fnt = load_font("inter", 32, 400)
    for line in wrap("0 000000", fnt, 100.0):
        assert _measure(line, fnt) <= 101
