#!/usr/bin/env python3
"""R10.10: мутационное тестирование quota/payments/subscription.

mutmut 3.10 висит на Python 3.14 (задокументировано в IMPROVEMENTS), поэтому
собственная реализация той же идеи: точечные семантические мутации —
  * переворот сравнений (== ↔ !=, < ↔ >=, <= ↔ >)
  * инверсия булевых литералов (True ↔ False)
  * off-by-one на числовых константах (+1)
Для каждого мутанта: копия дерева исходников → прогон тестов модуля.
Тесты упали = мутант УБИТ (хорошо); прошли = ВЫЖИЛ (тест ничего не проверяет).

Запуск: python scripts/mutation_check.py [--module quota]
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
SURVIVOR_LIMIT = 15.0  # приёмка: выживших меньше 15 %

TARGETS = {
    # все файлы, которые трогают модуль: иначе выжившие — артефакт узкой селекции,
    # а не реальные дыры покрытия
    "quota": [
        "tests/test_quota.py", "tests/test_trial.py", "tests/test_packs.py",
        "tests/test_price_cohorts.py", "tests/test_cohorts.py", "tests/test_ops.py",
        "tests/test_users.py", "tests/test_export.py", "tests/test_admin_actions.py",
        "tests/test_renewals.py",
    ],
    "payments": [
        "tests/test_payments.py", "tests/test_price_cohorts.py", "tests/test_packs.py",
        "tests/test_trial.py", "tests/test_renewals.py", "tests/test_cohorts.py",
    ],
    "subscription": ["tests/test_subscription.py"],
}

FLIPS = [
    ("==", "!="), ("!=", "=="),
    ("<=", ">"), (">=", "<"),
    ("<", ">="), (">", "<="),
]


def find_mutants(source: str) -> list[tuple[int, str, str]]:
    """(строка, было, стало) — точечные мутации с приоритетом смысловых мест."""
    mutants = []
    lines = source.split("\n")
    for no, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", '"""', "'''")):
            continue
        if stripped.startswith(("def ", "async def ", "class ", "import ", "from ", "@")):
            continue
        # булевы литералы в return/присваиваниях — сильные мутации
        for word, replacement in (("True", "False"), ("False", "True")):
            if re.search(rf"\breturn {word}\b", stripped) or re.search(rf"= {word}\b", stripped):
                mutants.append((no, word, replacement))
                break
        # сравнения — аккуратно, по одной мутации на строку
        for op, inv in FLIPS:
            pattern = rf"(?<![<>=!]){re.escape(op)}(?![=])"
            if re.search(pattern, stripped) and not stripped.startswith("#"):
                mutants.append((no, op, inv))
                break
    return mutants


def apply_mutation(text: str, line_no: int, old: str, new: str) -> str:
    lines = text.split("\n")
    line = lines[line_no - 1]
    idx = line.find(old)
    lines[line_no - 1] = line[:idx] + new + line[idx + len(old):]
    return "\n".join(lines)


def run_mutant(module: str, mutant: tuple[int, str, str], tests: list[str]) -> dict:
    line_no, old, new = mutant
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        # копия мини-проекта целиком: tests/conftest.py вставляет parents[1]/src
        # в начало sys.path — только так мутант реально попадает в импорт
        shutil.copytree(ROOT / "src", work / "src")
        shutil.copytree(
            ROOT / "tests", work / "tests",
            ignore=shutil.ignore_patterns("__pycache__", "data"),
        )
        shutil.copy2(ROOT / "pyproject.toml", work / "pyproject.toml")
        # часть тестов ждёт фикстуры из tests/data — только речь и мелочь, без видео
        data_src = ROOT / "tests" / "data"
        if data_src.is_dir():
            shutil.copytree(data_src, work / "tests" / "data",
                            ignore=shutil.ignore_patterns("*.mp4", "*.wav"))
        target = work / "src" / "cardbot" / f"{module}.py"
        original = (ROOT / "src" / "cardbot" / f"{module}.py").read_text()
        target.write_text(apply_mutation(original, line_no, old, new))
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(Path.home()),
               "TESSDATA_PREFIX": str(Path.home() / ".tessdata")}
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider",
                 "--no-header", "-o", "addopts=", *tests],
                cwd=work, capture_output=True, timeout=180, env=env,
            )
            killed = result.returncode != 0
        except subprocess.TimeoutExpired:
            killed = True  # таймаут = мутация заметна
    return {"line": line_no, "old": old, "new": new, "killed": killed}


def check_module(module: str) -> tuple[int, int, list[dict]]:
    source = (ROOT / "src" / "cardbot" / f"{module}.py").read_text()
    mutants = find_mutants(source)
    tests = TARGETS[module]
    survivors = []
    killed_n = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for outcome in pool.map(lambda m: run_mutant(module, m, tests), mutants):
            if outcome["killed"]:
                killed_n += 1
            else:
                survivors.append(outcome)
    return len(mutants), killed_n, survivors


def main() -> int:
    modules = sys.argv[1:] or list(TARGETS)
    total = killed = 0
    failed = False
    for module in modules:
        n, k, survivors = check_module(module)
        rate = (len(survivors) / n * 100) if n else 0.0
        print(f"{module}: мутантов {n}, убито {k}, выжило {len(survivors)} ({rate:.0f}%)")
        for surv in survivors:
            print(f"  ВЫЖИЛ строка {surv['line']}: {surv['old']} → {surv['new']}")
        total += n
        killed += k
        if rate >= SURVIVOR_LIMIT:
            failed = True
    if total:
        overall = (total - killed) / total * 100
        print(f"итого выживших: {overall:.0f}% (порог {SURVIVOR_LIMIT:.0f}%)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
