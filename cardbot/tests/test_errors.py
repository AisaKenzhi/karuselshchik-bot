"""R10.3: ошибки как иерархия — каждое исключение даёт ровно одно сообщение."""

from __future__ import annotations

import pytest

from cardbot.circle.render import VideoNoteError, VideoTooLong
from cardbot.circle.transcribe import TranscriberUnavailable
from cardbot.errors import USER_FALLBACK, CardBotError, user_message_for
from cardbot.limits import Overloaded
from cardbot.ocr import OcrError
from cardbot.restore import RestoreError
from cardbot.service import BlockedTheme
from cardbot.sources import BlockedAddress, SourceError
from cardbot.textsplit import TextTooShort

ALL_ERRORS = [
    Overloaded,
    OcrError,
    RestoreError,
    SourceError,
    BlockedAddress,
    TextTooShort,
    BlockedTheme,
    TranscriberUnavailable,
    VideoNoteError,
    VideoTooLong,
]


@pytest.mark.parametrize("cls", ALL_ERRORS)
def test_every_error_is_cardbot_error(cls):
    assert issubclass(cls, CardBotError)


def make(cls):
    if cls is TextTooShort:
        return cls(10, 2000)
    if cls is VideoTooLong:
        return cls(90.0, 59.0)
    return cls("технические детали для лога")


@pytest.mark.parametrize("cls", ALL_ERRORS)
def test_exactly_one_user_message(cls):
    """Приёмка: каждое исключение даёт ровно одно сообщение пользователю."""
    exc = make(cls)
    msg = user_message_for(exc)
    assert isinstance(msg, str) and msg.strip(), f"{cls.__name__} без сообщения"
    # одно сообщение = одна строка текста без технических деталей
    assert "технические детали" not in msg
    assert msg == exc.user_text


def test_log_line_has_details():
    exc = OcrError("tesseract exited 1")
    assert "tesseract exited 1" in exc.log_line()
    assert "OcrError" in exc.log_line()


def test_unknown_error_gets_fallback():
    assert user_message_for(RuntimeError("boom")) == USER_FALLBACK


def test_backward_compatible_bases():
    """Старые except ValueError/RuntimeError площадки продолжают работать."""
    assert isinstance(TextTooShort(10, 2000), ValueError)
    assert isinstance(OcrError("x"), RuntimeError)
    assert isinstance(VideoNoteError("x"), RuntimeError)
    assert isinstance(VideoTooLong(90.0, 59.0), VideoNoteError)
    assert isinstance(BlockedAddress("x"), SourceError)


def test_user_text_override():
    exc = SourceError("detail", user_text="особый текст")
    assert user_message_for(exc) == "особый текст"
