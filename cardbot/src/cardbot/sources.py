"""Источники текста для карусели: ссылка на статью и голосовое сообщение.

Ссылки разбираются без новых зависимостей: aiohttp уже стоит вместе с aiogram,
а извлечение статьи — небольшой HTMLParser вместо readability, чтобы поведение
было предсказуемым и проверялось на сохранённых фикстурах.
"""

from __future__ import annotations

import asyncio
import ipaddress
import re
import socket
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import aiohttp

URL_RE = re.compile(r"https?://[^\s<>\"'«»]+")
MIN_ARTICLE_CHARS = 300
MAX_PAGE_BYTES = 2_000_000
DEFAULT_TIMEOUT = 15.0
MAX_REDIRECTS = 3
REDIRECT_CODES = frozenset({301, 302, 303, 307, 308})

SKIP_TAGS = frozenset(
    {
        "script",
        "style",
        "noscript",
        "svg",
        "nav",
        "header",
        "footer",
        "aside",
        "form",
        "button",
        "iframe",
        "template",
        "figure",
    }
)
CONTAINER_TAGS = frozenset({"article", "main"})
WRAPPER_TAGS = frozenset({"div", "section", "article", "main"})
BLOCK_TAGS = frozenset(
    {
        "p",
        "div",
        "br",
        "li",
        "ul",
        "ol",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "blockquote",
        "section",
        "tr",
        "td",
        "table",
    }
)


class SourceError(RuntimeError):
    """Ссылку или аудио не удалось превратить в текст."""


class BlockedAddress(SourceError):
    """Адрес ведёт внутрь сети — такие запросы не делаем."""


def find_url(text: str) -> str | None:
    """Первая ссылка в сообщении, без хвостовой пунктуации."""
    match = URL_RE.search(text or "")
    if not match:
        return None
    return match.group(0).rstrip(".,;:!?)]}»")


class _Extractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip = 0
        self._root: list[str] = []
        self._stack: list[tuple[str, list[str]]] = []
        self.blocks: list[tuple[str, str]] = []

    def _buffer(self) -> list[str]:
        return self._stack[-1][1] if self._stack else self._root

    def _push(self, chunk: str) -> None:
        buffer = self._buffer()
        if not chunk:
            return
        if chunk != "\n" and not chunk.isspace():
            if buffer and not buffer[-1][-1:].isspace():
                buffer.append(" ")
        buffer.append(chunk)

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self._skip += 1
            return
        if self._skip:
            return
        if tag in WRAPPER_TAGS:
            self._stack.append((tag, []))
        if tag in BLOCK_TAGS or tag in WRAPPER_TAGS:
            self._push("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag not in BLOCK_TAGS and tag not in WRAPPER_TAGS:
            return
        if tag in WRAPPER_TAGS and self._stack and self._stack[-1][0] == tag:
            _, buffer = self._stack.pop()
            text = _clean(buffer)
            self.blocks.append((tag, text))
            if self._stack:
                self._push(text)
        self._push("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._push(data)


def _clean(parts: list[str]) -> str:
    raw = "".join(parts)
    lines = [re.sub(r"\s+", " ", line).strip() for line in raw.split("\n")]
    return "\n".join(line for line in lines if line)


def extract_article_text(markup: str) -> str:
    """Основной текст: article/main, иначе самый плотный блок страницы.

    Меню, баннеры и подвалы живут в коротких обёртках рядом с контентом, поэтому
    блок с наибольшей долей собственного текста отсекает их без списков классов.
    """
    parser = _Extractor()
    parser.feed(markup)
    parser.close()

    semantic = [text for tag, text in parser.blocks if tag in CONTAINER_TAGS]
    for text in sorted(semantic, key=len, reverse=True):
        if len(text) >= MIN_ARTICLE_CHARS:
            return text

    candidates = [text for _, text in parser.blocks if len(text) >= MIN_ARTICLE_CHARS]
    if candidates:
        return max(candidates, key=len)

    root = _clean(parser._root)
    if len(root) >= MIN_ARTICLE_CHARS:
        return root

    raise SourceError(
        "На странице почти нет текста — похоже, контент грузится скриптами. "
        "Скопируй текст заметки вручную."
    )


async def _ensure_public(host: str | None) -> None:
    if not host:
        raise SourceError("В ссылке нет адреса сайта.")
    if host.lower() in {"localhost", "localhost.localdomain"}:
        raise BlockedAddress("Локальные адреса не читаю.")
    loop = asyncio.get_running_loop()
    try:
        infos = await loop.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise SourceError(f"Сайт {host} не найден.") from exc
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            raise BlockedAddress("Ссылка ведёт во внутреннюю сеть — так нельзя.")


async def fetch_article(
    url: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_bytes: int = MAX_PAGE_BYTES,
) -> str:
    """Скачивает страницу и возвращает её основной текст.

    Каждый хоп редиректа проверяется заново: иначе публичный адрес мог бы увести
    запрос на 127.0.0.1 или 169.254.169.254 (метаданные облака).
    """
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise SourceError("Поддерживаются только ссылки http и https.")
    await _ensure_public(parsed.hostname)

    client_timeout = aiohttp.ClientTimeout(total=timeout)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; cardbot/0.1; +article reader)"}
    try:
        async with aiohttp.ClientSession(timeout=client_timeout, headers=headers) as session:
            response = await _follow(session, url)
            try:
                if response.status >= 400:
                    raise SourceError(f"Страница ответила кодом {response.status}.")
                content_type = response.headers.get("Content-Type", "").lower()
                if (
                    content_type
                    and "html" not in content_type
                    and "text" not in content_type
                ):
                    raise SourceError("По ссылке не страница с текстом.")
                body = await response.content.read(max_bytes)
                charset = response.charset or "utf-8"
            finally:
                response.release()
    except aiohttp.ClientError as exc:
        raise SourceError(f"Не смог открыть страницу: {exc.__class__.__name__}.") from exc
    except TimeoutError as exc:
        raise SourceError(f"Сайт не ответил за {timeout:.0f} с.") from exc

    return extract_article_text(body.decode(charset, "ignore"))


async def _follow(session: aiohttp.ClientSession, url: str):
    """Идёт по редиректам вручную, проверяя адрес каждого хопа."""
    current = url
    for hop in range(MAX_REDIRECTS + 1):
        parsed = urlparse(current)
        if parsed.scheme not in {"http", "https"}:
            raise SourceError("Перенаправление увело с http(s) — не читаю.")
        await _ensure_public(parsed.hostname)
        response = await session.get(current, allow_redirects=False)
        if response.status not in REDIRECT_CODES:
            return response
        location = response.headers.get("Location")
        response.release()
        if not location:
            raise SourceError("Страница перенаправила без адреса.")
        if hop >= MAX_REDIRECTS:
            raise SourceError("Слишком много перенаправлений.")
        current = urljoin(current, location)
    raise SourceError("Слишком много перенаправлений.")


def words_to_text(words) -> str:
    """Слова из транскрибации → обычный текст с заглавными в начале фраз."""
    parts = [word.text for word in words if word.text]
    if not parts:
        return ""
    text = " ".join(parts)
    for sign in (". ", "! ", "? "):
        text = re.sub(
            rf"({re.escape(sign)})([а-яa-z])",
            lambda m: m.group(1) + m.group(2).upper(),
            text,
        )
    return text[:1].upper() + text[1:]
