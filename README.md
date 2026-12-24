# CachyOS Minimal GRUB Theme

A calm, flat, minimalist GRUB theme built exclusively for **CachyOS**. No neon glows, no heavy wallpapers—just clean typography, the authentic CachyOS geometric mark, a permanent `cachyos loader` seal, and uniform monochrome icons beside every OS entry.

All preview images below are **real UEFI QEMU captures** from GRUB 2 itself (not mockups).

## Variants

| Variant | Description | Preview |
| --- | --- | --- |
| **obsidian** | Matte charcoal with muted CachyOS teal accent | ![Obsidian](previews/cachy-obsidian.png) |
| **amoled** | Pure `#000000` OLED-friendly canvas with muted CachyOS teal accent | ![AMOLED](previews/cachy-amoled.png) |
| **slate** | Cool matte blue-grey with desaturated cyan accent | ![Slate](previews/cachy-slate.png) |
| **sage** | Deep forest charcoal with calm emerald-teal accent | ![Sage](previews/cachy-sage.png) |
| **paper** | Warm matte off-white with ink typography and teal accent | ![Paper](previews/cachy-paper.png) |

## Features

- **CachyOS-exclusive identity**: Flat two-tone authentic CachyOS geometric logo above the menu, a permanent `cachyos loader` seal at the bottom-right, and an optional whisper-faint watermark (`--no-watermark` to disable).
- **Monochrome OS icons**: 80 PNG icons per variant (`cachyos`, `arch`, `linux`, `windows`, `macosx`, `ubuntu`, `debian`, `fedora`, `opensuse`, `manjaro`, `endeavouros`, `garuda`, `nixos`, `gentoo`, `void`, `alpine`, `linuxmint`, `pop-os`, `freebsd`, `steamos`, `android`, `efi`, `memtest`, `recovery`, `restart`, `shutdown`, and aliases). Copied as regular files (no symlinks) for FAT32 compatibility.
- **Any resolution, including ultrawide**: `install.sh` auto-detects native `WxH` from `/sys/class/drm/card*-*/modes`. Presets include `1080p`, `1200p`, `1440p`, `4k`, `uw1080` (`2560x1080`), `uw1440` (`3440x1440`), `uw1600` (`3840x1600`), and `suw1440` (`5120x1440`).
- **True 2–3px hairline timeout bar**: Transparent-padded 9-slice pixmaps bypass GRUB 2's forced `28px` minimum progress bar height so the bar stays razor-thin.
- **Compact layout & overflow scrolling**: Fits 11 full rows at `1920x1200` and reveals a subtle 2px scrollbar automatically when more entries exist (e.g. Snapper/Btrfs snapshots).
- **Exact PF2 font matching**: Reads the internal `NAME` chunk back from every generated `.pf2` font so GRUB never falls back to its built-in font.

## Install

```bash
git clone <repo-url> cachyos-minimal-grub-theme
cd cachyos-minimal-grub-theme
sudo ./install.sh --variant obsidian
```

Preview planned changes without modifying `/etc/default/grub` or `/boot`:

```bash
./install.sh --variant amoled --dry-run
```

More options:

```bash
sudo ./install.sh --variant amoled
sudo ./install.sh --variant slate --resolution 1440p
sudo ./install.sh --variant sage --resolution uw1440
sudo ./install.sh --variant paper --font noto --no-watermark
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
```

Optional preview dependencies: `qemu-desktop`, `edk2-ovmf`, `xorriso`, `mtools`.

## Build Dependencies

On CachyOS / Arch:

```bash
sudo pacman -S python python-pillow librsvg grub
```

Optional fonts: JetBrains Mono Nerd Font (default) or Noto Sans (`--font noto`) or Terminus (`--font terminus`).

> **Note on GRUB fonts:** GRUB 2's `.pf2` format is strictly 1-bit monochrome (no grayscale antialiasing). The builder uses `--force-autohint` and even pixel sizes for the cleanest possible stems.

## License

MIT — see [LICENSE](LICENSE).
