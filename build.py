#!/usr/bin/env python3
"""Build script for CachyOS Minimal GRUB theme variants."""

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Allow importing src/icons.py cleanly
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from icons import (  # noqa: E402
    ICON_ALIASES,
    ICON_SVGS,
    cachyos_logo_svg,
    cachyos_watermark_svg,
)

import re

RESOLUTIONS = {
    "1080p": (1920, 1080),
    "1200p": (1920, 1200),
    "1440p": (2560, 1440),
    "4k": (3840, 2160),
    "uw1080": (2560, 1080),
    "uw1440": (3440, 1440),
    "uw1600": (3840, 1600),
    "suw1440": (5120, 1440),
}


def parse_resolution(spec: str) -> tuple[int, int, float]:
    """Parse a preset name or arbitrary WxH string and return (width, height, scale)."""
    if spec in RESOLUTIONS:
        w, h = RESOLUTIONS[spec]
    else:
        m = re.fullmatch(r"(\d{3,5})x(\d{3,5})", spec.lower())
        if not m:
            raise ValueError(
                f"Invalid resolution '{spec}'. Use a preset ({', '.join(RESOLUTIONS)}) or WxH (e.g. 3440x1440)."
            )
        w, h = int(m.group(1)), int(m.group(2))
    scale = max(0.7, round(h / 1080.0, 3))
    return w, h, scale

FONT_PROFILES = {
    "jetbrains": {
        "family": "JetBrainsMono",
        "regular": [
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNLNerdFont-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        ],
        "medium": [
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Medium.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFontPropo-Medium.ttf",
            "/usr/share/fonts/noto/NotoSans-Medium.ttf",
        ],
        "semibold": [
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-SemiBold.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNLNerdFont-SemiBold.ttf",
            "/usr/share/fonts/noto/NotoSans-SemiBold.ttf",
        ],
    },
    "noto": {
        "family": "NotoSans",
        "regular": [
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
        "medium": [
            "/usr/share/fonts/noto/NotoSans-Medium.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
        "semibold": [
            "/usr/share/fonts/noto/NotoSans-SemiBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
    },
    "terminus": {
        "family": "Terminus",
        "regular": [
            "/usr/share/fonts/misc/ter-u18n.otb",
            "/usr/share/fonts/misc/ter-u16n.otb",
            "/usr/share/fonts/misc/ter-u18n.pcf.gz",
            "/usr/share/fonts/misc/ter-u16n.pcf.gz",
            "/usr/share/fonts/TTF/TerminusTTF-4.49.3.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        ],
        "medium": [
            "/usr/share/fonts/misc/ter-u18b.otb",
            "/usr/share/fonts/misc/ter-u16b.otb",
            "/usr/share/fonts/misc/ter-u18b.pcf.gz",
            "/usr/share/fonts/misc/ter-u16b.pcf.gz",
            "/usr/share/fonts/TTF/TerminusTTF-Bold-4.49.3.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Medium.ttf",
            "/usr/share/fonts/noto/NotoSans-Medium.ttf",
        ],
        "semibold": [
            "/usr/share/fonts/misc/ter-u18b.otb",
            "/usr/share/fonts/misc/ter-u16b.otb",
            "/usr/share/fonts/misc/ter-u18b.pcf.gz",
            "/usr/share/fonts/misc/ter-u16b.pcf.gz",
            "/usr/share/fonts/TTF/TerminusTTF-Bold-4.49.3.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-SemiBold.ttf",
            "/usr/share/fonts/noto/NotoSans-SemiBold.ttf",
        ],
    },
}

DEFAULT_FONT_PROFILE = "jetbrains"

SAMPLE_ENTRIES = [
    ("cachyos", "CachyOS"),
    ("cachyos", "CachyOS  (linux-cachyos-lts)"),
    ("windows", "Windows Boot Manager"),
    ("arch", "Arch Linux"),
    ("fedora", "Fedora Workstation"),
    ("efi", "UEFI Firmware Settings"),
    ("memtest", "Memory Test (memtest86+)"),
]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def hex_to_rgba(h: str, alpha: float) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, max(0, min(255, int(round(alpha * 255)))))


def find_font(kind: str, profile: str = DEFAULT_FONT_PROFILE) -> str:
    candidates = FONT_PROFILES[profile][kind]
    for path in candidates:
        if os.path.isfile(path):
            if profile == "terminus" and "ter-" not in path and "Terminus" not in path:
                print(
                    f"Note: terminus-font not found for {kind}; falling back to {os.path.basename(path)}. "
                    "Install with: sudo pacman -S terminus-font",
                    file=sys.stderr,
                )
            return path
    raise FileNotFoundError(f"No suitable font found for {profile}/{kind}: {candidates}")


def render_svg(svg_text: str, width: int, height: int) -> Image.Image:
    """Rasterize an SVG string to an RGBA PIL Image via rsvg-convert."""
    proc = subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height), "-f", "png"],
        input=svg_text.encode("utf-8"),
        capture_output=True,
        check=True,
    )
    return Image.open(io.BytesIO(proc.stdout)).convert("RGBA")


