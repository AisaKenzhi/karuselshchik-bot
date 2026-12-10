from __future__ import annotations

import asyncio
from types import SimpleNamespace

from cardbot.bot import on_source_document
from cardbot.sources import is_subtitle_file, parse_subtitles

SRT = """1
00:00:00,000 --> 00:00:02,400
<font color="#ffffff">Пять книг, после которых</font>

2
00:00:02,400 --> 00:00:05,000
хочется всё бросить и начать.

3
00:00:05,000 --> 00:00:07,000
хочется всё бросить и начать.

4
00:00:07,000 --> 00:00:09,000
[музыка]
"""

VTT = """WEBVTT

00:00:00.000 --> 00:00:01.500
Coffee tastes better

00:00:01.500 --> 00:00:03.000
with fresh beans.
"""


def test_srt_loses_timings_tags_and_repeats():
    assert parse_subtitles(SRT) == (
        "Пять книг, после которых\nхочется всё бросить и начать."
    )


def test_vtt_keeps_speech_lines():
    assert parse_subtitles(VTT) == "Coffee tastes better\nwith fresh beans."


def test_plain_text_is_left_alone():
    raw = "2026\nПервый пункт\nВторой пункт"
    assert parse_subtitles(raw) == "2026\nПервый пункт\nВторой пункт"


def test_subtitle_suffixes():
    assert is_subtitle_file("заметка.srt")
    assert is_subtitle_file("Заметка.TXT")
    assert is_subtitle_file("notes.md")
    assert not is_subtitle_file("photo.jpg")
    assert not is_subtitle_file("")


class _Status:
    def __init__(self) -> None:
        self.texts: list[str] = []

    async def edit_text(self, text: str, reply_markup=None) -> None:
        self.texts.append(text)


class _Message:
    def __init__(self, filename: str) -> None:
        self.document = SimpleNamespace(
            file_name=filename, file_size=500, file_id="doc-1"
        )
        self.from_user = SimpleNamespace(id=1, language_code="ru")
        self.answers: list[str] = []

    async def answer(self, text: str, reply_markup=None) -> _Status:
        self.answers.append(text)
        return _Status()


class _State:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state = None

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


def _app(work):
    quota = SimpleNamespace(
        peek=lambda user_id: SimpleNamespace(allowed=True, plan="free"),
        plan=lambda user_id: "free",
        consume=lambda user_id: SimpleNamespace(
            allowed=True, plan="free", used=1, limit=5, remaining=4
        ),
    )
    settings = SimpleNamespace(required_channel="", max_upload_mb=20)
    return SimpleNamespace(
        settings=settings,
        quota=quota,
        metrics=SimpleNamespace(bump_day=lambda kind: None),
        languages=None,
        work_dir=lambda user_id, kind: work,
        teams=SimpleNamespace(active_team=lambda user_id: None),
        brand=SimpleNamespace(active_kit=lambda kind, owner_id: None),
    )


def test_document_handler_turns_srt_into_text(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    message = _Message("заметка.srt")
    app = _app(work)
    state = _State()

    class _Bot:
        async def download(self, file_id, destination):
            destination.write_text(SRT, encoding="utf-8")

    asyncio.run(on_source_document(message, app, state, _Bot()))

    assert state.data["text"] == (
        "Пять книг, после которых\nхочется всё бросить и начать."
    )
    assert state.state is not None


def test_document_handler_rejects_unknown_file(tmp_path):
    message = _Message("archive.zip")
    state = _State()

    asyncio.run(on_source_document(message, _app(tmp_path), state, None))

    assert "txt" in message.answers[0]
    assert state.data == {}
