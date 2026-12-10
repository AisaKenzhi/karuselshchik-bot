"""R10.9: пороги покрытия — логика проверки."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from check_coverage import MODULES, OVERALL, check  # noqa: E402


def test_passes_when_everything_above():
    modules = {name: floor + 5 for name, floor in MODULES.items()}
    assert check(OVERALL + 1, modules) == []


def test_fails_on_overall_drop():
    modules = {name: floor + 5 for name, floor in MODULES.items()}
    failures = check(OVERALL - 1, modules)
    assert len(failures) == 1 and "общее" in failures[0]


def test_fails_on_module_drop():
    """Приёмка: падение покрытия конкретного модуля ловится."""
    modules = {name: floor + 5 for name, floor in MODULES.items()}
    victim = next(iter(MODULES))
    modules[victim] = MODULES[victim] - 5
    failures = check(OVERALL + 1, modules)
    assert len(failures) == 1 and victim in failures[0]


def test_missing_module_is_zero():
    failures = check(OVERALL + 1, {})
    assert len(failures) == len(MODULES)


def test_thresholds_are_real_modules():
    for name in MODULES:
        assert (Path(__file__).parent.parent / name).exists(), name
