#!/usr/bin/env python3
"""R10.12: мигратор простых русских литералов из bot.py в каталог i18n.

Для каждого вызова <recv>.answer/edit_text/reply("литерал"):
  * ключ в каталоге — по тексту (дубликаты делят один ключ)
  * вызов переписывается на t(_lang(app, <user>), "key"), где user выводится
    из приёмника: message→message.from_user, callback.message→callback.from_user,
    callback/event→.from_user
  * f-строки и склейки не трогаем — отдельный этап
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

CYRILLIC = re.compile(r"[а-яА-ЯёЁ]")
METHODS = ("answer", "edit_text", "reply")
BOT = Path(__file__).parent.parent / "src" / "cardbot" / "bot.py"
I18N = Path(__file__).parent.parent / "src" / "cardbot" / "i18n.py"

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "c",
    "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu",
    "я": "ya",
}


def slug(text: str) -> str:
    words = re.sub(r"[^а-яa-z0-9 ]", "", text.lower()).split()[:3]
    latin = ["".join(TRANSLIT.get(ch, ch) for ch in w) for w in words]
    return "_".join(w for w in latin if w) or "text"


def user_expr(recv_src: str) -> str:
    """Из приёмника вызова выводим выражение пользователя для _lang."""
    recv = recv_src.strip()
    if recv.endswith(".message"):
        return recv[: -len(".message")] + ".from_user"
    return recv + ".from_user"


def main() -> int:
    source = BOT.read_text()
    tree = ast.parse(source)
    # собираем (lineno, col, end_lineno, end_col, recv, method, literal)
    targets = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in METHODS or not node.args:
            continue
        first = node.args[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str) and CYRILLIC.search(first.value):
            recv = ast.unparse(node.func.value)
            targets.append((node.lineno, recv, node.func.attr, first.value))

    if not targets:
        print("нечего мигрировать")
        return 0

    # ключи по уникальным текстам
    keys: dict[str, str] = {}
    used_slugs: set[str] = set()
    existing = I18N.read_text()
    for _, _, _, literal in targets:
        if literal in keys:
            continue
        base = slug(literal)
        key, n = f"bot.{base}", 2
        while key in used_slugs or f'"{key}"' in existing:
            key = f"bot.{base}{n}"
            n += 1
        used_slugs.add(key)
        keys[literal] = key

    # переписываем bot.py построчно с конца (чтобы не сбить номера)
    lines = source.split("\n")
    for lineno, recv, _method, literal in sorted(targets, reverse=True):
        idx = lineno - 1
        line = lines[idx]
        quoted = '"' + literal.replace("\\", "\\\\").replace('"', '\\"') + '"'
        if quoted not in line:
            # многострочный литерал или другие кавычки — пропускаем с отметкой
            print(f"  ПРОПУСК {lineno}: {literal[:40]}")
            continue
        key = keys[literal]
        replacement = f't(_lang(app, {user_expr(recv)}), "{key}")'
        lines[idx] = line.replace(quoted, replacement, 1)

    BOT.write_text("\n".join(lines))

    # дописываем ключи в каталог: вставка перед последней закрывающей скобкой STRINGS
    entries = []
    for literal, key in sorted(keys.items(), key=lambda kv: kv[1]):
        escaped = literal.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        entries.append(f'    "{key}": {{\n        "ru": "{escaped}",\n    }},')
    block = "\n".join(entries)
    # вставляем после строки "STRINGS: dict..." открытия — находим конец словаря
    marker = "\n}\n"
    idx = existing.find(marker, existing.find("STRINGS"))
    if idx == -1:
        print("не нашёл конец STRINGS — каталог не тронут")
        return 1
    existing = existing[:idx] + "\n" + block + existing[idx:]
    I18N.write_text(existing)
    print(f"мигрировано текстов: {len(keys)}, вызовов: {len(targets)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
