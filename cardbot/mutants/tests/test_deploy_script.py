"""R8.4: деплой без рук — приёмка на изолированной тестовой машине (песочница).

Гоняем настоящий deploy.sh в песочнице: локальный git-репо вместо origin,
systemctl заменён заглушкой, heartbeat имитирует живой/мёртвый бот.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

DEPLOY = Path(__file__).parent.parent / "scripts" / "deploy.sh"


def sh(args: list[str], cwd: Path, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, **kwargs)


@pytest.fixture()
def sandbox(tmp_path):
    """Песочница: origin-репо + клон приложения + заглушка systemctl."""
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
    seed = tmp_path / "seed"
    seed.mkdir()
    sh(["git", "init", "-q"], cwd=seed)
    sh(["git", "config", "user.email", "t@t"], cwd=seed)
    sh(["git", "config", "user.name", "t"], cwd=seed)
    (seed / "version.txt").write_text("v1\n")
    sh(["git", "add", "."], cwd=seed)
    sh(["git", "commit", "-qm", "v1"], cwd=seed)
    sh(["git", "branch", "-M", "master"], cwd=seed)
    sh(["git", "remote", "add", "origin", str(origin)], cwd=seed)
    sh(["git", "push", "-q", "origin", "master"], cwd=seed)

    app = tmp_path / "app"
    subprocess.run(["git", "clone", "-q", str(origin), str(app)], check=True)
    sh(["git", "config", "user.email", "t@t"], cwd=app)
    sh(["git", "config", "user.name", "t"], cwd=app)
    # окружение приложения: venv-заглушка и data
    (app / ".venv" / "bin").mkdir(parents=True)
    pip = app / ".venv" / "bin" / "pip"
    pip.write_text("#!/usr/bin/env bash\nexit 0\n")
    pip.chmod(0o755)
    pyv = app / ".venv" / "bin" / "python"
    pyv.write_text(f"#!/usr/bin/env bash\nexec {sys.executable} \"$@\"\n")
    pyv.chmod(0o755)
    data = tmp_path / "data"
    data.mkdir()

    # systemctl-заглушка: пишет свежий heartbeat, если LIVE=1
    stub = tmp_path / "systemctl"
    stub.write_text(
        "#!/usr/bin/env bash\n"
        f'if [ "$LIVE" = "1" ]; then\n'
        f'  echo "{{\\"ts\\": $(date +%s)}}" > "{data}/heartbeat.json"\n'
        "fi\n"
        "exit 0\n"
    )
    stub.chmod(0o755)

    # v2 в origin — цель деплоя
    (seed / "version.txt").write_text("v2\n")
    sh(["git", "add", "."], cwd=seed)
    sh(["git", "commit", "-qm", "v2"], cwd=seed)
    sh(["git", "push", "-q", "origin", "master"], cwd=seed)
    return tmp_path, app, data


def run_deploy(sandbox, live: str) -> subprocess.CompletedProcess:
    tmp_path, app, data = sandbox
    env = dict(os.environ)
    env.update(
        {
            "APP_DIR": str(app),
            "DATA_DIR": str(data),
            "SYSTEMCTL": str(tmp_path / "systemctl"),
            "SUDO": "",
            "LIVE": live,
            "HEARTBEAT_MAX_AGE": "15",
        }
    )
    return subprocess.run(
        ["bash", str(DEPLOY), "origin/master"],
        capture_output=True, text=True, env=env, cwd=app, timeout=120,
    )


def test_dry_run_makes_no_changes(sandbox):
    tmp_path, app, data = sandbox
    env = dict(os.environ)
    env.update({"APP_DIR": str(app), "DATA_DIR": str(data), "SUDO": ""})
    result = subprocess.run(
        ["bash", str(DEPLOY), "--dry-run"], capture_output=True, text=True, env=env, cwd=app,
    )
    assert result.returncode == 0, result.stderr
    assert "dry-run" in result.stdout
    head_before = sh(["git", "rev-parse", "HEAD"], cwd=app).stdout.strip()
    assert (app / "version.txt").read_text() == "v1\n"
    assert head_before  # не двинулся


def test_deploy_success_updates_ref(sandbox):
    """Живой бот: деплой доходит до конца, HEAD на новой версии."""
    result = run_deploy(sandbox, live="1")
    _tmp, app, _data = sandbox
    assert result.returncode == 0, result.stdout + result.stderr
    assert "smoke пройден" in result.stdout
    assert (app / "version.txt").read_text() == "v2\n"


def test_failed_smoke_rolls_back(sandbox):
    """Приёмка: мёртвый бот → smoke падает → откат на предыдущий ref."""
    result = run_deploy(sandbox, live="0")
    _tmp, app, _data = sandbox
    assert result.returncode == 1
    assert "ОТКАТ" in result.stdout
    assert (app / "version.txt").read_text() == "v1\n", "должен вернуться v1"
