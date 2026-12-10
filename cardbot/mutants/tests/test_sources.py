from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from cardbot.circle.subs import Word
from cardbot.sources import (
    BlockedAddress,
    SourceError,
    extract_article_text,
    fetch_article,
    find_url,
    words_to_text,
)

DATA = Path(__file__).parent / "data"


def test_find_url_plain():
    assert find_url("Смотри https://example.com/post-1 тут") == "https://example.com/post-1"


def test_find_url_strips_trailing_punctuation():
    assert find_url("Вот ссылка: https://example.com/a?b=1).") == "https://example.com/a?b=1"


def test_find_url_without_link():
    assert find_url("просто заметка без ссылок") is None


def test_extract_article_keeps_text_drops_navigation():
    markup = (DATA / "article_with_nav.html").read_text(encoding="utf-8")
    text = extract_article_text(markup)
    assert "Первая ошибка" in text
    assert "Меню" not in text and "Главная" not in text
    assert "console.log" not in text
    assert "cookie" not in text.lower()
    assert "© 2026" not in text


def test_extract_article_without_article_tag():
    markup = (DATA / "article_plain_divs.html").read_text(encoding="utf-8")
    text = extract_article_text(markup)
    assert "чужих мыслей" in text
    assert "Подписаться на рассылку" not in text


def test_extract_article_rejects_empty_page():
    with pytest.raises(SourceError):
        extract_article_text("<html><body><div>Коротко</div></body></html>")


def test_fetch_rejects_loopback():
    with pytest.raises(BlockedAddress):
        asyncio.run(fetch_article("http://127.0.0.1/admin"))


def test_fetch_rejects_localhost():
    with pytest.raises(BlockedAddress):
        asyncio.run(fetch_article("http://localhost:8080/"))


def test_fetch_rejects_other_schemes():
    with pytest.raises(SourceError):
        asyncio.run(fetch_article("file:///etc/passwd"))


def test_words_to_text_restores_sentences():
    words = (
        Word("первая", 0.0, 0.4),
        Word("мысль.", 0.4, 0.9),
        Word("вторая", 1.0, 1.4),
        Word("мысль.", 1.4, 1.9),
    )
    assert words_to_text(words) == "Первая мысль. Вторая мысль."


def test_words_to_text_empty():
    assert words_to_text(()) == ""
