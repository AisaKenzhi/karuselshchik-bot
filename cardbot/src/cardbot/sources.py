"""Источники текста для карусели: ссылка на статью и голосовое сообщение.

Ссылки разбираются без новых зависимостей: aiohttp уже стоит вместе с aiogram,
а извлечение статьи — небольшой HTMLParser вместо readability, чтобы поведение
было предсказуемым и проверялось на сохранённых фикстурах.
"""

from __future__ import annotations

import asyncio
import hashlib
import io
import ipaddress
import re
import socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

import aiohttp
from PIL import Image

from .errors import CardBotError

URL_RE = re.compile(r"https?://[^\s<>\"'«»]+")
MIN_ARTICLE_CHARS = 300
MAX_PAGE_BYTES = 2_000_000
MAX_COVER_BYTES = 5_000_000
COVER_STORE_PX = 1600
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


TELEGRAM_POST_RE = re.compile(
    r"^https?://(?:t\.me|telegram\.me)/([A-Za-z0-9_]{3,})/(\d+)(?:[/?#].*)?$"
)
MIN_POST_CHARS = 40


class SourceError(CardBotError, RuntimeError):
    user_text = "Не удалось забрать текст по ссылке."
    """Ссылку или аудио не удалось превратить в текст."""


class BlockedAddress(SourceError):
    user_text = "Этот адрес недоступен для импорта."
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


class _PostText(HTMLParser):
    """Текст поста Telegram: блок с классом tgme_widget_message_text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._depth = 0
        self._parts: list[str] = []
        self._done = False

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if self._done:
            return
        if tag == "div":
            classes = dict(attrs).get("class") or ""
            if self._depth:
                self._depth += 1
            elif "tgme_widget_message_text" in classes:
                self._depth = 1
            return
        if self._depth and tag == "br":
            self._parts.append("\n")
        elif self._depth and tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self._done or not self._depth:
            return
        if tag.lower() == "div":
            self._depth -= 1
            if self._depth == 0:
                self._done = True
        elif tag.lower() in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._depth and not self._done:
            self._parts.append(data)

    @property
    def text(self) -> str:
        return _clean(self._parts)


def extract_post_text(markup: str) -> str:
    """Текст поста из HTML-виджета t.me/...?embed=1."""
    parser = _PostText()
    parser.feed(markup)
    parser.close()
    text = parser.text
    if len(text) < MIN_POST_CHARS:
        raise SourceError(
            "В посте нет текста — возможно, канал закрытый или это только фото. "
            "Скопируй текст заметки вручную."
        )
    return text


SRT_TIME_RE = re.compile(
    r"^\s*\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}\s*-->\s*\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}"
)
SRT_INDEX_RE = re.compile(r"^\s*\d+\s*$")
TAG_RE = re.compile(r"<[^>]{1,40}>|\[[^\]]{1,40}\]|\{\\[^}]{1,40}\}")
SUBTITLE_SUFFIXES = frozenset({".srt", ".vtt", ".txt", ".md"})


def is_subtitle_file(filename: str) -> bool:
    return Path(filename or "").suffix.lower() in SUBTITLE_SUFFIXES


def parse_subtitles(raw: str) -> str:
    """Текст из .srt/.vtt/.txt: без номеров, таймкодов, тегов и повторов."""
    source = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines: list[str] = []
    for index, raw_line in enumerate(source):
        line = raw_line.strip()
        if not line or line.upper() == "WEBVTT":
            continue
        if SRT_TIME_RE.match(line):
            continue
        if SRT_INDEX_RE.match(line) and _next_line_is_time(source, index):
            continue
        line = TAG_RE.sub("", line)
        line = _clean(line)
        if not line or (lines and lines[-1].casefold() == line.casefold()):
            continue
        lines.append(line)
    return "\n".join(lines)


def _next_line_is_time(source: list[str], index: int) -> bool:
    for following in source[index + 1 :]:
        following = following.strip()
        if following:
            return bool(SRT_TIME_RE.match(following))
    return False


async def _fetch_html(
    url: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_bytes: int = MAX_PAGE_BYTES,
) -> str:
    """Скачивает страницу, проверяя адрес на каждом хопе редиректа."""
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

    return body.decode(charset, "ignore")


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
    markup = await _fetch_html(url, timeout=timeout, max_bytes=max_bytes)
    return extract_article_text(markup)


class _MetaParser(HTMLParser):
    """Ищет og:image, затем twitter:image — как браузер при шаринге."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.og: str | None = None
        self.twitter: str | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() != "meta":
            return
        props = {str(key).lower(): value or "" for key, value in attrs}
        name = (props.get("property") or props.get("name") or "").strip().lower()
        content = props.get("content", "").strip()
        if not content:
            return
        if name == "og:image" and self.og is None:
            self.og = content
        elif name in {"twitter:image", "twitter:image:src"} and self.twitter is None:
            self.twitter = content


