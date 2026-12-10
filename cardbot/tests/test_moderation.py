"""R7.7: модерация — жалобы, скрытие, заблокированные темы."""

from cardbot.moderation import Moderation
from cardbot.service import BlockedTheme, build_carousel


def test_report_and_queue(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    rid = mod.report(42, 1001, "спам")
    assert rid == 1
    queue = mod.pending()
    assert len(queue) == 1
    assert queue[0].item_id == 42 and queue[0].reason == "спам"


def test_resolve_once(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    rid = mod.report(42, 1001)
    assert mod.resolve(rid)
    assert not mod.pending()  # закрытая жалоба уходит из очереди
    assert not mod.resolve(rid)  # повторное закрытие — нет


def test_hide_unhide(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    mod.hide_item(7, by_admin=1)
    assert mod.is_hidden(7)
    assert not mod.is_hidden(8)
    assert mod.unhide_item(7)
    assert not mod.is_hidden(7)
    assert not mod.unhide_item(7)


def test_blocked_themes(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    mod.block_theme("dark", "нарушение")
    assert mod.is_blocked("dark")
    assert not mod.is_blocked("minimal")
    assert mod.blocked_themes() == ["dark"]
    assert mod.unblock_theme("dark")
    assert not mod.is_blocked("dark")


def test_build_carousel_refuses_blocked(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    mod.block_theme("minimal")
    try:
        build_carousel(
            "тестовый текст для карусели, достаточно длинный чтобы пройти проверки",
            out_dir=tmp_path / "out",
            theme="minimal",
            blocked_check=mod.is_blocked,
        )
        raise AssertionError("должен был отказать")
    except BlockedTheme as exc:
        assert exc.theme == "minimal"


def test_build_carousel_allows_clean_theme(tmp_path):
    mod = Moderation(tmp_path / "m.db")
    result = build_carousel(
        "тестовый текст для карусели, достаточно длинный чтобы пройти проверки минимума "
        "и собраться в пару карточек без ошибок рендера",
        out_dir=tmp_path / "out",
        theme="minimal",
        blocked_check=mod.is_blocked,
    )
    assert result.paths
