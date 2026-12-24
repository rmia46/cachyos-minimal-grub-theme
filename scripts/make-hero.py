#!/usr/bin/env python3
"""Composite real UEFI QEMU screenshots into a clean hero contact sheet."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PREVIEWS = ROOT / "previews"

FONT_REG = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
FONT_MED = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Medium.ttf"
FALLBACK = "/usr/share/fonts/noto/NotoSans-Regular.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FALLBACK, size)


def draw_card(
    canvas: Image.Image,
    img_path: Path,
    label: str,
    subtitle: str,
    box: tuple[int, int, int, int],
    radius: int = 10,
) -> None:
    x, y, w, h = box
    draw = ImageDraw.Draw(canvas)
    src = Image.open(img_path).convert("RGB")
    resized = src.resize((w, h), Image.Resampling.LANCZOS)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    canvas.paste(resized, (x, y), mask)

    draw.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=radius, outline=(46, 54, 64), width=2)

    font_label = load_font(FONT_MED, 17)
    font_sub = load_font(FONT_REG, 13)
    draw.text((x + 4, y + h + 11), label, font=font_label, fill=(221, 227, 234))
    lb = draw.textbbox((0, 0), label, font=font_label)
    draw.text((x + 4 + (lb[2] - lb[0]) + 12, y + h + 14), subtitle, font=font_sub, fill=(104, 114, 128))


def main() -> None:
    W, H = 2400, 1260
    PAD = 68
    GAP = 30
    canvas = Image.new("RGB", (W, H), (10, 12, 15))
    draw = ImageDraw.Draw(canvas)

    # Subtle header
    f_title = load_font(FONT_MED, 34)
    f_meta = load_font(FONT_REG, 17)
    draw.text((PAD, 44), "cachyos minimal grub theme", font=f_title, fill=(226, 230, 236))
    meta = "7 variants (5 dark · 2 light) · monochrome icons · real UEFI QEMU captures"
    mb = draw.textbbox((0, 0), meta, font=f_meta)
    draw.text((W - PAD - (mb[2] - mb[0]), 56), meta, font=f_meta, fill=(108, 118, 132))
    draw.rectangle([PAD, 106, W - PAD, 107], fill=(32, 38, 46))

    # Top row: 3 distinct dark anchors (obsidian, amoled, ember)
    top_y = 148
    top_w = (W - PAD * 2 - GAP * 2) // 3
    top_h = int(round(top_w * (1200 / 1920)))
    draw_card(canvas, PREVIEWS / "cachy-obsidian.png", "obsidian", "matte charcoal · teal", (PAD, top_y, top_w, top_h))
    draw_card(canvas, PREVIEWS / "cachy-amoled.png", "amoled", "pure #000000 · oled", (PAD + top_w + GAP, top_y, top_w, top_h))
    draw_card(canvas, PREVIEWS / "cachy-ember.png", "ember", "warm umber · terracotta", (PAD + (top_w + GAP) * 2, top_y, top_w, top_h))

    # Bottom row: 4 variants (slate, sage, paper, linen)
    bot_y = top_y + top_h + 78
    bot_w = (W - PAD * 2 - GAP * 3) // 4
    bot_h = int(round(bot_w * (1200 / 1920)))
    draw_card(canvas, PREVIEWS / "cachy-slate.png", "slate", "cool blue-grey", (PAD, bot_y, bot_w, bot_h))
    draw_card(canvas, PREVIEWS / "cachy-sage.png", "sage", "forest charcoal", (PAD + bot_w + GAP, bot_y, bot_w, bot_h))
    draw_card(canvas, PREVIEWS / "cachy-paper.png", "paper", "cool light", (PAD + (bot_w + GAP) * 2, bot_y, bot_w, bot_h))
    draw_card(canvas, PREVIEWS / "cachy-linen.png", "linen", "warm cream light", (PAD + (bot_w + GAP) * 3, bot_y, bot_w, bot_h))

    out = PREVIEWS / "hero.png"
    canvas.save(out, optimize=True)
    print(f"Generated {out} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
