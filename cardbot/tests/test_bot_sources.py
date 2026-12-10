from __future__ import annotations

from types import SimpleNamespace

import pytest

from cardbot.bot import Flow, _accept_source_text, on_source_text, on_source_voice
from cardbot.circle.subs import Word
from cardbot.config import Settings
from cardbot.service import App

LONG_TEXT = (
    "Первая ошибка — пытаться уместить всю статью в один слайд. Читатель листает "
    "не потому, что ему мало букв, а потому что каждый следующий кадр обещает "
    "новый поворот. Вторая ошибка — разный кегль на каждой карточке, из-за него "
    "глаз теряет ритм. Третья ошибка — отсутствие причины свайпать: хорошая "
    "карусель закрывает каждый слайд крючком. Четвёртая — финал без призыва, "
    "после которого читателю нечего сделать."
)


class FakeMessage:
    def __init__(self, text: str = "", user_id: int = 7, voice=None) -> None:
        self.text = text
        self.voice = voice
        self.audio = None
        self.from_user = SimpleNamespace(id=user_id)
        self.sent: list[str] = []

    async def answer(self, text: str, **kwargs):
        self.sent.append(text)
        return SimpleNamespace(edit_text=self._edit, answer=self.answer)

    async def _edit(self, text: str, **kwargs):
        self.sent.append(text)


class FakeState:
    def __init__(self) -> None:
        self.data: dict = {}
        self.state: str | None = None

    async def update_data(self, **kwargs) -> None:
        self.data.update(kwargs)

    async def set_state(self, state) -> None:
        self.state = state


class FakeTranscriber:
    def __init__(self, words) -> None:
        self._words = words

    def words(self, path):  # noqa: ARG002 - путь важен только движку
        return self._words


class FakeBot:
    async def download(self, file_id, destination):  # noqa: ARG002
        destination.write_bytes(b"voice")


@pytest.fixture
def app(tmp_path) -> App:
    return App.from_settings(
        Settings(
            data_dir=tmp_path / "d",
            bot_username="carouselbot",
            min_source_chars=180,
            required_channel="",
        )
    )


def test_accepts_long_text_and_opens_theme_step(app):
    message, state = FakeMessage(), FakeState()
    import asyncio

    asyncio.run(_accept_source_text(message, app, state, LONG_TEXT))

    assert state.state == Flow.theme.state
    assert state.data["text"] == LONG_TEXT
    assert "шаблон" in message.sent[-1]
    assert app.quota.peek(7).used == 1


def test_short_text_is_rejected_without_spending_quota(app):
    message, state = FakeMessage(), FakeState()
    import asyncio

    asyncio.run(_accept_source_text(message, app, state, "слишком коротко"))

    assert state.state is None
    assert "Мало текста" in message.sent[-1]
    assert app.quota.peek(7).used == 0


def test_link_is_loaded_before_showing_themes(app, monkeypatch):
    state = FakeState()

    async def fake_fetch(url: str) -> str:
        assert url == "https://example.com/post"
        return LONG_TEXT * 2

    monkeypatch.setattr("cardbot.handlers.sources_text.fetch_article", fake_fetch)

    import asyncio

    asyncio.run(on_source_text(FakeMessage("https://example.com/post"), app, state, FakeBot()))

    assert state.state == Flow.theme.state
    assert state.data["text"] == LONG_TEXT * 2


def test_broken_link_explains_instead_of_silence(app, monkeypatch):
    from cardbot.sources import SourceError

    async def failing_fetch(url: str) -> str:
        raise SourceError("Страница ответила кодом 404.")

    monkeypatch.setattr("cardbot.handlers.sources_text.fetch_article", failing_fetch)

    message, state = FakeMessage("https://example.com/missing"), FakeState()
    import asyncio

    asyncio.run(on_source_text(message, app, state, FakeBot()))

    assert state.state is None
    assert "Ссылку не получилось прочитать" in message.sent[-1]
    assert "404" in message.sent[-1]


def test_voice_note_becomes_carousel_source(app, monkeypatch):
    words = (
        Word("первая", 0.0, 0.4),
        Word("мысль.", 0.4, 0.9),
        Word("вторая", 1.0, 1.4),
        Word("мысль.", 1.4, 1.9),
    )
    monkeypatch.setattr(
        type(app), "make_transcriber", lambda self: FakeTranscriber(words)
    )
    voice = SimpleNamespace(file_id="f1", duration=12)
    message, state = FakeMessage(voice=voice), FakeState()

    import asyncio

    asyncio.run(on_source_voice(message, app, state, FakeBot()))

    assert "Речь не расслышал" not in message.sent[-1]
    assert "Мало текста" in message.sent[-1]
    assert state.state is None


