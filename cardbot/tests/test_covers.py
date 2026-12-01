"""R2.11: обложка из og:image статьи, фон финальной… обложки и фолбэк на цвет."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from cardbot import sources
from cardbot.cards.render import render_deck
from cardbot.service import build_carousel
from cardbot.sources import (
    MAX_COVER_BYTES,
    SourceError,
    extract_og_image,
    fetch_cover,
    save_cover,
)
from cardbot.textsplit import build_deck

COVER_PAGE = """<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>Статья с обложкой</title>
    <meta property="og:image" content="/media/cover.jpg">
    <meta property="og:image:width" content="1200">
  </head>
  <body><article><p>Статья с картинкой для обложки.</p></article></body>
</html>
"""
TEXT = (
    "Почему твои карусели не дочитывают до конца\n\n"
    "Первая причина — первый слайд не даёт повода остаться, и читатель уходит. "
    "Вторая причина в том, что текст на карточках слишком длинный. "
    "Третья причина — нет финального призыва, и человек просто закрывает ленту."
)


def _image_bytes(color=(40, 90, 160), size=(900, 600), fmt="PNG") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, fmt)
    return buffer.getvalue()


def test_og_image_from_fixture_page_is_made_absolute():
    markup = COVER_PAGE
    assert extract_og_image(markup, "https://example.com/post") == (
        "https://example.com/media/cover.jpg"
    )


def test_twitter_image_is_a_fallback():
    markup = '<meta name="twitter:image" content="https://cdn.example.com/a.png">'
    assert extract_og_image(markup) == "https://cdn.example.com/a.png"


def test_page_without_cover_gives_nothing():
    assert extract_og_image("<html><head><title>Без картинки</title></head></html>") is None
    assert extract_og_image('<meta property="og:image" content="javascript:alert(1)">') is None


def test_fetch_cover_swallows_page_errors(monkeypatch):
    async def fail(*args, **kwargs):
        raise SourceError("сайт недоступен")

    monkeypatch.setattr(sources, "_fetch_html", fail)
    assert asyncio_run(fetch_cover("https://example.com/post")) is None


def asyncio_run(coro):
    import asyncio

    return asyncio.run(coro)


def test_fetch_cover_returns_the_downloaded_image(monkeypatch):
    markup = COVER_PAGE
    seen: list[str] = []

    async def page(url, **kwargs):
        return markup

    async def picture(url, **kwargs):
        seen.append(url)
        return _image_bytes()

    monkeypatch.setattr(sources, "_fetch_html", page)
    monkeypatch.setattr(sources, "_download_image", picture)
    data = asyncio_run(fetch_cover("https://example.com/post"))
    assert data == _image_bytes()
    assert seen == ["https://example.com/media/cover.jpg"]


def test_fetch_cover_is_none_when_the_page_has_no_og_image(monkeypatch):
    async def page(url, **kwargs):
        return "<html><body><p>Без метатегов.</p></body></html>"

    monkeypatch.setattr(sources, "_fetch_html", page)
    assert asyncio_run(fetch_cover("https://example.com/post")) is None


class _FakeBody:
    def __init__(self, data: bytes) -> None:
        self.data = data

    async def read(self, limit: int) -> bytes:
        return self.data[:limit]


class _FakeResponse:
    def __init__(self, data: bytes, ctype: str = "image/jpeg", status: int = 200, length=None):
        self.status = status
        self.headers = {"Content-Type": ctype}
        self.content = _FakeBody(data)
        self.content_length = len(data) if length is None else length
        self.released = False

    def release(self) -> None:
        self.released = True


def _fake_download(monkeypatch, response: _FakeResponse) -> None:
    async def public(host):
        return None

    async def follow(session, url, **kwargs):
        return response

    monkeypatch.setattr(sources, "_ensure_public", public)
    monkeypatch.setattr(sources, "_follow", follow)


async def _download(data, **kwargs):
    return await sources._download_image("https://example.com/a.jpg", **kwargs)


def test_download_image_rejects_non_image_content_type(monkeypatch):
    _fake_download(monkeypatch, _FakeResponse(b"<html></html>", "text/html"))
    assert asyncio_run(_download(b"")) is None


def test_download_image_rejects_a_query_with_a_too_big_length(monkeypatch):
    _fake_download(monkeypatch, _FakeResponse(_image_bytes(), length=MAX_COVER_BYTES + 1))
    assert asyncio_run(_download(b"")) is None


def test_download_image_rejects_bigger_than_the_cap(monkeypatch):
    _fake_download(monkeypatch, _FakeResponse(b"x" * (MAX_COVER_BYTES + 10)))
    assert asyncio_run(_download(b"")) is None


def test_download_image_rejects_bytes_that_are_not_a_picture(monkeypatch):
    _fake_download(monkeypatch, _FakeResponse(b"image/jpeg but not really"))
    assert asyncio_run(_download(b"")) is None


def test_download_image_returns_a_real_picture(monkeypatch):
    data = _image_bytes()
    _fake_download(monkeypatch, _FakeResponse(data))
    assert asyncio_run(_download(b"")) == data
    assert MAX_COVER_BYTES == 5_000_000


def test_save_cover_reencodes_and_caps_the_size(tmp_path):
    path = save_cover(tmp_path / "covers", _image_bytes(size=(4000, 3000)))
    assert path.suffix == ".jpg" and path.is_file()
    with Image.open(path) as photo:
        assert max(photo.size) <= 1600


def test_save_cover_rejects_broken_bytes(tmp_path):
    with pytest.raises(SourceError):
        save_cover(tmp_path / "covers", b"definitely not an image")


def test_cover_replaces_only_the_first_card(tmp_path):
    deck = build_deck(TEXT)
    cover = tmp_path / "cover.jpg"
    cover.write_bytes(_image_bytes())
    plain = render_deck(deck, tmp_path / "plain", theme="minimal")
    with_cover = render_deck(
        deck, tmp_path / "photo", theme="minimal", background=cover
    )
    assert plain[0].read_bytes() != with_cover[0].read_bytes()
    for left, right in zip(plain[1:], with_cover[1:], strict=True):
        assert left.read_bytes() == right.read_bytes()


def test_cover_text_is_light_on_the_photo(tmp_path):
    deck = build_deck(TEXT)
    cover = tmp_path / "cover.jpg"
    cover.write_bytes(_image_bytes(color=(200, 200, 200)))
    paths = render_deck(deck, tmp_path / "photo", theme="minimal", background=cover)
    with Image.open(paths[0]) as card:
        pixels = card.convert("RGB")
        white = 0
        for y in range(300, 800, 7):
            for x in range(60, 1000, 7):
                r, g, b = pixels.getpixel((x, y))
                if r > 235 and g > 235 and b > 235:
                    white += 1
    assert white > 50, "светлого текста поверх фото не видно"


def test_broken_cover_falls_back_to_the_plain_background(tmp_path):
    deck = build_deck(TEXT)
    broken = tmp_path / "broken.jpg"
    broken.write_bytes(b"not an image")
    plain = render_deck(deck, tmp_path / "plain", theme="minimal")
    fallback = render_deck(deck, tmp_path / "fallback", theme="minimal", background=broken)
    assert plain[0].read_bytes() == fallback[0].read_bytes()


def test_build_carousel_counts_the_cover_in_the_cache(tmp_path):
    cover = tmp_path / "cover.jpg"
    cover.write_bytes(_image_bytes())
    plain = build_carousel(TEXT, out_dir=tmp_path / "a", theme="minimal")
    photo = build_carousel(TEXT, out_dir=tmp_path / "b", theme="minimal", background=cover)
    assert plain.paths[0].read_bytes() != photo.paths[0].read_bytes()
