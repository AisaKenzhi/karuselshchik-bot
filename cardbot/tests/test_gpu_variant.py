"""R5.6: GPU-вариант — device проброшен, float16 на cuda; без GPU тест пропускается."""

from __future__ import annotations

import ctypes
import shutil
import subprocess

import pytest

from cardbot.circle.transcribe import get_transcriber


def test_cpu_default_int8():
    transcriber = get_transcriber("tiny", device="cpu")
    assert transcriber.device == "cpu"


def test_device_passed_through():
    transcriber = get_transcriber("tiny", device="cuda")
    assert transcriber.device == "cuda"


def gpu_available() -> bool:
    """CUDA пригодна для faster-whisper: есть и устройство, и пользовательские CUDA-библиотеки."""
    if shutil.which("nvidia-smi") is None:
        return False
    try:
        result = subprocess.run(["nvidia-smi"], capture_output=True, timeout=10)
        if result.returncode != 0:
            return False
        ctypes.CDLL("libcublas.so.12")
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False


@pytest.mark.skipif(not gpu_available(), reason="нет GPU — вариант документирован для cuda-хостов")
@pytest.mark.slow
def test_cuda_transcription_works(tmp_path):
    """На машине с GPU: cuda+float16 реально транскрибирует."""
    from pathlib import Path

    fixture = Path(__file__).parent / "data" / "speech.wav"
    transcriber = get_transcriber("tiny", tmp_path / "models", language="ru", device="cuda")
    words = transcriber.words(fixture)
    assert len(words) > 0
