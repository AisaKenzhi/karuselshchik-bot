#!/usr/bin/env bash
# R8.3: обновление зависимостей одной командой.
# Поднимает версии по диапазонам pyproject, переписывает requirements.lock
# и прогоняет pip-audit по свежему дереву.
set -euo pipefail
cd "$(dirname "$0")/.."

VENV="${1:-.venv}"
PY="$VENV/bin/python"

"$PY" -m pip install --upgrade -e ".[dev,whisper]"
"$PY" -m pip install --dry-run --quiet --ignore-installed \
    --report /tmp/cardbot-pip-report.json -e ".[dev,whisper]"
"$PY" - <<'PYEOF'
import json
from pathlib import Path

report = json.loads(Path("/tmp/cardbot-pip-report.json").read_text())
lines = []
for item in report["install"]:
    name = item["metadata"]["name"]
    if name.lower() == "cardbot":
        continue
    lines.append(f'{name}=={item["metadata"]["version"]}')
lines.sort(key=str.lower)
header = "# зафиксировано scripts/update_deps.sh — не редактировать вручную\n"
Path("requirements.lock").write_text(header + "\n".join(lines) + "\n")
print(f"requirements.lock: {len(lines)} пакетов")
PYEOF
"$PY" -m pip_audit || echo "pip-audit нашёл уязвимости — разбери их до коммита"