def test_too_long_voice_is_refused_by_duration(app):
    voice = SimpleNamespace(file_id="f1", duration=100_000)
    message, state = FakeMessage(voice=voice), FakeState()

    import asyncio

    asyncio.run(on_source_voice(message, app, state, FakeBot()))

    assert "Голосовое длинное" in message.sent[-1]
    assert app.quota.peek(7).used == 0


class FakeCallbackMessage:
    def __init__(self) -> None:
        self.media_groups: list[list] = []
        self.texts: list[str] = []
        self.from_user = SimpleNamespace(id=1, language_code="ru")

    async def answer_media_group(self, media):
        self.media_groups.append(media)
        return [SimpleNamespace(photo=[SimpleNamespace(file_id=f"id{i}")]) for i, _ in enumerate(media)]

    async def answer(self, text, **kwargs):
        self.texts.append(text)
        return SimpleNamespace(edit_text=self.answer, answer=self.answer)

    async def edit_text(self, text, **kwargs):
        self.texts.append(text)


class FakeCallback:
    def __init__(self, data: str, user_id: int = 7) -> None:
        self.data = data
        self.from_user = SimpleNamespace(id=user_id)
        self.message = FakeCallbackMessage()
        self.answered: list[str] = []

    async def answer(self, text: str = "", **kwargs) -> None:
        self.answered.append(text)


class WorkingState(FakeState):
    def __init__(self, data: dict) -> None:
        super().__init__()
        self.data = data
        self.cleared = False

    async def get_data(self) -> dict:
        return dict(self.data)

    async def clear(self) -> None:
        self.cleared = True


def test_theme_step_builds_carousel_and_cleans_up(app):
    from cardbot.bot import on_theme, on_title_take

    callback = FakeCallback("theme:minimal")
    state = WorkingState({"text": LONG_TEXT})
    before = set(app.settings.work_dir.glob("7-cards*"))

    import asyncio

    asyncio.run(on_theme(callback, app, state))
    # R2.8: после темы сначала выбираем заголовок, карусель собирается по «Этот».
    assert "Заголовок первой карточки" in callback.message.texts[-1]

    asyncio.run(on_title_take(callback, app, state))

    assert callback.message.media_groups, "карусель не отправлена"
    assert "Готово" in callback.message.texts[-1]
    assert state.cleared
    assert set(app.settings.work_dir.glob("7-cards*")) == before


def test_two_thoughts_get_an_honest_reason(app):
    from cardbot.bot import on_theme, on_title_take

    two_thoughts = (
        "Карусель начинается со сцены, а не с обобщения про важность контента: "
        "две подруги в кофейне спорят о том, стоит ли покупать четвёртые кроссовки. "
        "Второй слайд обязан обещать поворот, иначе читатель закрывает пост и "
        "забывает автора до следующей публикации в ленте."
    )
    callback = FakeCallback("theme:minimal")
    state = WorkingState({"text": two_thoughts})

    import asyncio

    asyncio.run(on_theme(callback, app, state))
    asyncio.run(on_title_take(callback, app, state))

    assert "символов" not in callback.message.texts[-1]
    assert "предложени" in callback.message.texts[-1]


def test_fifth_identical_note_gets_soft_duplicate_warning(app):
    import asyncio

    warnings = 0
    for attempt in range(1, 6):
        message, state = FakeMessage(), FakeState()
        asyncio.run(_accept_source_text(message, app, state, "одна и та же заметка " + "х" * 170))
        if any("Похоже на дубль" in text for text in message.sent):
            warnings += 1
        assert state.state == Flow.theme.state, f"попытка {attempt} должна дойти до шаблонов"
    assert warnings == 1


def test_rude_note_gets_one_polite_warning_and_still_proceeds(app):
    import asyncio

    message, state = FakeMessage(), FakeState()
    text = "ты дурак, но вот заметка " + "y" * 170
    asyncio.run(_accept_source_text(message, app, state, text))

    assert any("без грубости" in sent for sent in message.sent)
    assert state.state == Flow.theme.state
