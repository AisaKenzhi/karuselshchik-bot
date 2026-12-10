#!/usr/bin/env python3
"""R10.12 часть 3: многострочные литералы (implicit concat) в каталог.

Ключевое отличие: одинаковый текст использует существующий ключ каталога,
а не плодит новый. Позиции AST байтовые — срезы по utf-8.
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
    recv = recv_src.strip()
    if recv.endswith(".message"):
        return recv[: -len(".message")] + ".from_user"
    return recv + ".from_user"


def bcut(line: str, start: int, end: int | None = None) -> str:
    b = line.encode("utf-8")
    return b[start:end].decode("utf-8") if end is not None else b[start:].decode("utf-8")


def main() -> int:
    source = BOT.read_text()
    lines = source.split("\n")
    tree = ast.parse(source)
    existing = I18N.read_text()

    # обратный индекс каталога: текст -> ключ (для dedup)
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from cardbot.i18n import STRINGS as _catalog
    text2key = {v["ru"]: k for k, v in _catalog.items() if isinstance(v, dict) and "ru" in v}

    targets = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in METHODS or not node.args:
            continue
        first = node.args[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str) and CYRILLIC.search(first.value):
            targets.append((node, first))

    if not targets:
        print("нечего мигрировать")
        return 0

    used = set(re.findall(r'"(bot\.[a-z0-9_]+)"', existing + source))
    new_entries: dict[str, str] = {}
    migrated = reused = 0

    for node, first in sorted(targets, key=lambda t: t[1].lineno, reverse=True):
        literal = first.value
        key = text2key.get(literal)
        if key:
            reused += 1
        else:
            base = slug(literal)
            key, n = f"bot.{base}", 2
            while key in used:
                key = f"bot.{base}{n}"
                n += 1
            used.add(key)
            if literal not in new_entries.values():
                new_entries[key] = literal
                text2key[literal] = key
        recv = ast.unparse(node.func.value)
        repl = f't(_lang(app, {user_expr(recv)}), "{key}")'
        ls, cs = first.lineno - 1, first.col_offset
        le, ce = first.end_lineno - 1, first.end_col_offset
        if ls == le:
            lines[ls] = bcut(lines[ls], 0, cs) + repl + bcut(lines[ls], ce)
        else:
            lines[ls] = bcut(lines[ls], 0, cs) + repl
            lines[le] = bcut(lines[le], ce)
            del lines[ls + 1 : le]
        migrated += 1

    BOT.write_text("\n".join(lines))
    if new_entries:
        blocks = []
        for key, literal in sorted(new_entries.items()):
            esc = literal.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
            blocks.append(f'    "{key}": {{\n        "ru": "{esc}",\n    }},')
        idx = existing.find("\n}\n", existing.find("STRINGS"))
        existing = existing[:idx] + "\n" + "\n".join(blocks) + existing[idx:]
        I18N.write_text(existing)
    print(f"мигрировано: {migrated} (переиспользовано ключей: {reused}, новых: {len(new_entries)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
