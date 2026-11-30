from __future__ import annotations

import pytest

from cardbot.textsplit import (
    MAX_CARDS,
    MIN_CARDS,
    TextTooShort,
    build_deck,
    deck_from_dict,
    deck_to_dict,
    make_title,
    split_sentences,
)


def test_medium_text_gives_five_to_seven_cards(sample_text):
    deck = build_deck(sample_text)
    assert MIN_CARDS <= len(deck) <= MAX_CARDS
    assert deck.slides[0].kind == "cover"
    assert deck.slides[-1].kind == "closing"
    assert all(s.kind == "point" for s in deck.slides[1:-1])


def test_card_indexes_are_sequential_and_total_matches(sample_text):
    deck = build_deck(sample_text)
    indexes = [slide.index for slide in deck.slides]
    assert indexes == list(range(1, len(deck) + 1))
    assert {slide.total for slide in deck.slides} == {len(deck)}


def test_cover_title_comes_from_first_sentence(sample_text):
    deck = build_deck(sample_text)
    assert deck.slides[0].title == "Почему твои посты не читают до конца"


def test_point_title_is_not_repeated_in_body(sample_text):
    deck = build_deck(sample_text)
    for slide in deck.slides:
        if slide.kind != "point" or not slide.title:
            continue
        assert slide.body.startswith(slide.title) is False
        assert slide.title not in slide.body


def test_all_source_sentences_survive_split(sample_text):
    deck = build_deck(sample_text)
    rendered = " ".join(
        " ".join((slide.title, slide.body, *slide.bullets)) for slide in deck.slides
    )
    for sentence in split_sentences(sample_text)[1:]:
        head = sentence[:38].rstrip(".,!?…")
        assert head in rendered, head


def test_short_text_becomes_single_card_not_rejected():
    deck = build_deck("Короткая заметка. Всего два предложения.", min_chars=180)
    assert len(deck.slides) == 1
    assert deck.slides[0].kind == "point"


def test_too_short_text_is_rejected():
    with pytest.raises(TextTooShort) as info:
        build_deck("Слишком коротко.", min_chars=180)
    assert info.value.length < 40


def test_text_without_sentence_breaks_is_rejected():
    with pytest.raises(TextTooShort):
        build_deck("а" * 300, min_chars=180)


def test_long_single_sentence_is_split_without_crashing():
    sentence = ", ".join(["очень длинная мысль про карусели и текст"] * 20) + "."
    deck = build_deck(sentence * 3, min_chars=180)
    assert len(deck) >= 3
    for slide in deck.slides:
        assert len(slide.body) < 1200


def test_bullets_used_for_three_short_sentences():
    long_sentence = (
        "Главное правило карусели в том, что один слайд несёт ровно одну мысль, "
        "потому что внимание читателя заканчивается на второй строке и возвращается "
        "только если следующая карточка обещает конкретную пользу немедленно."
    )
    text = (
        "Как делать карусели\n\n"
        f"{long_sentence} "
        "Первый слайд — крючок. Второй — боль. Третий — решение."
    )
    deck = build_deck(text, min_chars=100)
    assert any(slide.bullets for slide in deck.slides)
    bullets = next(slide.bullets for slide in deck.slides if slide.bullets)
    assert all(not item.endswith(".") for item in bullets)


def test_deck_roundtrip_through_dict(sample_text):
    deck = build_deck(sample_text)
    restored = deck_from_dict(deck_to_dict(deck))
    assert restored == deck


def test_make_title_shortens_long_first_sentence():
    sentence = (
        "Очень длинное вступление про карусели, которое никак не влезает в заголовок "
        "и должно быть аккуратно обрезано по границе слова"
    )
    title, rest = make_title([sentence])
    assert len(title) <= 78
    assert title.endswith("…") is False
    assert rest and rest[0] == sentence


def test_urls_are_shortened_to_hosts():
    deck = build_deck(
        "Заголовок заметки\n\n"
        "Ссылка https://example.com/very/long/path?utm_source=telegram остаётся в тексте. "
        + "Дальше идёт обычный текст про то, как устроена карусель. " * 3,
        min_chars=100,
    )
    joined = " ".join(slide.body for slide in deck.slides)
    assert "utm_source" not in joined


def test_emoji_and_quotes_do_not_break_split(sample_text):
    deck = build_deck("🔥 " + sample_text.replace("«", '"').replace("»", '"'))
    assert MIN_CARDS <= len(deck) <= MAX_CARDS


def test_title_is_the_strongest_line_not_the_first():
    text = (
        "Сегодня я хочу рассказать про то, как мы всей командой переделывали "
        "оформление каруселей почти два месяца подряд. "
        "Почему твои карусели не дочитывают? "
        "Первая причина — первый слайд обещает не то, что даёт второй. "
        "Вторая причина — финал без призыва к действию."
    )
    deck = build_deck(text)
    assert deck.title == "Почему твои карусели не дочитывают?"
    assert any("два месяца подряд" in s.body for s in deck.slides)


def test_emoji_stay_on_cards():
    text = (
        "🔥 Карусель без эмодзи 🚀\n\n"
        "Первый слайд должен давать причину остаться 💡, иначе второй уже не увидят.\n"
        "Второй слайд продолжает мысль, а не начинает новую.\n"
        "Третий слайд закрывает крючок и ведёт к финалу."
    )
    deck = build_deck(text)
    everything = " ".join(
        " ".join([s.title, s.body, *s.bullets]) for s in deck.slides
    )
    # R2.2: эмодзи больше не вырезаются — их рисует цветной шрифт Noto Color Emoji.
    assert "🔥" in everything and "🚀" in everything and "💡" in everything
    assert "Карусель без эмодзи" in deck.title


def test_long_text_stays_within_card_limit_and_keeps_content():
    sentence = "Один слайд — одна мысль, иначе читатель закрывает карусель на втором кадре. "
    text = sentence * 40
    deck = build_deck(text)
    assert 5 <= len(deck) <= MAX_CARDS
    assert all(len(slide.body) > 0 or slide.bullets for slide in deck.slides[1:-1])