def build_pf2(ttf_path: str, size: int, out_path: Path, family: str) -> str:
    """Generate a crisp grid-snapped GRUB PF2 bitmap font and return its exact internal name."""
    if not out_path.exists():
        subprocess.run(
            [
                "grub-mkfont",
                "--force-autohint",
                f"--size={size}",
                f"--name={family}",
                "-o",
                str(out_path),
                ttf_path,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    # Read the exact NAME field written into the PF2 header so theme.txt always matches.
    import struct
    data = out_path.read_bytes()
    idx = data.find(b"NAME")
    if idx != -1:
        length = struct.unpack(">I", data[idx + 4 : idx + 8])[0]
        return data[idx + 8 : idx + 8 + length].rstrip(b"\x00").decode("utf-8")
    return f"{family} Regular {size}"


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 0.0,
) -> float:
    """Draw text with extra letter-spacing; returns final x coordinate."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), ch, font=font)
        x += (bbox[2] - bbox[0]) + tracking
    return x


def apply_accent_override(palette: dict, accent: str | None) -> dict:
    """Return a copy of palette with an optional validated #rrggbb accent override."""
    if not accent:
        return palette
    hex_color = accent.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color):
        raise ValueError(f"Invalid accent color '{accent}'. Expected #rrggbb (e.g. #cf6f62).")
    p = dict(palette)
    r, g, b = hex_to_rgb(hex_color)
    # Slightly darker secondary tone for the CachyOS two-tone flat mark.
    sec = f"#{max(0, int(r * 0.78)):02x}{max(0, int(g * 0.78)):02x}{max(0, int(b * 0.78)):02x}"
    p["accent"] = hex_color
    p["accent_secondary"] = sec
    p["progress_fill"] = hex_color
    p["icon_accent"] = hex_color
    return p


