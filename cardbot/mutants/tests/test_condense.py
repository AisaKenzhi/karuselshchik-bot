from __future__ import annotations

from cardbot.textsplit import build_deck, condense_sentences


def test_fillers_are_removed_and_sentence_capitalised():
    out = condense_sentences(
        ["В общем, кофе бодрит.", "Кстати говоря, зерно лучше молоть дома."]
    )

    assert out == ["Кофе бодрит.", "Зерно лучше молоть дома."]


def test_duplicates_are_dropped_case_insensitively():
    out = condense_sentences(["Кофе бодрит.", "кофе бодрит!", "Чай успокаивает."])

    assert out == ["Кофе бодрит.", "Чай успокаивает."]


def test_numbers_and_facts_survive():
    out = condense_sentences(["Ну, 37 % людей пьют 3 чашки."])

    assert out == ["37 % людей пьют 3 чашки."]


def test_deck_builds_without_fillers():
    raw = (
        "В общем, кофе бодрит лучше чая. "
        "Кстати, зерно стоит молоть прямо перед варкой. "
        "На самом деле 37 % людей пьют растворимый. "
        "Честно говоря, свежее зерно меняет вкус. "
        "По сути, рецепт простой: вода, зерно, время."
    )
    deck = build_deck(raw, min_chars=100)

    text = deck.title + " " + " ".join(slide.body for slide in deck.slides)
    assert "в общем" not in text.lower()
    assert "на самом деле" not in text.lower()
    assert "37 %" in text
    assert deck.title
