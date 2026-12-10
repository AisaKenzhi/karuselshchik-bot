"""R2.10: акцентный цвет с проверкой контраста и логотип на финальной карточке."""

from __future__ import annotations

import asyncio
import io
import sqlite3
from types import SimpleNamespace

from PIL import Image, ImageDraw

from cardbot.bot import (
    Flow,
    brand_keyboard,
    brand_text,
    menu_keyboard,
    on_brand_color,
    on_brand_logo,
    on_brand_logo_file,
)
from cardbot.brand import (
    MIN_CONTRAST,
    BrandStore,
    brand_theme,
    contrast_ratio,
    parse_color,
    readable_on,
    usable_themes,
)
from cardbot.cards.render import render_deck
from cardbot.cards.themes import get_theme
from cardbot.config import Settings
from cardbot.migrations import SCHEMA_VERSION, current, upgrade
from cardbot.service import App, build_carousel
from cardbot.textsplit import build_deck

TEXT = (
    "Почему твои карусели не дочитывают до конца\n\n"
    "Первая причина — первый слайд не даёт повода остаться, и читатель уходит. "
    "Вторая причина в том, что текст на карточках слишком длинный. "
    "Третья причина — нет финального призыва, и человек просто закрывает ленту."
)

GREEN = "#1A7F37"  # читается на светлых фонах, тонет на тёмных
RED = "#FF0000"  # на белом контраст 4.0 — ниже порога


class FakeState:
    def __init__(self) -> None:
        self.state = None
        self.cleared = False

    async def set_state(self, state) -> None:
        self.state = state

    async def clear(self) -> None:
        self.cleared = True


class FakeMessage:
    def __init__(self, text: str = "") -> None:
        self.text = text
        self.texts: list[str] = []
        self.from_user = SimpleNamespace(id=7)
        self.document = None
        self.photo = []
        self.bot = self

    async def answer(self, text: str, **kwargs) -> None:
        self.texts.append(text)

    async def download(self, file_id, destination=None) -> None:
        destination.write(self.file_bytes)


class FakeCallback:
    def __init__(self) -> None:
        self.data = ""
        self.from_user = SimpleNamespace(id=7)
        self.message = FakeMessage()
        self.answers: list[str] = []

    async def answer(self, text: str = "", **kwargs) -> None:
        self.answers.append(text)


