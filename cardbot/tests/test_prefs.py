"""R5.2: выбор пресета субтитров хранится и честно валидируется."""

import pytest

from cardbot.prefs import Prefs


def test_default_style(tmp_path):
    assert Prefs(tmp_path / "p.db").sub_style(1) == "classic"


def test_set_and_read(tmp_path):
    prefs = Prefs(tmp_path / "p.db")
    prefs.set_sub_style(1, "big")
    assert prefs.sub_style(1) == "big"
    prefs.set_sub_style(1, "keywords")
    assert prefs.sub_style(1) == "keywords"


def test_unknown_rejected(tmp_path):
    prefs = Prefs(tmp_path / "p.db")
    with pytest.raises(ValueError):
        prefs.set_sub_style(1, "neon-ultra")


def test_isolated_per_user(tmp_path):
    prefs = Prefs(tmp_path / "p.db")
    prefs.set_sub_style(1, "top")
    assert prefs.sub_style(2) == "classic"
