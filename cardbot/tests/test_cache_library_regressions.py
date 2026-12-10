"""Регрессии, найденные при поднятии покрытия: ключ кэша и поиск карусели."""

from __future__ import annotations

from cardbot.library import Library
from cardbot.service import _cache_key


def test_cache_key_changes_with_article_background():
    base = _cache_key(
        "текст", "dark", "@bot", (1080, 1350), True, 180, 7, 40,
        logo="logo-hash", background="cover-a",
    )
    other_cover = _cache_key(
        "текст", "dark", "@bot", (1080, 1350), True, 180, 7, 40,
        logo="logo-hash", background="cover-b",
    )

    assert base != other_cover


def test_find_by_file_id_returns_exact_carousel_id(tmp_path):
    library = Library(tmp_path / "bot.db")
    first = library.add(1, "первая", "dark", ["abc", "def"])
    second = library.add(1, "вторая", "dark", ["abcdef", "ghi"])

    assert library.find_by_file_id("abc") == first
    assert library.find_by_file_id("abcdef") == second
    assert library.find_by_file_id("cde") is None, "подстрока file_id не должна считаться совпадением"
    assert library.find_by_file_id("missing") is None
