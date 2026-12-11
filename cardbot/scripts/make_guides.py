#!/usr/bin/env python3
"""Программная генерация видео-гайдов (R11.1): «текст → карусель», «кружок», «купить PRO».

Рисует стилизованный чат Telegram кадрами PIL и собирает клипы ffmpeg'ом в docs/guide/.
Детерминированно: одинаковый вход — одинаковые файлы. Запуск: scripts/make_guides.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "guide"
FONTS = ROOT / "assets" / "fonts"

W, H = 1080, 1080
FPS = 24
BG = (14, 17, 23)
BUBBLE_IN = (37, 46, 64)      # входящие (бот)
BUBBLE_OUT = (43, 82, 120)    # исходящие (пользователь)
TEXT = (235, 238, 242)
MUTED = (140, 148, 160)
ACCENT = (94, 159, 255)


_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u2705\u2728]")
def clean(text: str) -> str:
    return _EMOJI.sub("", text).replace("  ", " ").strip()

def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "Inter.ttf"
    return ImageFont.truetype(str(FONTS / name), size)

def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        probe = (cur + " " + word).strip()
        if draw.textlength(probe, font=fnt) <= width:
            cur = probe
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def rounded(draw: ImageDraw.ImageDraw, xy, r, fill):
    draw.rounded_rectangle(xy, radius=r, fill=fill)

class Chat:
    """Накопительная лента сообщений: каждый кадр рисует всю ленту + текущий прогресс."""

    def __init__(self, title: str):
        self.title = title
        self.events: list[tuple] = []  # ("in"|"out", текст) или ("img", path, прогресс_появления)

    def frame(self, typing: bool = False, progress: tuple[str, float] | None = None,
              reveal: float = 1.0) -> Image.Image:
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        f_title = font(40)
        f_text = font(34)
        f_small = font(26)
        # шапка чата
        d.rectangle([0, 0, W, 110], fill=(22, 26, 35))
        d.ellipse([28, 28, 82, 82], fill=ACCENT)
        d.text((44, 40), "К", font=font(34), fill=(10, 12, 16))
        d.text((104, 26), self.title, font=f_title, fill=TEXT)
        d.text((104, 72), "бот · онлайн", font=f_small, fill=MUTED)
        # лента снизу вверх; индикаторы — самое свежее, поэтому первыми от нижнего края
        y = H - 60
        if progress:
            label, frac = progress
            y -= 110
            rounded(d, [40, y, 40 + 520, y + 92], 24, BUBBLE_IN)
            d.text((66, y + 12), clean(label), font=f_small, fill=TEXT)
            d.rounded_rectangle([66, y + 52, 66 + 440, y + 68], radius=8, fill=(26, 30, 40))
            d.rounded_rectangle([66, y + 52, 66 + int(440 * frac), y + 68], radius=8, fill=ACCENT)
            y -= 28
        elif typing:
            y -= 66
            rounded(d, [40, y, 40 + 130, y + 56], 24, BUBBLE_IN)
            for i in range(3):
                d.ellipse([70 + i * 34, y + 20, 86 + i * 34, y + 36], fill=MUTED)
            y -= 28
        for ev in reversed(self.events):
            kind = ev[0]
            if kind in ("in", "out"):
                lines = wrap(d, clean(ev[1]), f_text, 640)
                bh = 28 + len(lines) * 48 + 20
                bw = int(max(d.textlength(ln, font=f_text) for ln in lines)) + 56
                x0 = W - bw - 40 if kind == "out" else 40
                y -= bh
                rounded(d, [x0, y, x0 + bw, y + bh], 24, BUBBLE_OUT if kind == "out" else BUBBLE_IN)
                for i, ln in enumerate(lines):
                    d.text((x0 + 28, y + 24 + i * 48), ln, font=f_text, fill=TEXT)
                y -= 28
            elif kind == "img":
                pic = Image.open(ev[1]).convert("RGB")
                pw = 700
                ph = int(pic.height * pw / pic.width)
                scale = ev[2] if len(ev) > 2 else 1.0
                ph_s, pw_s = int(ph * scale), int(pw * scale)
                pic_r = pic.resize((max(pw_s, 1), max(ph_s, 1)))
                y -= ph_s + 16
                x0 = 40 + (pw - pw_s) // 2
                img.paste(pic_r, (x0, y + (ph - ph_s) // 2))
                y -= 28
            if y < 130:
                break
        # лёгкая виньетка появления
        if reveal < 1.0:
            overlay = Image.new("RGB", (W, H), BG)
            img = Image.blend(overlay, img, reveal)
        return img

def write_frames(chat_frames: list[Image.Image], tmp: Path) -> None:
    for i, fr in enumerate(chat_frames):
        fr.save(tmp / f"f{i:04d}.png")

def hold(img_frames: list, frame: Image.Image, seconds: float) -> None:
    img_frames.extend([frame] * int(FPS * seconds))

def animate_in(chat: Chat, img_frames: list, ev, seconds: float = 0.35) -> None:
    steps = max(int(FPS * seconds), 1)
    for s in range(steps):
        img_frames.append(chat.frame(reveal=(s + 1) / steps))
    chat.events.append(ev)

def assemble(tmp: Path, out: Path) -> None:
    ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
    mp4 = out.with_suffix(".mp4")
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-framerate", str(FPS),
         "-i", str(tmp / "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(mp4)],
        check=True,
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(mp4),
         "-vf", ("fps=12,scale=540:-1:flags=lanczos,"
                  "split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"),
         str(out.with_suffix(".gif"))],
        check=True,
    )

def guide_text_to_carousel() -> list[Image.Image]:
    chat = Chat("Карусельщик")
    frames: list[Image.Image] = []
    hold(frames, chat.frame(), 0.5)
    animate_in(chat, frames, ("out", "Вот текст моей статьи: пять привычек, которые "
                                    "тихо съедают вашу продуктивность…"))
    hold(frames, chat.frame(), 0.6)
    frames.extend(chat.frame(typing=True) for _ in range(int(FPS * 0.9)))
    animate_in(chat, frames, ("in", "Разобрал на 5 карточек. Выбирай тему: 🌑 Тёмная"))
    hold(frames, chat.frame(), 0.7)
    animate_in(chat, frames, ("out", "🌑 Тёмная"), 0.3)
    hold(frames, chat.frame(), 0.4)
    # рендер карточек с прогрессом
    steps = int(FPS * 1.6)
    for s in range(steps):
        frames.append(chat.frame(progress=("🎨 Рисую карточки…", s / steps)))
    chat.events.append(("img", str(ROOT / "docs" / "carousel-dark.png"), 1.0))
    # появление результата с нарастанием
    for s in range(int(FPS * 0.5)):
        chat.events[-1] = ("img", str(ROOT / "docs" / "carousel-dark.png"),
                           (s + 1) / int(FPS * 0.5))
        frames.append(chat.frame())
    chat.events[-1] = ("img", str(ROOT / "docs" / "carousel-dark.png"), 1.0)
    animate_in(chat, frames, ("in", "Готово! 5 слайдов 1080×1350 — забирай ZIP или PDF 📦"))
    hold(frames, chat.frame(), 1.4)
    return frames

def guide_circle() -> list[Image.Image]:
    chat = Chat("Карусельщик")
    frames: list[Image.Image] = []
    hold(frames, chat.frame(), 0.5)
    animate_in(chat, frames, ("out", "📹 [видео 0:42] рассказываю про запуск"))
    hold(frames, chat.frame(), 0.5)
    stages = [("⏳ Скачиваю видео…", 0.5), ("🎧 Распознаю речь…", 0.9),
              ("✂️ Нарезаю по смыслу…", 0.7), ("⭕ Собираю кружок…", 0.8)]
    for label, secs in stages:
        steps = int(FPS * secs)
        for s in range(steps):
            frames.append(chat.frame(progress=(label, s / steps)))
    circle = ROOT / "docs" / "circle.png"
    chat.events.append(("img", str(circle), 1.0))
    for s in range(int(FPS * 0.5)):
        chat.events[-1] = ("img", str(circle), (s + 1) / int(FPS * 0.5))
        frames.append(chat.frame())
    chat.events[-1] = ("img", str(circle), 1.0)
    animate_in(chat, frames, ("in", "Кружок с субтитрами готов — лицо всегда в кадре 🎯"))
    hold(frames, chat.frame(), 1.4)
    return frames

def guide_pro() -> list[Image.Image]:
    chat = Chat("Карусельщик")
    frames: list[Image.Image] = []
    hold(frames, chat.frame(), 0.5)
    animate_in(chat, frames, ("out", "/start"))
    hold(frames, chat.frame(), 0.4)
    animate_in(chat, frames, ("in", "Привет! Пришли текст или видео — сделаю карусель. "
                                    "Сейчас у тебя бесплатный тариф: 3 карусели в неделю"))
    hold(frames, chat.frame(), 0.8)
    animate_in(chat, frames, ("out", "⭐ PRO — без лимитов"))
    hold(frames, chat.frame(), 0.5)
    animate_in(chat, frames, ("in", "PRO на 30 дней · 500 ⭐\nБезлимитные карусели и кружки, "
                                    "стили субтитров, свои шаблоны"))
    hold(frames, chat.frame(), 0.9)
    animate_in(chat, frames, ("out", "💫 Оплатить звёздами"))
    hold(frames, chat.frame(), 0.5)
    frames.extend(chat.frame(typing=True) for _ in range(int(FPS * 0.8)))
    animate_in(chat, frames, ("in", "✅ Оплата прошла! PRO активен до 10.01. Хороших каруселей ✨"))
    hold(frames, chat.frame(), 1.5)
    return frames

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if not shutil.which("ffmpeg"):
        print("ffmpeg не найден", file=sys.stderr)
        return 1
    guides = {
        "text-to-carousel": guide_text_to_carousel,
        "circle": guide_circle,
        "pro": guide_pro,
    }
    for name, builder in guides.items():
        frames = builder()
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            write_frames(frames, tmp)
            assemble(tmp, OUT / name)
        print(f"{name}: {len(frames)} кадров → docs/guide/{name}.mp4/.gif")
    return 0

if __name__ == "__main__":
    sys.exit(main())