def extract_og_image(markup: str, base_url: str = "") -> str | None:
    """Абсолютный адрес картинки для обложки или None."""
    parser = _MetaParser()
    try:
        parser.feed(markup or "")
        parser.close()
    except Exception:  # noqa: BLE001 - битый HTML не должен ломать карусель
        return None
    link = parser.og or parser.twitter
    if not link:
        return None
    if base_url:
        link = urljoin(base_url, link)
    parsed = urlparse(link)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return None
    return link


def _is_image(data: bytes) -> bool:
    try:
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    except Exception:  # noqa: BLE001 - любой сбой Pillow = не картинка
        return False
    return True


async def _download_image(url: str, *, timeout: float = DEFAULT_TIMEOUT) -> bytes | None:
    """Картинка по адресу: только image/*, до 5 МБ, публичный адрес."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return None
    try:
        await _ensure_public(parsed.hostname)
    except SourceError:
        return None
    client_timeout = aiohttp.ClientTimeout(total=timeout)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; cardbot/0.1; +cover)"}
    try:
        async with aiohttp.ClientSession(timeout=client_timeout, headers=headers) as session:
            response = await _follow(session, url)
            try:
                if response.status >= 400:
                    return None
                content_type = response.headers.get("Content-Type", "").lower()
                if not content_type.startswith("image/"):
                    return None
                length = response.content_length
                if length is not None and length > MAX_COVER_BYTES:
                    return None
                data = await response.content.read(MAX_COVER_BYTES + 1)
            finally:
                response.release()
    except (aiohttp.ClientError, TimeoutError):
        return None
    if not data or len(data) > MAX_COVER_BYTES or not _is_image(data):
        return None
    return data


async def fetch_cover(url: str, *, timeout: float = DEFAULT_TIMEOUT) -> bytes | None:
    """Обложка статьи из og:image; любая проблема — None, карусель соберётся без неё."""
    try:
        markup = await _fetch_html(url, timeout=timeout)
    except SourceError:
        return None
    link = extract_og_image(markup, url)
    if not link:
        return None
    return await _download_image(link, timeout=timeout)


def save_cover(directory: Path | str, data: bytes) -> Path:
    """Перекодирует обложку в JPEG до 1600 px и кладёт в каталог под её хешем."""
    try:
        with Image.open(io.BytesIO(data)) as raw:
            photo = raw.convert("RGB")
    except Exception as exc:  # noqa: BLE001 - сюда попадают битые байты
        raise SourceError("Обложка — не картинка.") from exc
    photo.thumbnail((COVER_STORE_PX, COVER_STORE_PX), Image.LANCZOS)
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"{hashlib.sha256(data).hexdigest()[:16]}.jpg"
    photo.save(path, "JPEG", quality=88, optimize=True)
    return path


def is_telegram_post(url: str) -> bool:
    return bool(TELEGRAM_POST_RE.match(url or ""))


def telegram_embed_url(url: str) -> str:
    match = TELEGRAM_POST_RE.match(url or "")
    if not match:
        raise SourceError("Это не ссылка на пост Telegram.")
    return f"https://t.me/{match.group(1)}/{match.group(2)}?embed=1&mode=tme"


async def fetch_post(
    url: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_bytes: int = MAX_PAGE_BYTES,
) -> str:
    """Текст публичного поста Telegram через веб-виджет поста."""
    markup = await _fetch_html(
        telegram_embed_url(url), timeout=timeout, max_bytes=max_bytes
    )
    return extract_post_text(markup)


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
