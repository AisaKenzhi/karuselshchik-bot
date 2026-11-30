from __future__ import annotations

from cardbot.factcheck import numbers_warning, numbers_without_source


def test_counts_numbers_without_link():
    text = "В 2024 году 37 % респондентов выпили 3 чашки кофе."
    assert numbers_without_source(text) == 3
    assert "без ссылки" in numbers_warning(text)


def test_link_silences_the_warning():
    text = "37 % и 3 чашки — по данным https://example.com/report"
    assert numbers_without_source(text) == 0
    assert numbers_warning(text) == ""


def test_mention_of_source_counts():
    assert numbers_without_source("12 из 40 — по данным исследования") == 0
    assert numbers_without_source("источник: опрос ВЦИОМ, 55 %") == 0


def test_two_numbers_do_not_warn():
    assert numbers_without_source("Купи 2 кг и возьми 500 г.") == 2
    assert numbers_warning("Купи 2 кг и возьми 500 г.") == ""


def test_thousands_with_space_are_one_number():
    assert numbers_without_source("Бюджет 1 200 000 рублей") == 1
