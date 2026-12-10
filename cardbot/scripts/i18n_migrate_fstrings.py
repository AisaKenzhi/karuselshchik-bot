#!/usr/bin/env python3
"""R10.12 часть 2: миграция f-строк в каталог как шаблонов с {плейсхолдерами}.

str.format сам умеет {obj.attr} и {seq[0]} — такие выражения переносятся
в шаблон как есть, а в t() передаются корневые имена. Вызовы функций
(len(...), size_label(...)) и форматспеки не мигрируем — ручной этап.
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
VALID_EXPR = re.compile(r"^[A-Za-z_]\w*(\.\w+|\[[^\]]+\])*$")


def slug(text: str) -> str:
    words = re.sub(r"[^а-яa-z0-9 ]", "", text.lower()).split()[:3]
    latin = ["".join(TRANSLIT.get(ch, ch) for ch in w) for w in words]
    return "_".join(w for w in latin if w) or "text"


def root_name(expr: str) -> str:
    return re.match(r"^([A-Za-z_]\w*)", expr).group(1)


def user_expr(recv_src: str) -> str:
    recv = recv_src.strip()
    if recv.endswith(".message"):
        return recv[: -len(".message")] + ".from_user"
    return recv + ".from_user"


def main() -> int:
    source = BOT.read_text()
    lines = source.split("\n")
    tree = ast.parse(source)
    existing = I18N.read_text()

    targets = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in METHODS or not node.args:
            continue
        first = node.args[0]
        if not isinstance(first, ast.JoinedStr):
            continue
        text = "".join(
            v.value for v in first.values if isinstance(v, ast.Constant) and isinstance(v.value, str)
        )
        if not CYRILLIC.search(text):
            continue
        exprs = [ast.unparse(v.value) for v in first.values if isinstance(v, ast.FormattedValue)]
        if not all(VALID_EXPR.match(e) for e in exprs):
            print(f"  ПРОПУСК {node.lineno}: сложные выражения {exprs}")
            continue
        targets.append(node)

    if not targets:
        print("нечего мигрировать")
        return 0

    used = set(re.findall(r'"(bot\.[a-z0-9_]+)"', existing + source))
    migrated = 0
    catalog_add = []
    for node in sorted(targets, key=lambda n: n.lineno, reverse=True):
        first = node.args[0]
        # шаблон: литеральные части + {expr}; корневые имена для kwargs
        parts, roots = [], []
        for v in first.values:
            if isinstance(v, ast.Constant):
                parts.append(v.value)
            else:
                e = ast.unparse(v.value)
                parts.append("{" + e + "}")
                r = root_name(e)
                if r not in roots:
                    roots.append(r)
        template = "".join(parts)
        literal_text = "".join(
            v.value for v in first.values if isinstance(v, ast.Constant)
        )
        base = slug(literal_text)
        key, n = f"bot.{base}", 2
        while key in used:
            key = f"bot.{base}{n}"
            n += 1
        used.add(key)

        recv = ast.unparse(node.func.value)
        kwargs = ", ".join(f"{r}={r}" for r in roots)
        repl = f't(_lang(app, {user_expr(recv)}), "{key}", {kwargs})' if kwargs else f't(_lang(app, {user_expr(recv)}), "{key}")'
        # col_offset в AST — байтовые (utf-8): срезаем по байтам
        ls, cs = first.lineno - 1, first.col_offset
        le, ce = first.end_lineno - 1, first.end_col_offset

        def bcut(line: str, start: int, end: int | None = None) -> str:
            b = line.encode("utf-8")
            return b[start:end].decode("utf-8") if end is not None else b[start:].decode("utf-8")

        if ls == le:
            lines[ls] = bcut(lines[ls], 0, cs) + repl + bcut(lines[ls], ce)
        else:
            lines[ls] = bcut(lines[ls], 0, cs) + repl
            lines[le] = bcut(lines[le], ce)
            del lines[ls + 1 : le]
        esc = template.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        catalog_add.append(f'    "{key}": {{\n        "ru": "{esc}",\n    }},')
        migrated += 1
        print(f"  {node.lineno}: -> {key} ({len(roots)} парам.)")

    BOT.write_text("\n".join(lines))
    idx = existing.find("\n}\n", existing.find("STRINGS"))
    existing = existing[:idx] + "\n" + "\n".join(catalog_add) + existing[idx:]
    I18N.write_text(existing)
    print(f"мигрировано f-строк: {migrated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
