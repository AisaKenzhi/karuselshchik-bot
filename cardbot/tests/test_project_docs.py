"""R11.2–R11.5: проектные документы держат обязательные разделы."""

from pathlib import Path

CARDBOT = Path(__file__).resolve().parents[1]
REPO = CARDBOT.parent


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8").lower()


def test_runbook_covers_incidents():
    text = _read(CARDBOT / "docs" / "RUNBOOK.md")
    for needle in (
        "бот молчит",
        "429",
        "база битая",
        "кончилось место",
        "docker compose",
    ):
        assert needle in text


def test_adr_set_covers_recorded_decisions():
    adr = CARDBOT / "docs" / "adr"
    expected = {
        "0001-render-with-pillow.md": "pillow",
        "0002-sqlite-storage.md": "postgres",
        "0003-telegram-stars.md": "карточные платежи",
        "0004-required-channel.md": "подпис",
    }
    index = _read(adr / "README.md")
    for filename, needle in expected.items():
        assert (adr / filename).is_file(), filename
        text = _read(adr / filename)
        assert "статус" in text
        assert needle in text
        assert filename in index


def test_contributing_has_setup_checks_and_commit_style():
    text = _read(CARDBOT / "CONTRIBUTING.md")
    for needle in (
        "python3 -m venv",
        "ruff check src tests",
        "pytest -m fast",
        "check_coverage.py",
        "коммит",
    ):
        assert needle in text


def test_issue_and_pr_templates_exist():
    issue = _read(REPO / ".github" / "ISSUE_TEMPLATE" / "bug.md")
    for needle in ("как повторить", "версия", "логи"):
        assert needle in issue

    pr = _read(REPO / ".github" / "PULL_REQUEST_TEMPLATE.md")
    for needle in ("что меняется", "проверки", "риски и откат"):
        assert needle in pr
