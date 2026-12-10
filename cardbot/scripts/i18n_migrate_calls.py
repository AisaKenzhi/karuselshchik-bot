#!/usr/bin/env python3
"""R10.12 часть 4: f-строки с вызовами функций в подстановках.

str.format не умеет вызовы — выражение выносится в kwarg t() с осмысленным
именем из EXPR_NAMES (карта писана вручную под каждый случай проекта).
Простые {var} остаются в шаблоне как есть.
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

VALID_EXPR = re.compile(r"^[A-Za-z_]\w*(\.\w+|\[[^\]]+\])*$")
# выражение -> имя параметра в шаблоне (ручная семантическая карта)
EXPR_NAMES = {
    "len(themes)": "readable",
    "len(THEMES)": "total",
    "len(text.split())": "words",
    "size_label(size)": "size_text",
    "len(result.paths)": "cards",
    "_quota_line(quota)": "quota_line",
    "STYLE_LABELS.get(name, name)": "style_label",
    "len(result.cues)": "phrases",
    "html.escape(app.settings.bot_username)": "bot_username",
    "len(people)": "total",
    "len(text)": "chars",
    "int(app.settings.max_voice_seconds)": "limit_seconds",
    "int(app.settings.max_circle_seconds)": "limit_seconds",
    "date.fromisoformat(day)": "until",
    "_queue_hint(exc)": "hint",
    "index + 1": "position",
    "len(plan)": "parts",
}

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


def root_name(expr: str) -> str:
    return re.match(r"^([A-Za-z_]\w*)", expr).group(1)


def bcut(line: str, start: int, end: int | None = None) -> str:
    b = line.encode("utf-8")
    return b[start:end].decode("utf-8") if end is not None else b[start:].decode("utf-8")


def main() -> int:
    source = BOT.read_text()
    lines = source.split("\n")
    tree = ast.parse(source)
    existing = I18N.read_text()
    used = set(re.findall(r'"(bot\.[a-z0-9_]+)"', existing + source))

    targets = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr not in METHODS or not node.args:
            continue
        first = node.args[0]
        if not isinstance(first, ast.JoinedStr):
            continue
        text = "".join(v.value for v in first.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
        if not CYRILLIC.search(text):
            continue
        exprs = [ast.unparse(v.value) for v in first.values if isinstance(v, ast.FormattedValue)]
        complex_exprs = [e for e in exprs if not VALID_EXPR.match(e)]
        if not complex_exprs:
            continue
        unknown = [e for e in complex_exprs if e not in EXPR_NAMES]
        if unknown:
            print(f"  ПРОПУСК {node.lineno}: нет имени для {unknown}")
            continue
        targets.append((node, first))

    catalog_add = []
    migrated = 0
    for node, first in sorted(targets, key=lambda t: t[1].lineno, reverse=True):
        parts, kwargs = [], {}
        for v in first.values:
            if isinstance(v, ast.Constant):
                parts.append(v.value)
                continue
            e = ast.unparse(v.value)
            if VALID_EXPR.match(e):
                parts.append("{" + e + "}")
                r = root_name(e)
                kwargs.setdefault(r, r)
            else:
                name = EXPR_NAMES[e]
                parts.append("{" + name + "}")
                kwargs[name] = e  # имя=выражение — вычисляется на месте вызова
        template = "".join(parts)
        literal_text = "".join(v.value for v in first.values if isinstance(v, ast.Constant))
        base = slug(literal_text)
        key, n = f"bot.{base}", 2
        while key in used:
            key = f"bot.{base}{n}"
            n += 1
        used.add(key)
        recv = ast.unparse(node.func.value)
        kw = ", ".join(f"{name}={expr}" for name, expr in kwargs.items())
        repl = f't(_lang(app, {user_expr(recv)}), "{key}", {kw})'
        ls, cs = first.lineno - 1, first.col_offset
        le, ce = first.end_lineno - 1, first.end_col_offset
        if ls == le:
            lines[ls] = bcut(lines[ls], 0, cs) + repl + bcut(lines[ls], ce)
        else:
            lines[ls] = bcut(lines[ls], 0, cs) + repl
            lines[le] = bcut(lines[le], ce)
            del lines[ls + 1 : le]
        esc = template.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        catalog_add.append(f'    "{key}": {{\n        "ru": "{esc}",\n    }},')
        migrated += 1
        print(f"  {node.lineno}: -> {key}")

    BOT.write_text("\n".join(lines))
    idx = existing.find("\n}\n", existing.find("STRINGS"))
    existing = existing[:idx] + "\n" + "\n".join(catalog_add) + existing[idx:]
    I18N.write_text(existing)
    print(f"мигрировано: {migrated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
