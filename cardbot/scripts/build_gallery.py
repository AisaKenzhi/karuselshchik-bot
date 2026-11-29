"""Собирает статичную страницу примеров из docs/gallery/*.png.

Запуск: python scripts/build_gallery.py [папка-png]
Страница самодостаточна: без CDN, без JS, открывается локально и на GitHub Pages.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

TITLE = "cardbot — примеры каруселей"
STYLE = """
:root { color-scheme: light dark; --fg:#111; --muted:#5b6270; --bg:#fafafa; --card:#fff; }
@media (prefers-color-scheme: dark) {
  :root { --fg:#f2f4f8; --muted:#9aa3b2; --bg:#0f1115; --card:#171a21; }
}
* { box-sizing: border-box; }
body { margin:0; padding:32px 20px 64px; background:var(--bg); color:var(--fg);
  font:16px/1.5 -apple-system, "Segoe UI", Inter, system-ui, sans-serif; }
header { max-width:1100px; margin:0 auto 32px; }
h1 { font-size:28px; margin:0 0 8px; letter-spacing:-0.02em; }
p { color:var(--muted); margin:0; max-width:60ch; }
section { max-width:1100px; margin:0 auto 36px; }
h2 { font-size:14px; text-transform:uppercase; letter-spacing:0.08em;
  color:var(--muted); font-weight:600; margin:0 0 12px; }
.grid { display:grid; gap:16px; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); }
figure { margin:0; background:var(--card); border-radius:14px; overflow:hidden;
  box-shadow:0 1px 2px rgb(0 0 0 / 0.08), 0 8px 24px rgb(0 0 0 / 0.06); }
img { display:block; width:100%; height:auto; }
figcaption { font-size:12px; color:var(--muted); padding:8px 12px; }
"""


def _groups(files: list[Path]) -> dict[str, list[Path]]:
    groups: dict[str, list[Path]] = {}
    for path in files:
        groups.setdefault(path.parent.name, []).append(path)
    return groups


def build_page(pngs: list[Path], *, root: Path) -> str:
    cards = []
    for path in pngs:
        rel = html.escape(path.relative_to(root).as_posix())
        name = html.escape(path.stem)
        cards.append(
            f'<figure><a href="{rel}"><img src="{rel}" alt="{name}" loading="lazy" '
            f'width="1080" height="1350"></a><figcaption>{name}</figcaption></figure>'
        )
    return (
        "<!doctype html>\n<html lang=\"ru\">\n<head>\n<meta charset=\"utf-8\">\n"
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{TITLE}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n"
        "<header><h1>Примеры каруселей</h1>"
        "<p>Карточки 1080×1350 из заметок: обложка, смысловые блоки и финал с призывом. "
        "Три шаблона — минимализм, «заметки» и тёмный.</p></header>\n"
        f'<section><div class="grid">{"".join(cards)}</div></section>\n'
        "</body>\n</html>\n"
    )


def main(argv: list[str]) -> int:
    folder = Path(argv[1]) if len(argv) > 1 else Path("docs/gallery")
    if not folder.is_dir():
        print(f"нет папки {folder}", file=sys.stderr)
        return 1
    pngs = sorted(p for p in folder.rglob("*.png") if p.name != "index.html")
    if not pngs:
        print(f"в {folder} нет png", file=sys.stderr)
        return 1
    (folder / "index.html").write_text(build_page(pngs, root=folder), encoding="utf-8")
    print(f"готово: {folder / 'index.html'}, картинок {len(pngs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
