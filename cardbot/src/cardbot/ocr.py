"""OCR скриншотов: tesseract с русским и английским, без обрезков интерфейса.

Скриншот поста — это ещё и кнопки «Нравится», счётчики и время в строке
состояния. Такой мусор отсекается до сборки карусели, иначе он попадает
в карточки.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

from .errors import CardBotError

LANGS = "rus+eng"
TIMEOUT = 20
SMALL_WIDTH = 900

# Слова интерфейсов: если из них состоит вся строка, строку выбрасываем.
JUNK_WORDS = {
    "нравится", "нравиться", "лайк", "лайки", "like", "likes",
    "комментарий", "комментарии", "коммент", "комменты", "comment", "comments",
    "поделиться", "сохранить", "share", "save", "send", "отправить",
    "подписаться", "подписки", "подписчики", "подписан", "подписчиков",
    "follow", "following", "subscribe", "subscribed",
    "ответить", "reply", "ещё", "еще", "more", "показать", "смотреть",
    "просмотреть", "перевести", "translate", "читать", "далее", "read",
    "просмотры", "просмотров", "просмотр", "views", "reposts", "репост",
    "реклама", "спонсор", "sponsored", "live", "прямой", "эфир",
    "дополнительно", "пожаловаться", "скрыть",
    "тыс", "млн", "k", "m", "ч", "мин", "с", "д", "нед",
}
_COUNTER = re.compile(r"^[\d\s.,%+]+$")
_TIME = re.compile(r"^\d{1,2}[:.]\d{2}$")
_SIGNAL = re.compile(r"^(wi-?fi|lte|4g|5g|edge|gprs|volte|vpn|\d{1,3}%)$", re.I)
_NOTE = re.compile(r"^(?:[·•|—–-]|\s)+$")


class OcrError(CardBotError, RuntimeError):
    user_text = "Не получилось распознать текст на картинке."
    """Распознать не получилось: нет tesseract, таймаут, битый файл."""


def available() -> bool:
    return shutil.which("tesseract") is not None


def _is_junk(line: str) -> bool:
    low = line.strip().casefold()
    core = low.strip(" .·•|—–-()[]{}:;!?\"'«»")
    if not core:
        return True
    if len(core) < 2 or _NOTE.match(low) or _TIME.match(core) or _SIGNAL.match(core):
        return True
    if _COUNTER.match(core):
        return True
    words = re.findall(r"[\wёЁ]+", core)
    if not words:
        return True
    if all(word in JUNK_WORDS or word.isdigit() for word in words):
        return True
    return False


def clean(raw: str) -> str:
    """Убирает строки-обрезки интерфейса, склеивает остальное в текст."""
    kept: list[str] = []
    seen: set[str] = set()
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line or _is_junk(line):
            continue
        key = line.casefold().strip(".,;:!?—- ")
        if key in seen:
            continue
        seen.add(key)
        kept.append(line)
    text = " ".join(kept)
    text = re.sub(r"(\w)- (\w)", r"\1\2", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def _prepare(image: Path) -> Path:
    """Мелкие скриншоты увеличиваем: tesseract на них читает увереннее."""
    try:
        with Image.open(image) as raw:
            photo = raw.convert("RGB")
    except Exception as exc:  # noqa: BLE001 - сюда попадают битые байты
        raise OcrError("это не картинка") from exc
    if photo.width >= SMALL_WIDTH:
        return image
    scale = SMALL_WIDTH / max(photo.width, 1)
    bigger = photo.resize(
        (SMALL_WIDTH, max(1, round(photo.height * scale))), Image.LANCZOS
    )
    target = image.with_name(f"{image.stem}-big.png")
    bigger.save(target, "PNG")
    return target


def recognize(image: Path | str) -> str:
    """Текст со скриншота без мусора интерфейса."""
    path = Path(image)
    if not available():
        raise OcrError("tesseract не установлен")
    source = _prepare(path)
    try:
        result = subprocess.run(
            ["tesseract", str(source), "stdout", "-l", LANGS, "--psm", "3"],  # noqa: S607 - системный бинарь в PATH осознанно: пути различаются между дистрибутивами
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            # tesseract по умолчанию порождает 4 OpenMP-потока; бот обрабатывает
            # запросы параллельно, и потоки конкурируют друг с другом — wall time
            # растёт в разы. Один поток честнее и в сумме быстрее.
            env={**os.environ, "OMP_THREAD_LIMIT": "1"},
        )
    except subprocess.TimeoutExpired as exc:
        raise OcrError("распознавание заняло слишком много времени") from exc
    finally:
        if source != path:
            source.unlink(missing_ok=True)
    if result.returncode != 0:
        raise OcrError("tesseract не смог прочитать картинку")
    return clean(result.stdout)
