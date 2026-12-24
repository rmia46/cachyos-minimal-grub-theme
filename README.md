# CachyOS Minimal GRUB Theme

![CachyOS Minimal GRUB Theme — all 7 variants (real UEFI QEMU captures)](previews/hero.png)

A calm, flat, minimalist GRUB theme built exclusively for **CachyOS**. No neon glows, no heavy wallpapers—just clean typography, the authentic CachyOS geometric mark, a subtle tactile dot grid (pure `#000000` on AMOLED), a permanent `cachyos loader` seal, and uniform monochrome icons beside every OS entry.

All preview images are **real UEFI QEMU captures** from GRUB 2 itself (not mockups).

## Variants

| Variant | Mode | Description | Preview |
| --- | --- | --- | --- |
| **obsidian** | Dark | Matte charcoal with muted CachyOS teal accent | ![Obsidian](previews/cachy-obsidian.png) |
| **amoled** | Dark | Pure `#000000` OLED-friendly canvas (no background dots) | ![AMOLED](previews/cachy-amoled.png) |
| **ember** | Dark | Warm charcoal-umber with muted terracotta-red accent | ![Ember](previews/cachy-ember.png) |
| **slate** | Dark | Cool matte blue-grey with desaturated cyan accent | ![Slate](previews/cachy-slate.png) |
| **sage** | Dark | Deep forest charcoal with calm emerald-teal accent | ![Sage](previews/cachy-sage.png) |
| **paper** | Light | Cool matte off-white with ink typography and teal accent | ![Paper](previews/cachy-paper.png) |
| **linen** | Light | Warm sandy cream parchment with espresso ink and ochre-amber | ![Linen](previews/cachy-linen.png) |

## Features

- **Curated customization (3 safe knobs)**: Override the accent color (`--accent #rrggbb`), pick a background texture (`--bg-style auto|solid|dots|grid`), or choose the timeout style (`--timeout-style bar|text|none`).
- **Monochrome OS & Snapper icons**: 90+ PNG icons per variant covering CachyOS kernels (`cachyos-lts`, `cachyos-bore`, `cachyos-hardened`, `cachyos-rc`, `cachyos-zen`), Snapper / `grub-btrfs` / Timeshift snapshots, major distros, Windows, macOS, UEFI, Memtest, Recovery, Reboot, and Shutdown. Copied as regular files (no symlinks) for FAT32 compatibility.
- **Any resolution, including ultrawide**: `install.sh` auto-detects native `WxH` from `/sys/class/drm/card*-*/modes`. Presets include `1080p`, `1200p`, `1440p`, `4k`, `uw1080` (`2560x1080`), `uw1440` (`3440x1440`), `uw1600` (`3840x1600`), and `suw1440` (`5120x1440`).
- **True 2–3px hairline timeout bar**: Transparent-padded 9-slice pixmaps bypass GRUB 2's forced `28px` minimum progress bar height so the bar stays razor-thin.
- **Compact layout & overflow scrolling**: Fits 11 full rows at `1920x1200` and reveals a subtle 2px scrollbar automatically when more entries exist.
- **Exact PF2 font matching**: Reads the internal `NAME` chunk back from every generated `.pf2` font so GRUB never falls back to its built-in font.

## Install

Run with no arguments for the **interactive picker** (variant, font, watermark, dot grid, optional dry-run):

```bash
git clone https://github.com/rmia46/cachyos-minimal-grub-theme.git
cd cachyos-minimal-grub-theme
sudo ./install.sh
```

Or pass flags directly:

```bash
sudo ./install.sh --variant obsidian
sudo ./install.sh --variant ember --bg-style grid
sudo ./install.sh --variant linen --timeout-style text
sudo ./install.sh --variant amoled --accent "#7aa2f7"
sudo ./install.sh --variant slate --resolution 1440p
sudo ./install.sh --variant sage --resolution uw1440
sudo ./install.sh --variant paper --font terminus --no-watermark --bg-style solid
```

Preview planned changes without modifying `/etc/default/grub` or `/boot`:

```bash
./install.sh --variant amoled --dry-run
```

Uninstall:

```bash
sudo ./install.sh --uninstall
```

## Preview in Real UEFI QEMU (No Reboot)

```bash
# Capture a screenshot PNG
./scripts/preview-qemu.sh --variant amoled --resolution 1200p

# Test scrolling with 15 entries
./scripts/preview-qemu.sh --variant obsidian --many-entries

# Open an interactive QEMU window
./scripts/preview-qemu.sh --variant obsidian --live

# Rebuild the hero contact sheet
python3 scripts/make-hero.py
```

Optional preview dependencies: `qemu-desktop`, `edk2-ovmf`, `xorriso`, `mtools`.

## Build Dependencies

On CachyOS / Arch:

```bash
sudo pacman -S python python-pillow librsvg grub
```

Optional fonts: JetBrains Mono Nerd Font (default), Noto Sans (`--font noto`), or **Terminus** (`--font terminus`, recommended for native 1-bit pixel crispness: `sudo pacman -S terminus-font`).

> **Note on GRUB fonts:** GRUB 2's `.pf2` format is strictly 1-bit monochrome (no grayscale antialiasing). The builder uses `--force-autohint` and even pixel sizes for the cleanest possible stems.

## License

MIT — see [LICENSE](LICENSE).
