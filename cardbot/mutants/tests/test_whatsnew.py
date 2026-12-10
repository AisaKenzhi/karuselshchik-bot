"""R11.6: строка новшеств показывается один раз на версию."""

from cardbot.whatsnew import VERSION, SeenNews, news_line


def test_news_line_nonempty():
    line = news_line()
    assert "Новое" in line and len(line) > 30


def test_seen_once_per_version(tmp_path):
    seen = SeenNews(tmp_path / "n.db")
    assert seen.fresh(1, VERSION)
    seen.mark(1, VERSION)
    assert not seen.fresh(1, VERSION)
    # другая версия — снова показываем
    assert seen.fresh(1, "0.6.0")
    # другой пользователь — тоже
    assert seen.fresh(2, VERSION)
