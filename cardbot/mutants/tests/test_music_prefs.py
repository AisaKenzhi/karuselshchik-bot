"""R5.3: выбор режима звука хранится в prefs."""

import pytest

from cardbot.prefs import Prefs


def test_default_off(tmp_path):
    assert Prefs(tmp_path / "p.db").music(1) == "off"


def test_set_modes(tmp_path):
    prefs = Prefs(tmp_path / "p.db")
    for mode in ("on", "mute", "off"):
        prefs.set_music(1, mode)
        assert prefs.music(1) == mode


def test_unknown_rejected(tmp_path):
    with pytest.raises(ValueError):
        Prefs(tmp_path / "p.db").set_music(1, "rock-ballads-only")
