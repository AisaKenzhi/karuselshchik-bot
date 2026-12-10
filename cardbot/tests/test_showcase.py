"""R4.8: витрина — согласие автора, отдельное хранение, модерация."""

from __future__ import annotations

from cardbot.moderation import Moderation
from cardbot.showcase import Showcase


def test_add_and_latest(tmp_path):
    sc = Showcase(tmp_path / "s.db")
    sc.add(1, 100, "Первая", "minimal", ["a", "b"])
    sc.add(2, 101, "Вторая", "dark", ["c"])
    items = sc.latest(5)
    assert len(items) == 2
    # свежие первыми
    assert items[0].item_id == 2
    assert items[0].file_ids == ("c",)


def test_author_can_update_entry(tmp_path):
    """Повторная публикация той же карусели обновляет, а не плодит дубли."""
    sc = Showcase(tmp_path / "s.db")
    sc.add(1, 100, "Т", "minimal", ["a"])
    sc.add(1, 100, "Т", "minimal", ["a", "b"])
    assert sc.count() == 1
    assert sc.latest(1)[0].file_ids == ("a", "b")


def test_remove(tmp_path):
    sc = Showcase(tmp_path / "s.db")
    sc.add(1, 100, "Т", "minimal", ["a"])
    assert sc.remove(1)
    assert not sc.contains(1)
    assert not sc.remove(1)


def test_hidden_items_filtered_in_listing(tmp_path):
    """Модерация (R7.7): скрытая карусель не показывается в витрине."""
    sc = Showcase(tmp_path / "s.db")
    mod = Moderation(tmp_path / "m.db")
    sc.add(1, 100, "Хорошая", "minimal", ["a"])
    sc.add(2, 101, "Плохая", "dark", ["b"])
    mod.hide_item(2, by_admin=1)
    visible = [it for it in sc.latest(5) if not mod.is_hidden(it.item_id)]
    assert len(visible) == 1
    assert visible[0].item_id == 1


def test_title_truncated(tmp_path):
    sc = Showcase(tmp_path / "s.db")
    sc.add(1, 100, "x" * 200, "minimal", ["a"])
    assert len(sc.latest(1)[0].title) == 120


def test_storage_independent_of_library(tmp_path):
    """Витрина — копия file_ids: ретенция библиотеки её не задевает."""
    sc = Showcase(tmp_path / "s.db")
    sc.add(1, 100, "Т", "minimal", ["fid1", "fid2"])
    # библиотечной записи может уже не быть — витрина отдаёт свою копию
    assert sc.latest(1)[0].file_ids == ("fid1", "fid2")
