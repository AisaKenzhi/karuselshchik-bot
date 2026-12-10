"""R6.6: бренд-киты — несколько брендов у пользователя и команды."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from cardbot.brand import BrandStore


def _store(tmp_path) -> BrandStore:
    return BrandStore(tmp_path / "bot.db", tmp_path / "brand")


def _png(color=(255, 0, 0, 255), size=(32, 32)) -> bytes:
    image = Image.new("RGBA", size, color)
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def test_first_kit_inherits_legacy_brand_and_activates(tmp_path):
    store = _store(tmp_path)
    store.set_accent(7, "#FF0000")
    store.save_logo(7, _png())

    kit_id = store.create_kit("user", 7, "Основной")
    kit = store.kit(kit_id)
    assert kit.accent == "#FF0000"
    assert kit.active is True
    assert kit.logo is not None  # логотип скопирован в файл кита
    assert store.kit_logo_path(kit).is_file()


def test_active_kit_drives_legacy_resolution(tmp_path):
    store = _store(tmp_path)
    store.set_accent(7, "#FF0000")
    first = store.create_kit("user", 7, "Первый")
    second = store.create_kit("user", 7, "Второй")
    store.set_kit_accent(second, "#00FF00")

    assert store.accent_text(7) == "#FF0000"  # активен первый
    store.set_active_kit("user", 7, second)
    assert store.accent_text(7) == "#00FF00"
    store.set_active_kit("user", 7, None)
    assert store.accent_text(7) == "#FF0000"  # без активного кита — legacy-акцент
    store.delete_kit(second)
    store.delete_kit(first)
    assert store.accent_text(7) == "#FF0000"  # без китов снова legacy


def test_kit_logo_resolution(tmp_path):
    store = _store(tmp_path)
    kit_id = store.create_kit("user", 7, "Кит")
    assert store.logo(7) is None

    store.save_kit_logo(kit_id, _png())
    path = store.logo(7)
    assert path is not None and path.name.startswith("kit")
    store.clear_kit_logo(kit_id)
    assert store.logo(7) is None
    with pytest.raises(ValueError):
        store.save_kit_logo(kit_id, b"not an image")


def test_foreign_kit_cannot_be_activated(tmp_path):
    store = _store(tmp_path)
    own = store.create_kit("user", 7, "Свой")
    alien = store.create_kit("user", 8, "Чужой")
    team_kit = store.create_kit("team", 3, "Командный")

    with pytest.raises(ValueError):
        store.set_active_kit("user", 7, alien)
    with pytest.raises(ValueError):
        store.set_active_kit("user", 7, team_kit)
    store.set_active_kit("team", 3, team_kit)  # владельцу можно
    assert store.active_kit("team", 3).kit_id == team_kit
    assert store.active_kit("user", 7).kit_id == own


def test_template_and_format_validation(tmp_path):
    store = _store(tmp_path)
    kit_id = store.create_kit("user", 7, "Кит")

    store.set_kit_template(kit_id, next(iter(__import__("cardbot.cards.themes", fromlist=["THEMES"]).THEMES)))
    with pytest.raises(ValueError):
        store.set_kit_template(kit_id, "несуществующий")
    with pytest.raises(ValueError):
        store.set_kit_format(kit_id, "3:7")
    store.set_kit_format(kit_id, "square")
    kit = store.kit(kit_id)
    assert kit.fmt == "square"


def test_kit_name_validation_and_rename(tmp_path):
    store = _store(tmp_path)
    with pytest.raises(ValueError):
        store.create_kit("user", 7, "   ")
    kit_id = store.create_kit("user", 7, "  Два   слова ")
    assert store.kit(kit_id).name == "Два слова"
    store.rename_kit(kit_id, "Новое")
    assert store.kit(kit_id).name == "Новое"


def test_forget_wipes_kits_and_logos(tmp_path):
    store = _store(tmp_path)
    kit_id = store.create_kit("user", 7, "Кит")
    logo = store.save_kit_logo(kit_id, _png())
    assert logo.is_file()

    store.forget(7)
    assert store.kits("user", 7) == []
    assert not logo.is_file()
    assert store.accent_text(7) is None


def test_delete_kit_removes_logo_file(tmp_path):
    store = _store(tmp_path)
    kit_id = store.create_kit("user", 7, "Кит")
    logo = store.save_kit_logo(kit_id, _png())

    store.delete_kit(kit_id)
    assert store.kit(kit_id) is None
    assert not logo.exists()