def make_background(
    palette: dict,
    width: int,
    height: int,
    scale: float,
    font_profile: str = DEFAULT_FONT_PROFILE,
    watermark: bool = True,
    bg_style: str = "auto",
) -> Image.Image:
    """Render the calm minimalist CachyOS matte background canvas."""
    bg = Image.new("RGBA", (width, height), hex_to_rgba(palette["bg"], 1.0))

    dots_alpha = float(palette.get("dots_alpha", 0.0))
    effective_style = bg_style
    if effective_style == "auto":
        effective_style = "dots" if dots_alpha > 0 else "solid"

    if effective_style == "dots":
        alpha = dots_alpha if dots_alpha > 0 else 0.055
        dot_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dot_layer)
        step = max(24, int(round(32 * scale)))
        dot_r = max(1, int(round(1 * scale)))
        dot_col = hex_to_rgba(palette["fg"], alpha)
        for y in range(step // 2, height, step):
            for x in range(step // 2, width, step):
                dd.ellipse([x - dot_r, y - dot_r, x + dot_r, y + dot_r], fill=dot_col)
        bg.alpha_composite(dot_layer)
    elif effective_style == "grid":
        alpha = 0.032 if not palette.get("is_light") else 0.045
        grid_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grid_layer)
        step = max(48, int(round(64 * scale)))
        grid_col = hex_to_rgba(palette["fg"], alpha)
        for y in range(0, height, step):
            gd.line([(0, y), (width, y)], fill=grid_col, width=1)
        for x in range(0, width, step):
            gd.line([(x, 0), (x, height)], fill=grid_col, width=1)
        bg.alpha_composite(grid_layer)

    if watermark:
        # Whisper-faint oversized CachyOS geometric watermark on far right
        wm_h = int(round(height * 0.72))
        wm_w = int(round(wm_h * (19.2 / 18.0)))
        wm_svg = cachyos_watermark_svg(palette["fg"], palette["watermark_alpha"])
        wm_img = render_svg(wm_svg, wm_w, wm_h)
        wm_x = int(width * 0.72) if (width / height) > 2.0 else int(width * 0.67)
        bg.alpha_composite(wm_img, (wm_x, int((height - wm_h) * 0.50)))

    # Editorial left margin anchor
    margin_x = int(round(width * 0.16))
    brand_y = int(round(height * 0.165))

    # Authentic flat minimalist CachyOS logo mark
    logo_h = int(round(46 * scale))
    logo_w = int(round(logo_h * (19.2 / 18.0)))
    logo_svg = cachyos_logo_svg(palette["accent"], palette["accent_secondary"], opacity=0.96)
    logo_img = render_svg(logo_svg, logo_w, logo_h)
    bg.alpha_composite(logo_img, (margin_x, brand_y))

    draw = ImageDraw.Draw(bg)

    # Tracked lowercase brand wordmark beside logo
    font_brand = ImageFont.truetype(find_font("medium", font_profile), int(round(26 * scale)))
    font_sub = ImageFont.truetype(find_font("regular", font_profile), int(round(13 * scale)))
    font_hint = ImageFont.truetype(find_font("regular", font_profile), int(round(13 * scale)))

    word_x = margin_x + logo_w + int(round(18 * scale))
    word_y = brand_y + int(round(5 * scale))
    draw_tracked_text(
        draw,
        (word_x, word_y),
        "cachyos",
        font_brand,
        hex_to_rgba(palette["fg"], 0.94),
        tracking=2.4 * scale,
    )

    # Subtle hairline divider below logo + wordmark
    divider_y = brand_y + logo_h + int(round(26 * scale))
    divider_w = int(round(36 * scale))
    divider_h = max(1, int(round(2 * scale)))
    draw.rectangle(
        [margin_x, divider_y, margin_x + divider_w, divider_y + divider_h - 1],
        fill=hex_to_rgba(palette["accent"], 0.85),
    )

    # Subtle bottom-left keybind hints & bottom-right edition label
    hint_y = int(round(height * 0.89))
    hint_color = hex_to_rgba(palette["fg_muted"], 0.82)
    hint_sep_color = hex_to_rgba(palette["fg_subtle"], 0.9)

    hints = ["↑↓ select", "enter boot", "e edit", "c console"]
    cx = margin_x
    for idx, part in enumerate(hints):
        draw.text((cx, hint_y), part, font=font_hint, fill=hint_color)
        bbox = draw.textbbox((0, 0), part, font=font_hint)
        cx += bbox[2] - bbox[0]
        if idx < len(hints) - 1:
            sep = "   ·   "
            draw.text((cx, hint_y), sep, font=font_hint, fill=hint_sep_color)
            sb = draw.textbbox((0, 0), sep, font=font_hint)
            cx += sb[2] - sb[0]

    right_edge = int(round(width * 0.84))
    tag = "cachyos loader"
    tb = draw.textbbox((0, 0), tag, font=font_sub)
    draw.text(
        (right_edge - (tb[2] - tb[0]), hint_y),
        tag,
        font=font_sub,
        fill=hex_to_rgba(palette["fg_muted"], 0.85),
    )

    return bg


def make_selection_slices(palette: dict, out_dir: Path, scale: float) -> None:
    """Create 9-slice GRUB selection highlight with crisp left accent bar."""
    h = int(round(42 * scale))
    bar_w = max(2, int(round(3 * scale)))
    pad_w = int(round(10 * scale))
    r = max(2, int(round(4 * scale)))

    fill_col = hex_to_rgba(palette["select_bg"], palette["select_bg_alpha"])
    accent_col = hex_to_rgba(palette["accent"], 0.98)

    # West slice: solid left accent bar + subtle fill behind padding
    w_img = Image.new("RGBA", (bar_w + pad_w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(w_img)
    wd.rectangle([0, 0, bar_w + pad_w - 1, h - 1], fill=fill_col)
    wd.rectangle([0, int(round(5 * scale)), bar_w - 1, h - 1 - int(round(5 * scale))], fill=accent_col)
    w_img.save(out_dir / "select_w.png")

    # Center slice: stretched horizontal fill
    c_img = Image.new("RGBA", (8, h), fill_col)
    c_img.save(out_dir / "select_c.png")

    # East slice: softly rounded right edge
    e_img = Image.new("RGBA", (pad_w, h), (0, 0, 0, 0))
    ed = ImageDraw.Draw(e_img)
    ed.rounded_rectangle([-r * 2, 0, pad_w - 1, h - 1], radius=r, fill=fill_col)
    e_img.save(out_dir / "select_e.png")


def make_scrollbar_slices(palette: dict, out_dir: Path, scale: float) -> int:
    """Create a whisper-thin minimalist scrollbar thumb (GRUB hides it unless entries overflow)."""
    sb_w = max(6, int(round(6 * scale)))
    thumb_w = max(2, int(round(2 * scale)))
    x0 = (sb_w - thumb_w) // 2
    col = hex_to_rgba(palette["fg_subtle"], 0.85)
    cap_h = max(2, thumb_w)

    # North cap
    n_img = Image.new("RGBA", (sb_w, cap_h), (0, 0, 0, 0))
    ImageDraw.Draw(n_img).rectangle([x0, 0, x0 + thumb_w - 1, cap_h - 1], fill=col)
    n_img.save(out_dir / "scrollbar_thumb_n.png")

    # Center stretch
    c_img = Image.new("RGBA", (sb_w, 8), (0, 0, 0, 0))
    ImageDraw.Draw(c_img).rectangle([x0, 0, x0 + thumb_w - 1, 7], fill=col)
    c_img.save(out_dir / "scrollbar_thumb_c.png")

    # South cap
    s_img = Image.new("RGBA", (sb_w, cap_h), (0, 0, 0, 0))
    ImageDraw.Draw(s_img).rectangle([x0, 0, x0 + thumb_w - 1, cap_h - 1], fill=col)
    s_img.save(out_dir / "scrollbar_thumb_s.png")

    return sb_w


def make_icons(palette: dict, out_dir: Path, scale: float) -> None:
    """Render monochrome OS & system icons (copied aliases for FAT32 compatibility)."""
    icons_dir = out_dir / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    size = int(round(22 * scale))

    rendered: dict[str, Path] = {}
    for name, template in ICON_SVGS.items():
        svg = template.format(color=palette["icon"], accent=palette["icon_accent"])
        img = render_svg(svg, size, size)
        dest = icons_dir / f"{name}.png"
        img.save(dest)
        rendered[name] = dest

    for alias, target in ICON_ALIASES.items():
        if target in rendered:
            shutil.copy2(rendered[target], icons_dir / f"{alias}.png")


def make_progress_slices(palette: dict, out_dir: Path, scale: float) -> int:
    """Create a true razor-thin pill hairline progress bar.

    GRUB 2's progress_bar enforces a minimum height (~28px at 1080p/1200p) even when
    show_text=false, stretching thinner pixmaps vertically into a thick block. Padding the
    9-slice pixmaps with transparent pixels above and below keeps the visible bar genuinely
    2-3px thin with zero vertical stretching.
    """
    box_h = max(28, int(round(28 * scale)))
    line_h = max(2, int(round(3 * scale)))
    ss = 4
    cap_w = max(2, line_h)
    r = line_h / 2.0
    y0 = (box_h - line_h) / 2.0

    def save_bar(prefix: str, color: tuple[int, int, int, int]) -> None:
        pill_w = cap_w * 2 + 8
        hi = Image.new("RGBA", (pill_w * ss, box_h * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(hi)
        d.rounded_rectangle(
            [0, int(round(y0 * ss)), pill_w * ss - 1, int(round((y0 + line_h) * ss)) - 1],
            radius=int(round(r * ss)),
            fill=color,
        )
        lo = hi.resize((pill_w, box_h), Image.Resampling.LANCZOS)
        lo.crop((0, 0, cap_w, box_h)).save(out_dir / f"{prefix}_w.png")
        lo.crop((cap_w, 0, cap_w + 8, box_h)).save(out_dir / f"{prefix}_c.png")
        lo.crop((cap_w + 8, 0, pill_w, box_h)).save(out_dir / f"{prefix}_e.png")

    track_col = hex_to_rgba(palette["progress_track"], 0.90)
    fill_col = hex_to_rgba(palette["progress_fill"], 0.95)
    save_bar("progress_bar", track_col)
    save_bar("progress_highlight", fill_col)
    return box_h


def write_theme_txt(
    palette: dict,
    out_dir: Path,
    scale: float,
    font_item: str,
    font_selected: str,
    font_small: str,
    bar_height: int,
    sb_width: int,
    timeout_style: str = "bar",
) -> None:
    """Generate clean GRUB theme.txt with exact PF2 font names and fullscreen terminal."""
    item_height = int(round(42 * scale))
    item_spacing = int(round(4 * scale))
    item_padding = int(round(8 * scale))
    icon_size = int(round(22 * scale))
    icon_space = int(round(14 * scale))

    timeout_block = ""
    if timeout_style == "bar":
        timeout_block = f"""
+ progress_bar {{
  id = "__timeout__"
  left = 16%
  top = 84%
  width = 68%
  height = {bar_height}
  show_text = false
  font = "{font_small}"
  bar_style = "progress_bar_*.png"
  highlight_style = "progress_highlight_*.png"
}}
"""
    elif timeout_style == "text":
        timeout_block = f"""
+ label {{
  id = "__timeout__"
  left = 16%
  top = 84%
  width = 68%
  align = "left"
  text = "booting in %ds"
  color = "{palette['fg_muted']}"
  font = "{font_small}"
}}
"""

    theme_txt = f"""# {palette['name']}
# {palette['description']}

title-text: ""
desktop-image: "background.png"
desktop-color: "{palette['bg']}"
terminal-font: "{font_small}"
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"

+ boot_menu {{
  left = 16%
  top = 29%
  width = 68%
  height = 52%

  item_font = "{font_item}"
  item_color = "{palette['fg_muted']}"
  selected_item_font = "{font_selected}"
  selected_item_color = "{palette['fg']}"

  item_height = {item_height}
  item_padding = {item_padding}
  item_spacing = {item_spacing}

  icon_width = {icon_size}
  icon_height = {icon_size}
  item_icon_space = {icon_space}

  selected_item_pixmap_style = "select_*.png"
  scrollbar = true
  scrollbar_width = {sb_width}
  scrollbar_thumb = "scrollbar_thumb_*.png"
}}
{timeout_block}"""
    (out_dir / "theme.txt").write_text(theme_txt, encoding="utf-8")


def render_preview(
    palette: dict,
    bg_img: Image.Image,
    icons_dir: Path,
    out_path: Path,
    width: int,
    height: int,
    scale: float,
    font_profile: str = DEFAULT_FONT_PROFILE,
) -> None:
    """Render a faithful mockup preview of the GRUB boot screen."""
    canvas = bg_img.copy()
    draw = ImageDraw.Draw(canvas)

    menu_left = int(round(width * 0.16))
    menu_top = int(round(height * 0.29))
    menu_width = int(round(width * 0.68))

    item_height = int(round(42 * scale))
    item_spacing = int(round(4 * scale))
    icon_size = int(round(22 * scale))
    icon_space = int(round(14 * scale))
    bar_w = max(2, int(round(3 * scale)))
    pad_left = int(round(16 * scale))
    r = max(2, int(round(4 * scale)))

    font_item = ImageFont.truetype(find_font("regular", font_profile), max(14, int(round(16 * scale)) // 2 * 2))
    font_sel = ImageFont.truetype(find_font("semibold", font_profile), max(14, int(round(16 * scale)) // 2 * 2))

    selected_idx = 0
    for idx, (icon_name, label) in enumerate(SAMPLE_ENTRIES):
        y = menu_top + idx * (item_height + item_spacing)
        is_sel = idx == selected_idx

        if is_sel:
            row_overlay = Image.new("RGBA", (menu_width, item_height), (0, 0, 0, 0))
            rd = ImageDraw.Draw(row_overlay)
            rd.rounded_rectangle(
                [0, 0, menu_width - 1, item_height - 1],
                radius=r,
                fill=hex_to_rgba(palette["select_bg"], palette["select_bg_alpha"]),
            )
            rd.rectangle(
                [0, int(round(6 * scale)), bar_w - 1, item_height - 1 - int(round(6 * scale))],
                fill=hex_to_rgba(palette["accent"], 0.98),
            )
            canvas.alpha_composite(row_overlay, (menu_left, y))

        icon_path = icons_dir / f"{icon_name}.png"
        if icon_path.exists():
            icon_img = Image.open(icon_path).convert("RGBA")
            if not is_sel and icon_name != "cachyos":
                # Slightly dim unselected icons for calm hierarchy
                alpha = icon_img.getchannel("A").point(lambda a: int(a * 0.72))
                icon_img.putalpha(alpha)
            elif not is_sel and icon_name == "cachyos":
                alpha = icon_img.getchannel("A").point(lambda a: int(a * 0.78))
                icon_img.putalpha(alpha)
            ix = menu_left + pad_left
            iy = y + (item_height - icon_size) // 2
            canvas.alpha_composite(icon_img, (ix, iy))

        tx = menu_left + pad_left + icon_size + icon_space
        font = font_sel if is_sel else font_item
        color = hex_to_rgba(palette["fg"], 0.98) if is_sel else hex_to_rgba(palette["fg_muted"], 0.92)
        bbox = draw.textbbox((0, 0), "Ag", font=font)
        text_h = bbox[3] - bbox[1]
        ty = y + (item_height - text_h) // 2 - bbox[1]
        draw.text((tx, ty), label, font=font, fill=color)

    # Progress bar preview (62% elapsed, ultra-thin smooth pill hairline)
    bar_y = int(round(height * 0.85))
    bar_h = max(2, int(round(2 * scale)))
    bar_r = max(1, bar_h // 2)
    draw.rounded_rectangle(
        [menu_left, bar_y, menu_left + menu_width, bar_y + bar_h - 1],
        radius=bar_r,
        fill=hex_to_rgba(palette["progress_track"], 0.85),
    )
    draw.rounded_rectangle(
        [menu_left, bar_y, menu_left + int(round(menu_width * 0.62)), bar_y + bar_h - 1],
        radius=bar_r,
        fill=hex_to_rgba(palette["progress_fill"], 0.92),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, optimize=True)


def build_variant(
    variant: str,
    palette: dict,
    resolution: str,
    skip_previews: bool = False,
    font_profile: str = DEFAULT_FONT_PROFILE,
    watermark: bool = True,
    bg_style: str = "auto",
    timeout_style: str = "bar",
    accent: str | None = None,
    out_root: Path | None = None,
) -> None:
    palette = apply_accent_override(palette, accent)
    width, height, scale = parse_resolution(resolution)
    base_dir = out_root if out_root is not None else (ROOT / "themes")
    theme_dir = base_dir / f"cachy-{variant}"
    if theme_dir.exists():
        shutil.rmtree(theme_dir)
    theme_dir.mkdir(parents=True, exist_ok=True)

    # Fonts: snap to even pixel sizes and use --force-autohint for sharpest 1-bit PF2 stems
    family = FONT_PROFILES[font_profile]["family"]
    slug = font_profile
    item_sz = max(14, int(round(16 * scale)) // 2 * 2)
    small_sz = max(12, int(round(14 * scale)) // 2 * 2)
    font_item = build_pf2(find_font("regular", font_profile), item_sz, theme_dir / f"{slug}-regular-{item_sz}.pf2", family)
    font_selected = build_pf2(find_font("semibold", font_profile), item_sz, theme_dir / f"{slug}-semibold-{item_sz}.pf2", f"{family} SemiBold")
    font_small = build_pf2(find_font("regular", font_profile), small_sz, theme_dir / f"{slug}-regular-{small_sz}.pf2", family)

    # Assets
    bg_img = make_background(palette, width, height, scale, font_profile=font_profile, watermark=watermark, bg_style=bg_style)
    bg_img.convert("RGB").save(theme_dir / "background.png", optimize=True)
    make_selection_slices(palette, theme_dir, scale)
    sb_width = make_scrollbar_slices(palette, theme_dir, scale)
    bar_height = make_progress_slices(palette, theme_dir, scale)
    make_icons(palette, theme_dir, scale)
    write_theme_txt(palette, theme_dir, scale, font_item, font_selected, font_small, bar_height, sb_width, timeout_style=timeout_style)

    if not skip_previews:
        render_preview(
            palette,
            bg_img,
            theme_dir / "icons",
            ROOT / "previews" / f"cachy-{variant}.png",
            width,
            height,
            scale,
            font_profile=font_profile,
        )

    eff_bg = bg_style if bg_style != "auto" else ("dots" if palette.get("dots_alpha", 0) > 0 else "solid")
    print(
        f"Built {theme_dir} ({width}x{height}, font={font_profile}, "
        f"bg={eff_bg}, timeout={timeout_style}, accent={palette['accent']}, "
        f"watermark={'on' if watermark else 'off'})"
    )


def main() -> None:
    with (ROOT / "src" / "palettes.json").open(encoding="utf-8") as f:
        palettes = json.load(f)

    parser = argparse.ArgumentParser(description="Build CachyOS Minimal GRUB themes.")
    parser.add_argument(
        "--variant",
        choices=["all", *palettes.keys()],
        default="all",
        help="Which variant to build (default: all)",
    )
    parser.add_argument(
        "--resolution",
        default="1080p",
        help=f"Target display resolution: preset ({', '.join(RESOLUTIONS)}) or arbitrary WxH (e.g. 3440x1440)",
    )
    parser.add_argument(
        "--font",
        choices=list(FONT_PROFILES.keys()),
        default=DEFAULT_FONT_PROFILE,
        help=f"Font profile (default: {DEFAULT_FONT_PROFILE})",
    )
    parser.add_argument(
        "--bg-style",
        choices=["auto", "solid", "dots", "grid"],
        default="auto",
        help="Background surface style (default: auto; dots on most variants, solid on AMOLED)",
    )
    parser.add_argument(
        "--timeout-style",
        choices=["bar", "text", "none"],
        default="bar",
        help="Timeout indicator style (default: bar)",
    )
    parser.add_argument(
        "--accent",
        default=None,
        help="Override accent color as #rrggbb (e.g. #cf6f62)",
    )
    parser.add_argument(
        "--no-watermark",
        action="store_true",
        help="Omit the large subtle CachyOS background watermark",
    )
    parser.add_argument(
        "--no-dots",
        action="store_true",
        help="Alias for --bg-style solid",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output base directory (default: ./themes)",
    )
    parser.add_argument(
        "--no-previews",
        action="store_true",
        help="Skip generating mockup preview PNGs",
    )
    args = parser.parse_args()

    bg_style = "solid" if args.no_dots else args.bg_style
    selected = palettes.keys() if args.variant == "all" else [args.variant]
    for v in selected:
        build_variant(
            v,
            palettes[v],
            args.resolution,
            skip_previews=args.no_previews,
            font_profile=args.font,
            watermark=not args.no_watermark,
            bg_style=bg_style,
            timeout_style=args.timeout_style,
            accent=args.accent,
            out_root=args.out_dir,
        )


if __name__ == "__main__":
    main()
