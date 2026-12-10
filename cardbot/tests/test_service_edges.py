"""Сервисный слой: PDF, сегменты длинного видео и ленивая сборка зависимостей."""

from __future__ import annotations

import os
from dataclasses import replace

import pytest
from PIL import Image

from cardbot.circle.subs import Word
from cardbot.circle.transcribe import CachedTranscriber
from cardbot.config import Settings
from cardbot.service import (
    App,
    build_circle_segments,
    carousel_pdf,
    purge_work,
)


def _app(tmp_path) -> App:
    return App.from_settings(Settings(data_dir=tmp_path / "d", bot_username="carouselbot"))


def test_carousel_pdf_puts_every_card_on_a_page(tmp_path):
    paths = []
    for index, color in enumerate(("red", "blue"), start=1):
        path = tmp_path / f"{index}.png"
        Image.new("RGB", (80, 120), color).save(path)
        paths.append(path)

    pdf = carousel_pdf(tuple(paths), tmp_path / "out" / "deck.pdf")

    payload = pdf.read_bytes()
    assert payload.startswith(b"%PDF")
    assert b"/Count 2" in payload
    assert len(payload) > 500


def test_carousel_pdf_rejects_an_empty_deck(tmp_path):
    with pytest.raises(ValueError, match="нечего сохранять"):
        carousel_pdf(tuple(), tmp_path / "empty.pdf")


class _Transcriber:
    def __init__(self, words) -> None:
        self._words = words

    def words(self, path):
        return self._words


def test_circle_segments_share_one_transcription_and_use_local_time(tmp_path, monkeypatch):
    import cardbot.circle.render as render_module

    source = tmp_path / "source.mp4"
    source.write_bytes(b"video")
    words = [
        Word("первый", 0.2, 0.8),
        Word("второй", 2.2, 2.8),
        Word("третий", 3.1, 3.8),
    ]
    transcriber = _Transcriber(words)
    renders = []

    def fake_render(passed_source, out_path, cues, **kwargs):
        renders.append((passed_source, out_path, tuple(cues), kwargs))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(b"mp4")

    monkeypatch.setattr(render_module, "build_video_note", fake_render)

    results = build_circle_segments(
        source,
        [(0.0, 2.0), (2.0, 2.0)],
        out_dir=tmp_path / "out",
        transcriber=transcriber,
        frame="neon",
    )

    assert len(results) == 2
    assert results[0].transcript == "первый"
    assert results[1].transcript == "второй третий"
    assert results[1].cues[0].start == pytest.approx(0.2)
    assert [kwargs["offset"] for *_, kwargs in renders] == [0.0, 2.0]
    assert [kwargs["length"] for *_, kwargs in renders] == [2.0, 2.0]
    assert all(result.path.exists() for result in results)


def test_purge_work_ignores_broken_symlinks(tmp_path):
    root = tmp_path / "work"
    root.mkdir()
    broken = root / "broken-link"
    os.symlink(tmp_path / "missing-target", broken)

    assert purge_work(root, ttl_hours=0) == []
    assert broken.is_symlink()


def test_reward_inviter_loses_the_mark_bonus_race_without_reward(tmp_path, monkeypatch):
    app = _app(tmp_path)
    owner, friend = 7, 101
    for invitee in (friend, 102, 103):
        code = app.referrals.ensure_code(owner, 7).code
        assert app.referrals.activate(code, invitee) is not None
    monkeypatch.setattr(app.library, "count", lambda user_id: 1)
    monkeypatch.setattr(app.referrals, "mark_bonus", lambda owner_id, invites: False)

    assert app.reward_inviter(friend) is None
    assert app.quota.plan(owner) == "free"


def test_lazy_brand_store_is_created_once(tmp_path):
    app = _app(tmp_path)
    app.brand_store = None

    first = app.brand

    assert app.brand is first
    assert first.db_path == app.settings.db_path


def test_make_transcriber_uses_auto_language_and_caches_engine(tmp_path, monkeypatch):
    import cardbot.service as service

    app = _app(tmp_path)
    app.settings = replace(app.settings, whisper_language="auto", whisper_device="cpu")
    app.transcriber = None
    inner = object()
    calls = []

    def fake_get_transcriber(model, cache_dir, *, language, device):
        calls.append((model, cache_dir, language, device))
        return inner

    monkeypatch.setattr(service, "get_transcriber", fake_get_transcriber)

    transcriber = app.make_transcriber()

    assert isinstance(transcriber, CachedTranscriber)
    assert app.make_transcriber() is transcriber
    assert calls == [("small", app.settings.data_dir / "models", None, "cpu")]


def test_media_info_delegates_to_video_probe(tmp_path, monkeypatch):
    import cardbot.service as service

    app = _app(tmp_path)
    video = tmp_path / "video.mp4"
    monkeypatch.setattr(service, "probe", lambda path: {"path": path.name, "duration": 4.0})

    assert app.media_info(video) == {"path": "video.mp4", "duration": 4.0}
