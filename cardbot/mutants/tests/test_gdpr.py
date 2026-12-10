from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from cardbot.bot import on_mydata
from cardbot.config import Settings
from cardbot.gdpr import export_json, export_name, export_user
from cardbot.service import App


@pytest.fixture
def app(tmp_path) -> App:
    settings = Settings(
        data_dir=tmp_path / "data",
        bot_token="123:AAA",
        admin_ids="999",
    )
    return App.from_settings(settings)


def test_export_contains_only_own_rows_files_and_payments(app):
    app.quota.consume(10)
    app.quota.consume(10)
    app.quota.consume(20)
    app.library.add(10, "Моя карусель", "bold", ["f1", "f2"], dir="carousel-10-a")
    app.library.add(20, "Чужая карусель", "soft", ["f9"], dir="carousel-20-a")
    app.payments.record("charge-10", 10, 50, 30)
    app.payments.record("charge-20", 20, 50, 30)

    data = export_user(app, 10)

    assert data["user_id"] == 10
    assert [row["carousels"] for row in data["usage"]] == [2]
    assert [item["title"] for item in data["carousels"]] == ["Моя карусель"]
    assert data["carousels"][0]["cards"] == 2
    assert [receipt["charge_id"] for receipt in data["payments"]] == ["charge-10"]
    text = json.dumps(data, ensure_ascii=False)
    assert "Чужая карусель" not in text
    assert "charge-20" not in text
    assert "f9" not in text


def test_export_mentions_referral_as_numbers_not_ids(app):
    app.referrals.ensure_code(10, 30)
    app.referrals.ensure_code(20, 30)
    app.referrals.activate(app.referrals.ensure_code(20, 30).code, 10)

    data = export_user(app, 10)

    assert data["referral"] == {
        "friends_joined": 0,
        "bonus_received": None,
        "came_by_invite": True,
    }
    assert "20" not in json.dumps(data["referral"])


def test_export_without_history_is_still_valid_json(app):
    data = json.loads(export_json(app, 33))

    assert data["user_id"] == 33
    assert data["usage"] == []
    assert data["carousels"] == []
    assert data["payments"] == []
    assert export_name(33) == "my-data-33.json"


def test_mydata_command_sends_json_file(app):
    class Message:
        def __init__(self) -> None:
            self.from_user = SimpleNamespace(id=10, language_code="ru")
            self.documents: list[tuple[bytes, str, str]] = []

        async def answer(self, text: str, **kwargs):  # noqa: ARG002
            raise AssertionError("должен уйти файл, а не текст")

        async def answer_document(self, document, caption: str = "", **kwargs):
            self.documents.append((document.data, document.filename, caption))

    message = Message()
    import asyncio

    asyncio.run(on_mydata(message, app))

    payload, filename, caption = message.documents[0]
    assert filename == "my-data-10.json"
    assert json.loads(payload)["user_id"] == 10
    assert "Копия" in caption or "copy" in caption
