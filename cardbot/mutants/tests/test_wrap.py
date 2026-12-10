"""Переносы: ни висячих предлогов, ни одинокого слова в последней строке."""

from __future__ import annotations

import pytest

from cardbot.cards.text import SMALL_WORDS, wrap
from cardbot.fonts import font

CASES = [
    "Три вещи, которые я понял за месяц без соцсетей и о которых молчат все вокруг",
    "Мы говорим о том, как в маленьком городе открыть кофейню и не сгореть за год",
    "Это не про силу воли, а про то, чем вы заполняете освободившееся время",
    "Книга о том, почему мы откладываем важное на потом и как с этим быть",
    "Смотрите: цена выросла на 12 % за квартал, а спрос упал на треть при этом",
    "Иногда достаточно одного вечера без ленты, чтобы понять, что вам на самом деле нужно",
    "Гипердлинноесловобезпробеловкотороеникакнемажетсяневлезетвстрокуцеликом",
    "Он пришёл, посмотрел и сказал: «Нет времени объяснять, просто сделай это сейчас»",
    "Что делать, если в понедельник у вас уже нет сил, а дел на неделю вперёд",
    "Короткий текст с предлогом в конце строки и точкой.",
]

WIDTHS = [520, 640, 760]


def _max_width(fnt) -> float:
    return 700.0


@pytest.mark.parametrize("text", CASES)
@pytest.mark.parametrize("size", [32, 40, 46])
def test_no_line_ends_with_a_service_word(text, size):
    fnt = font("inter", size)
    for line in wrap(text, fnt, _max_width(fnt)):
        words = line.split()
        if not words:
            continue
        assert words[-1].strip(".,!?;:—–-«»\"'()").lower() not in SMALL_WORDS, line


@pytest.mark.parametrize("text", [case for case in CASES if " " in case])
def test_last_line_has_at_least_two_words(text):
    fnt = font("inter", 40)
    lines = [line for line in wrap(text, fnt, _max_width(fnt)) if line.strip()]
    assert len(lines[-1].split()) >= 2


@pytest.mark.parametrize("text", CASES)
@pytest.mark.parametrize("width", WIDTHS)
def test_lines_fit_the_column(text, width):
    fnt = font("inter", 36)
    for line in wrap(text, fnt, width):
        assert fnt.getlength(line) <= width + 0.5, line


def test_golden_lines_for_short_paragraph():
    fnt = font("inter", 40)
    lines = wrap("Мы говорим о том, как в маленьком городе открыть кофейню", fnt, 620)
    assert lines
    assert " ".join(lines) == "Мы говорим о том, как в маленьком городе открыть кофейню"


def test_single_word_stays_single():
    fnt = font("inter", 40)
    assert wrap("Слово", fnt, 620) == ["Слово"]


def test_empty_paragraph_keeps_blank_line():
    fnt = font("inter", 40)
    assert wrap("Абзац\n\nЕщё", fnt, 620) == ["Абзац", "", "Ещё"]
