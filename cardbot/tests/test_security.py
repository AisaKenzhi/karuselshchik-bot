"""Безопасность: SSRF на редиректах, лимиты загрузок и токен вне логов."""

from __future__ import annotations

import asyncio
import io
import logging
from types import SimpleNamespace

import pytest

from cardbot import sources
from cardbot.logging_setup import RedactToken, redact, setup_logging
from cardbot.sources import BlockedAddress, SourceError, fetch_article

TOKEN = "123456789" + ":AAHfake_token_for_tests_only_000000"


class FakeResponse:
    def __init__(self, status=200, headers=None, body=b"<html><body>" + b"x" * 400 + b"</body></html>", charset="utf-8"):
        self.status = status
        self.headers = headers or {"Content-Type": "text/html"}
        self.charset = charset
        self.content = SimpleNamespace(read=self._read)
        self._body = body

    async def _read(self, size):
        return self._body[:size]

    def release(self):
        pass


class FakeSession:
    def __init__(self, routes):
        self.routes = routes
        self.requests: list[str] = []

    async def get(self, url, allow_redirects=True):
        self.requests.append(url)
        response = self.routes.get(url)
        if response is None:
            raise AssertionError(f"неожиданный запрос: {url}")
        return response

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


def _patch(monkeypatch, session, blocked=()):
    async def ensure_public(host):
        if host in blocked:
            raise BlockedAddress(f"адрес {host} запрещён")

    monkeypatch.setattr(sources, "_ensure_public", ensure_public)
    monkeypatch.setattr(sources.aiohttp, "ClientSession", lambda **kw: session)
    return session


def test_redirect_to_private_host_is_blocked(monkeypatch):
    session = FakeSession(
        {
            "https://example.com/a": FakeResponse(302, {"Location": "http://127.0.0.1/secret"}),
        }
    )
    _patch(monkeypatch, session, blocked={"127.0.0.1"})
    with pytest.raises(BlockedAddress):
        asyncio.run(fetch_article("https://example.com/a"))
    assert "http://127.0.0.1/secret" not in session.requests


def test_redirect_loop_is_capped(monkeypatch):
    routes = {
        f"https://example.com/{i}": FakeResponse(302, {"Location": f"https://example.com/{i + 1}"})
        for i in range(10)
    }
    session = FakeSession(routes)
    _patch(monkeypatch, session)
    with pytest.raises(SourceError, match="перенаправлений"):
        asyncio.run(fetch_article("https://example.com/0"))
    assert len(session.requests) == sources.MAX_REDIRECTS + 1


def test_scheme_downgrade_is_rejected(monkeypatch):
    session = FakeSession(
        {"https://example.com/a": FakeResponse(302, {"Location": "file:///etc/passwd"})}
    )
    _patch(monkeypatch, session)
    with pytest.raises(SourceError):
        asyncio.run(fetch_article("https://example.com/a"))


def test_token_is_redacted_before_it_reaches_a_handler():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.addFilter(RedactToken())
    logger = logging.getLogger("cardbot.test.redact")
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    try:
        logger.info("GET https://api.telegram.org/bot%s/getMe", TOKEN)
    finally:
        logger.removeHandler(handler)
    printed = stream.getvalue()
    assert TOKEN not in printed
    assert "<bot-token>" in printed


def test_redact_keeps_ordinary_text():
    assert redact("обычная строка без секрета") == "обычная строка без секрета"


def test_oversized_media_is_rejected_before_download(tmp_path):
    from cardbot.bot import _oversized
    from cardbot.config import Settings

    settings = Settings(data_dir=tmp_path / "d", bot_username="carouselbot", max_upload_mb=5)
    limit = 5 * 1024 * 1024
    assert _oversized(SimpleNamespace(file_size=limit + 1), settings)
    assert not _oversized(SimpleNamespace(file_size=limit), settings)
    assert not _oversized(SimpleNamespace(file_size=None), settings)
    assert not _oversized(SimpleNamespace(), settings)


def test_max_upload_env_is_parsed(monkeypatch, tmp_path):
    from cardbot.config import Settings

    monkeypatch.setenv("MAX_UPLOAD_MB", "3")
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "d"))
    assert Settings.from_env().max_upload_mb == 3
    monkeypatch.setenv("MAX_UPLOAD_MB", "0")
    with pytest.raises(ValueError, match="MAX_UPLOAD_MB"):
        Settings.from_env()


def test_setup_logging_installs_the_filter():
    setup_logging("WARNING")
    filters = logging.getLogger().handlers[0].filters
    assert any(isinstance(item, RedactToken) for item in filters)
