from __future__ import annotations

import pytest

from cardbot.sources import (
    SourceError,
    extract_post_text,
    is_telegram_post,
    telegram_embed_url,
)

POST_HTML = """
<html><body>
<div class="tgme_widget_message" data-post="kenzhiraw/42">
  <div class="tgme_widget_message_text js-message_text" dir="auto">
    Пять книг, после которых<br/>хочется всё бросить и начать.
    <i class="emoji" style="background-image:url('x')">📚</i>
    <div class="tgme_widget_message_inline_link">не часть поста? нет, часть</div>
  </div>
  <div class="tgme_widget_message_footer">14:20</div>
</div>
<div class="tgme_widget_message" data-post="kenzhiraw/43">
  <div class="tgme_widget_message_text">Следующий пост не должен попасть в текст.</div>
</div>
</body></html>
"""


def test_extract_post_text_takes_only_the_first_post():
    text = extract_post_text(POST_HTML)

    assert "Пять книг" in text
    assert "начинать" not in text
    assert "Следующий пост" not in text
    assert "\n" in text


def test_extract_post_text_rejects_empty_post():
    with pytest.raises(SourceError):
        extract_post_text('<div class="tgme_widget_message_text"></div>')


def test_telegram_post_urls_are_recognised():
    assert is_telegram_post("https://t.me/kenzhiraw/42")
    assert is_telegram_post("http://telegram.me/kenzhiraw/42?single")
    assert not is_telegram_post("https://t.me/kenzhiraw")
    assert not is_telegram_post("https://example.com/kenzhiraw/42")


def test_embed_url_keeps_channel_and_id():
    assert telegram_embed_url("https://t.me/kenzhiraw/42?single") == (
        "https://t.me/kenzhiraw/42?embed=1&mode=tme"
    )
    with pytest.raises(SourceError):
        telegram_embed_url("https://example.com/1")
