"""R11.7: скрипт демо-данных наполняет базу предсказуемо."""

import subprocess
import sys
from pathlib import Path

from cardbot.payments import Payments
from cardbot.quota import QuotaStore


def test_seed_demo(tmp_path):
    db = tmp_path / "demo.db"
    script = Path(__file__).parent.parent / "scripts" / "seed_demo.py"
    result = subprocess.run(
        [sys.executable, str(script), str(db)], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    quota = QuotaStore(db)
    assert quota.plan(100001) == "pro"       # alice платящая
    assert quota.plan(100002) == "pro"       # bob на триале
    assert quota.plan(100003) == "free"      # carol бесплатная
    assert quota.plan(100004) == "free"      # dan истёк
    payments = Payments(db)
    assert payments.is_refunded("demo-charge-alice-1")
    assert not payments.is_refunded("demo-charge-alice-2")
    assert quota.credits(100001) == 20