def _png(color=(255, 255, 255, 255), size=(64, 64)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGBA", size, color).save(buffer, "PNG")
    return buffer.getvalue()


def _store(tmp_path) -> BrandStore:
    return BrandStore(tmp_path / "db.sqlite3", tmp_path / "brand")


def _app(tmp_path) -> App:
    settings = Settings(data_dir=tmp_path / "data", bot_username="carouselbot")
    settings.ensure_dirs()
    return App.from_settings(settings)


# --- цвет -------------------------------------------------------------------


def test_parse_color_accepts_hex_with_and_without_hash():
    assert parse_color("#FF4A2E") == (255, 74, 46)
    assert parse_color("ff4a2e") == (255, 74, 46)
    assert parse_color("  #000000 ") == (0, 0, 0)


def test_parse_color_rejects_junk():
    for value in ("", "красный", "#FFF", "#GGGGGG", "ff4a2e11"):
        assert parse_color(value) is None


def test_contrast_is_twenty_one_between_black_and_white():
    ratio = contrast_ratio((0, 0, 0), (255, 255, 255))
    assert round(ratio, 1) == 21.0


def test_readable_on_uses_the_wcag_threshold():
    assert readable_on(parse_color(GREEN), (255, 255, 255)) is True
    assert readable_on(parse_color(RED), (255, 255, 255)) is False
    assert MIN_CONTRAST == 4.5


def test_usable_themes_lists_only_readable_backgrounds():
    themes = usable_themes(parse_color(GREEN))
    assert "minimal" in themes
    assert "dark" not in themes


def test_brand_theme_replaces_accent_only_where_it_reads():
    minimal = get_theme("minimal")
    dark = get_theme("dark")
    green = parse_color(GREEN)
    assert brand_theme(minimal, green).accent == green
    assert brand_theme(dark, green).accent == dark.accent
    assert brand_theme(minimal, None).accent == minimal.accent
    assert brand_theme(minimal, parse_color(RED)).accent == minimal.accent


# --- хранилище --------------------------------------------------------------


def test_store_keeps_accent_per_user(tmp_path):
    store = _store(tmp_path)
    assert store.accent(7) is None
    assert store.set_accent(7, "1a7f37") == (26, 127, 55)
    assert store.accent_text(7) == "#1A7F37"
    assert store.accent(8) is None
    store.clear_accent(7)
    assert store.accent(7) is None


def test_store_rejects_invalid_accent(tmp_path):
    store = _store(tmp_path)
    assert store.set_accent(7, "синий") is None
    assert store.accent(7) is None


def test_store_saves_logo_and_limits_its_size(tmp_path):
    store = _store(tmp_path)
    path = store.save_logo(7, _png(size=(2000, 1000)))
    assert path.is_file() and path.suffix == ".png"
    with Image.open(path) as mark:
        assert max(mark.size) <= 512
    assert store.logo(7) == path
    store.forget(7)
    assert store.logo(7) is None


def test_store_rejects_non_image_bytes(tmp_path):
    store = _store(tmp_path)
    try:
        store.save_logo(7, b"not a png at all")
    except ValueError:
        pass
    else:  # pragma: no cover - защита от регрессии
        raise AssertionError("битые байты приняты за картинку")
    assert store.logo(7) is None


def test_migration_six_creates_brand_table(tmp_path):
    database = tmp_path / "db.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute("PRAGMA user_version = 5")
    assert upgrade(database) == SCHEMA_VERSION
    assert current(database) == SCHEMA_VERSION
    with sqlite3.connect(database) as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='brand'"
        ).fetchone()
    assert row == ("brand",)


# --- карточки ---------------------------------------------------------------


