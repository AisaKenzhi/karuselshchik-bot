"""Локализация: каталог полный, выбор языка запоминается, меню переводится."""

from __future__ import annotations

from pathlib import Path

import pytest

from cardbot.bot import lang_keyboard, menu_keyboard
from cardbot.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGES,
    STRINGS,
    Languages,
    detect,
    normalize,
    t,
)


def test_every_key_exists_in_every_language():
    for key, variants in STRINGS.items():
        assert set(variants) == set(LANGUAGES), key
        for lang, text in variants.items():
            assert text.strip(), f"{key}/{lang} пустой"


def test_placeholders_match_across_languages():
    import re

    for key, variants in STRINGS.items():
        expected = None
        for text in variants.values():
            found = set(re.findall(r"{(\w+)}", text))
            if expected is None:
                expected = found
            assert found == expected, f"{key}: разные подстановки в языках"


def test_detect_and_normalize():
    assert detect("en-US") == "en"
    assert detect("pl") == "pl"
    assert detect("de") == DEFAULT_LANGUAGE
    assert detect(None) == DEFAULT_LANGUAGE
    assert normalize("EN_us") == "en"


def test_language_choice_is_stored_and_forgotten(tmp_path):
    store = Languages(tmp_path / "db.sqlite3")
    assert store.get(7) is None
    assert store.set(7, "pl") == "pl"
    assert store.get(7) == "pl"
    assert store.counts() == {"pl": 1}
    assert store.set(7, "xx") == DEFAULT_LANGUAGE
    store.forget(7)
    assert store.get(7) is None


def test_menu_and_lang_keyboards_follow_language(tmp_path):
    from cardbot.config import Settings
    from cardbot.service import App

    app = App.from_settings(
        Settings(data_dir=tmp_path / "d", bot_username="carouselbot")
    )
    english = [b.text for row in menu_keyboard(app, lang="en").inline_keyboard for b in row]
    assert "📸 Carousel from text" in english
    polish = [b.text for row in lang_keyboard("pl").inline_keyboard for b in row]
    assert polish == ["Русский", "English", "✅ Polski"]


@pytest.mark.parametrize("lang", list(LANGUAGES))
def test_core_strings_are_translated(lang):
    for key in ("start.body", "help.body", "refusal", "theme.prompt"):
        assert t(lang, key, themes=8, bot="bot", limit=5, chars=10)


def test_raw_literals_ratchet():
    """R10.12: литералы вне каталога не растут. Порог уменьшается по мере миграции."""
    import subprocess
    import sys as _sys

    out = subprocess.run(
        [_sys.executable, "scripts/i18n_scan.py"],
        capture_output=True, text=True, cwd=Path(__file__).parent.parent,
    ).stdout
    total = int(out.strip().rsplit(":", 1)[1])
    assert total == 0, f"литералов вне каталога: {total} — все строки в каталоге"
