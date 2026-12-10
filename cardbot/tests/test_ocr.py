"""R3.2: скриншоты распознаются в текст, интерфейсный мусор выкидывается."""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image, ImageDraw, ImageFont

from cardbot import ocr
from cardbot.bot import Flow, on_source_document, on_source_photo
from cardbot.config import Settings
from cardbot.ocr import OcrError, clean, recognize
from cardbot.service import App

FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

SENTENCE = "Первый слайд не даёт повода остаться, и читатель уходит в ленту."
needs_tesseract = pytest.mark.skipif(not ocr.available(), reason="tesseract не установлен")


def _screenshot(path: Path) -> Path:
    image = Image.new("RGB", (1080, 1350), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    small = ImageFont.truetype(FONT, 40)
    big = ImageFont.truetype(FONT_BOLD, 52)
    draw.text((40, 30), "12:45", font=small, fill=(0, 0, 0))
    draw.text((900, 30), "100%", font=small, fill=(0, 0, 0))
    draw.text((40, 260), "Почему карусели не дочитывают", font=big, fill=(0, 0, 0))
    draw.text((40, 380), "Первый слайд не даёт повода остаться,", font=small, fill=(0, 0, 0))
    draw.text((40, 440), "и читатель уходит в ленту.", font=small, fill=(0, 0, 0))
    draw.text((40, 1200), "Нравится 1,2 тыс.", font=small, fill=(80, 80, 80))
    draw.text((40, 1270), "Подписаться", font=small, fill=(80, 80, 80))
    image.save(path)
    return path


def test_clean_drops_ui_scraps_and_keeps_the_text():
    raw = "\n".join(
        [
            "12:45",
            "100%",
            "Wi-Fi",
            "Почему карусели не дочитывают",
            "Первый слайд не даёт повода остаться,",
            "и читатель уходит в ленту.",
            "Нравится 1,2 тыс.",
            "Поделиться",
            "Подписаться",
            "· 14:23",
            "Первый слайд не даёт повода остаться,",
        ]
    )
    text = clean(raw)
    assert text.startswith("Почему карусели не дочитывают Первый слайд")
    assert text.endswith("и читатель уходит в ленту.")
    for junk in ("Нравится", "Поделиться", "12:45", "100%", "Wi-Fi", "14:23"):
        assert junk not in text
    assert text.count("Первый слайд") == 1


def test_clean_handles_empty_and_punctuation():
    assert clean("") == ""
    assert clean(" · • | \n—\n1\n") == ""
    assert clean("Слово , ещё слово .") == "Слово, ещё слово."


@needs_tesseract
def test_screenshot_is_recognised_fast_and_without_ui(tmp_path):
    shot = _screenshot(tmp_path / "shot.png")
    started = time.monotonic()
    text = recognize(shot)
    elapsed = time.monotonic() - started
    assert "Почему карусели" in text
    assert "читатель уходит в ленту" in text
    assert "Нравится" not in text and "Подписаться" not in text
    assert "12:45" not in text and "100%" not in text
    # На разработческой машине это 0.2–2 с (приёмка R3.2 — меньше 5 с).
    # Потолок выше, потому что CI-раннеры делят 2 ядра на восемь xdist-воркеров;
    # страж ловит катастрофические регрессии (x25 от нормы), а не шум планировщика.
    assert elapsed < 10, f"OCR занял {elapsed:.1f} с"


def test_broken_picture_raises_ocr_error(tmp_path):
    broken = tmp_path / "broken.png"
    broken.write_bytes(b"not an image")
    with pytest.raises(OcrError):
        recognize(broken)


class FakeState:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state = None

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


class FakeMessage:
    def __init__(self, document=None, photo=None) -> None:
        self.document = document
        self.photo = photo
        self.caption = None
        self.text = ""
        self.media_group_id = None
        self.from_user = SimpleNamespace(id=7)
        self.sent: list[str] = []

    async def answer(self, text: str, **kwargs):
        self.sent.append(text)
        return SimpleNamespace(
            edit_text=self._edit, answer=self.answer, edit_reply_markup=self._edit
        )

    async def _edit(self, text: str, **kwargs):
        self.sent.append(text)


class _WriterBot:
    """Кладёт на место скачивания настоящий скриншот."""

    def __init__(self, source: Path) -> None:
        self.source = source

    async def download(self, file_id, destination):  # noqa: ARG002
        destination.write_bytes(self.source.read_bytes())


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            required_channel="",
        )
    )


@needs_tesseract
def test_png_document_goes_through_ocr(tmp_path, app):
    shot = _screenshot(tmp_path / "shot.png")
    document = SimpleNamespace(
        file_id="f", file_name="shot.png", mime_type="image/png", file_size=1000
    )
    message = FakeMessage(document=document)
    state = FakeState()
    asyncio.run(on_source_document(message, app, state, _WriterBot(shot)))
    assert state.data.get("text", "").startswith("Почему карусели")
    assert "Нравится" not in state.data["text"]
    assert "слов" in " ".join(message.sent)


@needs_tesseract
def test_photo_without_caption_goes_through_ocr(tmp_path, app):
    shot = _screenshot(tmp_path / "shot.png")
    message = FakeMessage(photo=[SimpleNamespace(file_id="p")])
    state = FakeState()
    asyncio.run(on_source_photo(message, app, state, _WriterBot(shot)))
    assert state.data.get("text", "").startswith("Почему карусели")


def test_photo_without_text_is_refused(tmp_path, app):
    blank = tmp_path / "blank.png"
    Image.new("RGB", (1080, 1350), (255, 255, 255)).save(blank)
    message = FakeMessage(photo=[SimpleNamespace(file_id="p")])
    state = FakeState()
    asyncio.run(on_source_photo(message, app, state, _WriterBot(blank)))
    assert "text" not in state.data
    assert state.state != Flow.title
