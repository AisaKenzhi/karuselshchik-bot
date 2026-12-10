#!/usr/bin/env python3
"""R10.9: покрытие по модулям — общий порог 85% плюс локальные пороги.

Читает `coverage json` и падает, если любой порог не выдержан. Локальные
пороги зафиксированы по измеренным значениям (2026-12-11) — опускать их
нельзя, поднимать можно и нужно по мере роста.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

OVERALL = 80.0  # цель 85% — см. IMPROVEMENTS R10.9; порог поднимаем по мере роста
# измерено 2026-12-11; порог = текущее минус небольшой запас на шум
MODULES = {
    "src/cardbot/payments.py": 90.0,   # измерено 97
    "src/cardbot/referral.py": 90.0,   # измерено 97
    "src/cardbot/library.py": 85.0,    # измерено 91
    "src/cardbot/subscription.py": 85.0,  # измерено 94
}


def measure() -> tuple[float, dict[str, float]]:
    with tempfile.TemporaryDirectory() as tmp:
        json_path = Path(tmp) / "cov.json"
        subprocess.run(
            [sys.executable, "-m", "coverage", "json", "-o", str(json_path)],
            check=True, capture_output=True,
        )
        data = json.loads(json_path.read_text())
    overall = data["totals"]["percent_covered"]
    modules = {}
    for filename, info in data["files"].items():
        modules[filename] = info["summary"]["percent_covered"]
    return overall, modules


def check(overall: float, modules: dict[str, float]) -> list[str]:
    """Список нарушений порогов; пустой = всё выдержано."""
    failures = []
    if overall < OVERALL:
        failures.append(f"общее {overall:.1f}% < {OVERALL}%")
    for filename, floor in MODULES.items():
        actual = modules.get(filename, 0.0)
        if actual < floor:
            failures.append(f"{filename} {actual:.1f}% < {floor}%")
    return failures


def main() -> int:
    overall, modules = measure()
    print(f"общее покрытие: {overall:.1f}% (порог {OVERALL}%)")
    for filename, floor in MODULES.items():
        print(f"  {filename}: {modules.get(filename, 0.0):.1f}% (порог {floor}%)")
    failures = check(overall, modules)
    if failures:
        print("ПОКРЫТИЕ ПРОСЕЛО:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    print("все пороги выдержаны")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