def _painted_logo(tmp_path, size=(400, 400)):
    path = tmp_path / "logo.png"
    image = Image.new("RGBA", size, (255, 0, 0, 255))
    ImageDraw.Draw(image).rectangle([0, 0, size[0] // 2, size[1] // 2], fill=(255, 0, 0, 255))
    image.save(path, "PNG")
    return path


def _render(tmp_path, logo=None, name="cards"):
    deck = build_deck(TEXT)
    return render_deck(
        deck, tmp_path / name, theme="minimal", handle="@carouselbot", logo=logo
    )


def test_logo_appears_on_the_last_card_and_nowhere_else(tmp_path):
    logo = _painted_logo(tmp_path)
    plain = _render(tmp_path, name="plain")
    branded = _render(tmp_path, logo=logo, name="branded")
    assert plain[0].read_bytes() == branded[0].read_bytes()
    assert plain[-1].read_bytes() != branded[-1].read_bytes()


def test_logo_is_capped_at_twelve_percent_of_width(tmp_path):
    logo = _painted_logo(tmp_path)
    paths = _render(tmp_path, logo=logo, name="sized")
    with Image.open(paths[-1]) as card:
        pixels = card.convert("RGB")
        width, height = pixels.size
        red = [
            (x, y)
            for y in range(height)
            for x in range(width)
            if pixels.getpixel((x, y))[0] > 240
            and pixels.getpixel((x, y))[1] < 10
            and pixels.getpixel((x, y))[2] < 10
        ]
    assert red, "логотип не найден на финальной карточке"
    span = max(x for x, _ in red) - min(x for x, _ in red) + 1
    assert span <= width * 0.12 + 2
    assert max(x for x, _ in red) <= width
    assert max(y for _, y in red) <= height


def test_accent_changes_cards_only_where_readable(tmp_path):
    deck = build_deck(TEXT)
    plain = render_deck(deck, tmp_path / "plain", theme="minimal", with_watermark=False)
    green = render_deck(
        deck, tmp_path / "green", theme="minimal", with_watermark=False,
        accent=(26, 127, 55),
    )
    dark_green = render_deck(
        deck, tmp_path / "dark", theme="dark", with_watermark=False,
        accent=(26, 127, 55),
    )
    dark_plain = render_deck(deck, tmp_path / "darkplain", theme="dark", with_watermark=False)
    assert plain[0].read_bytes() != green[0].read_bytes()
    assert dark_plain[0].read_bytes() == dark_green[0].read_bytes()


def test_build_carousel_bakes_accent_and_logo_into_the_cache(tmp_path):
    logo = _painted_logo(tmp_path)
    plain = build_carousel(TEXT, out_dir=tmp_path / "a", theme="minimal")
    tuned = build_carousel(
        TEXT, out_dir=tmp_path / "b", theme="minimal",
        accent=GREEN, logo=logo,
    )
    assert plain.paths[0].read_bytes() != tuned.paths[0].read_bytes()
    assert plain.paths[-1].read_bytes() != tuned.paths[-1].read_bytes()


# --- бот --------------------------------------------------------------------


def test_menu_has_brand_button():
    callbacks = [
        button.callback_data
        for row in menu_keyboard(object()).inline_keyboard
        for button in row
        if button.callback_data
    ]
    assert "menu:brand" in callbacks


def test_brand_keyboard_has_color_logo_clear():
    callbacks = [
        button.callback_data
        for row in brand_keyboard().inline_keyboard
        for button in row
        if button.callback_data
    ]
    assert callbacks == ["brand:accent", "brand:logo", "menu:kits", "brand:clear", "menu:home"]


def test_brand_text_shows_current_setup(tmp_path):
    app = _app(tmp_path)
    assert "родной цвет" in brand_text(app, 7)
    app.brand.set_accent(7, GREEN)
    text = brand_text(app, 7)
    assert GREEN in text and "шаблонов" in text


def test_color_input_saves_readable_accent(tmp_path):
    app = _app(tmp_path)
    state = FakeState()
    message = FakeMessage(text=" #1a7f37 ")
    asyncio.run(on_brand_color(message, app, state))
    assert app.brand.accent_text(7) == "#1A7F37"
    assert state.cleared is True
    assert "шаблонов" in message.texts[-1]


def test_color_input_rejects_junk_and_unreadable_colors(tmp_path):
    app = _app(tmp_path)
    state = FakeState()
    message = FakeMessage(text="красный")
    asyncio.run(on_brand_color(message, app, state))
    assert app.brand.accent(7) is None
    assert "HEX" in message.texts[-1]

    message = FakeMessage(text="#888888")
    asyncio.run(on_brand_color(message, app, state))
    assert app.brand.accent_text(7) == "#888888"
    assert "шаблонов" in message.texts[-1]


def test_logo_upload_and_flow_states(tmp_path):
    app = _app(tmp_path)
    state = FakeState()
    callback = FakeCallback()
    asyncio.run(on_brand_logo(callback, state, object()))
    assert state.state == Flow.brand_logo
    assert "PNG" in callback.message.texts[-1]

    message = FakeMessage()
    message.file_bytes = _png(color=(10, 20, 30, 255))
    message.document = SimpleNamespace(file_id="x", file_name="logo.png", mime_type="image/png", file_size=1000)
    asyncio.run(on_brand_logo_file(message, app, state))
    assert app.brand.logo(7) is not None
    assert state.cleared is True


def test_logo_upload_rejects_a_pdf(tmp_path):
    app = _app(tmp_path)
    state = FakeState()
    message = FakeMessage()
    message.document = SimpleNamespace(file_id="x", file_name="doc.pdf", mime_type="application/pdf", file_size=1000)
    asyncio.run(on_brand_logo_file(message, app, state))
    assert app.brand.logo(7) is None
    assert "картинка" in message.texts[-1]
