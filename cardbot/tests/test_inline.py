from __future__ import annotations

from datetime import UTC, datetime

from aiogram.types import InlineQueryResultArticle, InlineQueryResultCachedPhoto

from cardbot.inline import MAX_RESULTS, build_inline_results
from cardbot.library import Library


def _item(item_id: int, title: str = "Про карусели", count: int = 5):
    from cardbot.library import LibraryItem

    return LibraryItem(
        id=item_id,
        user_id=1,
        title=title,
        theme="minimal",
        file_ids=tuple(f"file-{item_id}-{i}" for i in range(count)),
        created_at="2026-11-29T10:00:00+00:00",
    )


def test_inline_always_offers_creation_entry():
    results = build_inline_results([], bot_username="carouselbot")
    assert len(results) == 1
    entry = results[0]
    assert isinstance(entry, InlineQueryResultArticle)
    assert "карусель" in entry.title.lower()
    button = entry.reply_markup.inline_keyboard[0][0]
    assert button.url == "https://t.me/carouselbot?start=carousel"


def test_saved_deck_becomes_cached_photo():
    results = build_inline_results([_item(3)], bot_username="@carouselbot")
    photo = results[1]
    assert isinstance(photo, InlineQueryResultCachedPhoto)
    assert photo.photo_file_id == "file-3-0"
    assert "5 карточек" in photo.caption
    assert "@carouselbot" in photo.caption


def test_query_filters_by_title():
    items = [_item(1, "Про дизайн"), _item(2, "Про тексты")]
    results = build_inline_results(items, bot_username="bot", query="дизайн")
    photos = [r for r in results if isinstance(r, InlineQueryResultCachedPhoto)]
    assert len(photos) == 1
    assert photos[0].photo_file_id == "file-1-0"


def test_results_are_capped():
    items = [_item(i) for i in range(1, 40)]
    results = build_inline_results(items, bot_username="bot")
    assert len(results) == MAX_RESULTS
    ids = [result.id for result in results]
    assert len(ids) == len(set(ids))


def test_item_without_files_is_skipped():
    from cardbot.library import LibraryItem

    broken = LibraryItem(9, 1, "Пустая", "minimal", (), "2026-11-29T10:00:00+00:00")
    results = build_inline_results([broken], bot_username="bot")
    assert len(results) == 1


def test_library_roundtrip(tmp_path):
    library = Library(tmp_path / "lib.sqlite3")
    item_id = library.add(
        1, "Заметка", "dark", ("a", "b"), now=datetime(2026, 11, 29, 9, tzinfo=UTC)
    )
    assert item_id == 1
    items = library.recent(1)
    assert len(items) == 1
    assert items[0].file_ids == ("a", "b")
    assert library.count(1) == 1
    assert library.recent(2) == []


def test_library_orders_newest_first(tmp_path):
    library = Library(tmp_path / "lib.sqlite3")
    for index in range(3):
        library.add(1, f"deck {index}", "minimal", (f"f{index}",))
    titles = [item.title for item in library.recent(1)]
    assert titles == ["deck 2", "deck 1", "deck 0"]


def test_text_results_cap_and_caption():
    from cardbot.inline import build_text_results

    results = build_text_results(
        [f"file-{index}" for index in range(7)],
        bot_username="bot",
        title="Про карусели",
        total=7,
    )
    assert len(results) == 5
    assert results[0].id == "text-1"
    assert results[0].photo_file_id == "file-0"
    assert "1/7" in results[0].caption
    assert "@bot" in results[0].caption
    assert "https://t.me/bot?start=" in results[0].caption
