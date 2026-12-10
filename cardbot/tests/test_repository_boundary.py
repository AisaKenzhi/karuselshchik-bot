"""R7.10: SQL и sqlite заперты за репозиториями, а не размазаны по боту."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/cardbot"

# Это и есть репозиторный слой: наружу он отдаёт доменные методы и dataclass-ы,
# а SQL/типы sqlite остаются внутри. backup/restore/healthcheck тоже ходят через db.py.
STORAGE_MODULES = {
    "audit.py",
    "brand.py",
    "db.py",
    "flags.py",
    "i18n.py",
    "library.py",
    "metrics.py",
    "migrations.py",
    "moderation.py",
    "nudges.py",
    "payments.py",
    "prefs.py",
    "quota.py",
    "referral.py",
    "showcase.py",
    "teams.py",
    "whatsnew.py",
}


def _imported_sqlite(path: Path) -> bool:
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(alias.name == "sqlite3" for alias in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and node.module == "sqlite3":
            return True
    return False


def test_sqlite_imports_live_only_in_repository_modules():
    offenders = []
    for path in SRC.rglob("*.py"):
        top_level_store = path.parent == SRC and path.name in STORAGE_MODULES
        if _imported_sqlite(path) and not top_level_store:
            offenders.append(str(path.relative_to(SRC)))
    assert not offenders


def test_handlers_and_services_do_not_speak_sql():
    files = [SRC / "bot.py", SRC / "service.py", SRC / "admin.py"]
    files.extend((SRC / "handlers").glob("*.py"))
    tokens = ("import sqlite3", "conn.execute", "SELECT ", "INSERT ", "UPDATE ", "DELETE ", "PRAGMA ")
    offenders = {
        str(path.relative_to(SRC)): token
        for path in files
        for token in tokens
        if token in path.read_text()
    }
    assert not offenders


def test_db_module_exports_storage_error_for_outer_layers():
    text = (SRC / "db.py").read_text()
    assert "DatabaseError" in text
    assert "sqlite3.Error" in text
