"""Собирает миниатюры шаблонов в assets/previews (540×675).

Запуск: python scripts/build_previews.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cardbot.cards.previews import PREVIEW_SIZE, PREVIEWS_DIR  # noqa: E402
from cardbot.cards.themes import THEMES  # noqa: E402
from cardbot.service import build_carousel  # noqa: E402

SAMPLE = (
    "Три вещи, которые я понял за месяц без соцсетей. "
    "Первое: тишина пугает только первые два дня. "
    "Второе: руки тянутся к телефону рефлекторно, а не по делу — это привычка, не желание. "
    "Третье: освободившиеся два часа в день пришлось чем-то занять, иначе пустота возвращает телефон обратно. "
    "Что помогло: прогулка без наушников, бумажная книга и правило «телефон живёт на полке у двери». "
    "За месяц прочитал четыре книги и написал восемь заметок. "
    "Вывод простой: дело не в силе воли, а в том, чем вы заполняете освободившееся время. "
    "Начните с одного вечера без ленты и посмотрите, что вам не хватит."
)


def main() -> int:
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for key in THEMES:
            out = Path(tmp) / key
            result = build_carousel(
                SAMPLE, out_dir=out, theme=key, with_watermark=False
            )
            with Image.open(result.paths[0]) as card:
                thumb = card.convert("RGB").resize(PREVIEW_SIZE, Image.LANCZOS)
            thumb.save(PREVIEWS_DIR / f"{key}.png", optimize=True)
            print(f"{key}: {PREVIEWS_DIR / (key + '.png')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
