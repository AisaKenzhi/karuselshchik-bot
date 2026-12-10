"""R8.6: мониторинг — остановленный бот даёт алерт, живой молчит, спама нет."""

from __future__ import annotations

from cardbot.monitoring import (
    ErrorSpike,
    WatchdogState,
    heartbeat_age,
    watchdog_check,
    watchdog_verdict,
    write_heartbeat,
)

NOW = 1_800_000_000.0


def test_fresh_heartbeat_silent(tmp_path):
    hb = tmp_path / "hb.json"
    write_heartbeat(hb, now=NOW)
    assert heartbeat_age(hb, now=NOW + 30) == 30
    assert watchdog_verdict(hb, now=NOW + 30) is None


def test_stopped_bot_alerts(tmp_path):
    """Приёмка: бот остановлен (heartbeat 15 минут назад) → алерт."""
    hb = tmp_path / "hb.json"
    write_heartbeat(hb, now=NOW)
    verdict = watchdog_verdict(hb, now=NOW + 900)
    assert verdict is not None
    assert "молчит" in verdict


def test_missing_heartbeat_alerts(tmp_path):
    verdict = watchdog_verdict(tmp_path / "never-existed.json", now=NOW)
    assert verdict is not None


def test_alert_once_per_incident(tmp_path):
    """Второй проход по тому же инциденту не спамит."""
    hb = tmp_path / "hb.json"
    write_heartbeat(hb, now=NOW)
    state = WatchdogState(tmp_path / "state")
    first = watchdog_check(hb, state, now=NOW + 900)
    assert first is not None
    second = watchdog_check(hb, state, now=NOW + 1200)
    assert second is None, "повторный алерт по тому же инциденту — спам"


def test_recovery_rearms(tmp_path):
    """Бот ожил → следующее падение снова даст алерт."""
    hb = tmp_path / "hb.json"
    write_heartbeat(hb, now=NOW)
    state = WatchdogState(tmp_path / "state")
    assert watchdog_check(hb, state, now=NOW + 900) is not None  # упал
    # ожил: свежий heartbeat
    write_heartbeat(hb, now=NOW + 950)
    assert watchdog_check(hb, state, now=NOW + 980) is None  # живой — тихо
    # снова упал — снова алерт
    assert watchdog_check(hb, state, now=NOW + 2000) is not None


def test_error_spike():
    spike = ErrorSpike()
    for _ in range(9):
        spike.record(now=NOW)
    assert not spike.spiking(now=NOW + 60)
    spike.record(now=NOW)
    assert spike.spiking(now=NOW + 60)
    # старые ошибки вымываются из окна
    assert not spike.spiking(now=NOW + 1200)


def test_spike_reset():
    spike = ErrorSpike()
    for _ in range(15):
        spike.record(now=NOW)
    spike.reset()
    assert not spike.spiking(now=NOW)
