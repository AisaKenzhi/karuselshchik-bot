from __future__ import annotations

import pytest

from cardbot.config import Settings
from cardbot.service import App, build_carousel, cleanup
from cardbot.textsplit import TextTooShort


@pytest.fixture
def settings(tmp_path) -> Settings:
    settings = Settings(data_dir=tmp_path / "data", bot_username="carouselbot")
    settings.ensure_dirs()
    return settings


def test_app_builds_quota_and_library(settings):
    app = App.from_settings(settings)
    assert app.handle == "@carouselbot"
    assert app.quota.peek(1).limit == settings.free_daily_limit
    assert app.library.count(1) == 0


def test_build_carousel_end_to_end(sample_text, tmp_path):
    result = build_carousel(
        sample_text, out_dir=tmp_path, theme="dark", handle="@carouselbot"
    )
    assert 5 <= len(result.paths) <= 7
    assert len(result.paths) == len(result.deck)
    assert all(path.exists() and path.suffix == ".png" for path in result.paths)
    assert result.watermark == "@carouselbot · карусели за 10 секунд"


def test_build_carousel_pro_without_watermark(sample_text, tmp_path):
    result = build_carousel(
        sample_text,
        out_dir=tmp_path,
        theme="minimal",
        handle="@carouselbot",
        with_watermark=False,
    )
    assert result.watermark is None


def test_build_carousel_square_and_story_sizes(sample_text, tmp_path):
    from PIL import Image

    for name, size in (("square", (1080, 1080)), ("story", (1080, 1920))):
        result = build_carousel(
            sample_text,
            out_dir=tmp_path / name,
            theme="neon",
            with_watermark=False,
            size=size,
        )
        assert result.paths
        with Image.open(result.paths[0]) as card:
            assert card.size == size


def test_short_text_raises_for_service(tmp_path):
    with pytest.raises(TextTooShort):
        build_carousel("Слишком коротко.", out_dir=tmp_path, min_chars=180)


def test_work_dir_is_cleaned_between_runs(tmp_path):
    app = App.from_settings(Settings(data_dir=tmp_path / "d"))
    work = app.work_dir(7, "cards")
    (work / "leftover.png").write_bytes(b"x")
    again = app.work_dir(7, "cards")
    assert again == work
    assert list(again.iterdir()) == []
    cleanup(work)
    assert not work.exists()
