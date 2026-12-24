# CachyOS Minimal GRUB Theme

![CachyOS Minimal GRUB Theme — all 7 variants (real UEFI QEMU captures)](previews/hero.png)

I built this because most CachyOS GRUB themes are a bit too flashy for a bootloader. If you just want something calm, flat, and clean to look at for a few seconds before booting, this is for you.

Every preview image in this repo is a real UEFI QEMU capture from GRUB 2—no mockups.

## Variants

| Variant | Mode | Style | Preview |
| --- | --- | --- | --- |
| **obsidian** | Dark | Matte charcoal with muted CachyOS teal | ![Obsidian](previews/cachy-obsidian.png) |
| **amoled** | Dark | Pure `#000000` for OLED screens | ![AMOLED](previews/cachy-amoled.png) |
| **ember** | Dark | Warm charcoal-umber with terracotta-red | ![Ember](previews/cachy-ember.png) |
| **slate** | Dark | Cool blue-grey with soft cyan | ![Slate](previews/cachy-slate.png) |
| **sage** | Dark | Deep forest charcoal with calm emerald-teal | ![Sage](previews/cachy-sage.png) |
| **paper** | Light | Cool off-white with crisp teal accents | ![Paper](previews/cachy-paper.png) |
| **linen** | Light | Warm cream parchment with ochre-amber | ![Linen](previews/cachy-linen.png) |

## Features

- **Made for CachyOS:** Features the flat CachyOS logo above your boot list, a subtle `cachyos loader` mark in the corner, and an optional background watermark.
- **Clean monochrome icons:** Includes over 90 icons covering CachyOS kernels, Snapper and Btrfs snapshots, major Linux distros, Windows, macOS, UEFI, and power options. All icons are regular PNG files (no symlinks), so FAT32 EFI partitions work fine.
- **Fits your screen:** Automatically detects your display resolution, including ultrawide and super-ultrawide monitors. Use a preset (`1080p`, `1200p`, `1440p`, `4k`, `uw1080`, `uw1440`, `uw1600`, `suw1440`) or pass any `WxH` you need.
- **Easy to tweak:** Pick your accent color (`--accent`), background style (`solid`, `dots`, or `grid`), and timeout display (`bar`, `text`, or `none`).
- **Stays tidy:** Shows a thin hairline timeout bar instead of GRUB's usual thick block, fits 11 entries cleanly at `1920x1200`, and only shows a slim scrollbar when your menu gets longer.

## Install

Clone the repo and run the installer with no flags for an interactive menu:

```bash
git clone https://github.com/rmia46/cachyos-minimal-grub-theme.git
cd cachyos-minimal-grub-theme
sudo ./install.sh
```

Or pass your choices directly:

```bash
sudo ./install.sh --variant obsidian
sudo ./install.sh --variant ember --bg-style grid
sudo ./install.sh --variant linen --timeout-style text
sudo ./install.sh --variant amoled --accent "#7aa2f7"
sudo ./install.sh --variant slate --resolution 1440p
sudo ./install.sh --variant sage --resolution uw1440
sudo ./install.sh --variant paper --font terminus --no-watermark --bg-style solid
```

Want to check what will happen first? Run a dry run without touching `/etc/default/grub` or `/boot`:

```bash
./install.sh --variant amoled --dry-run
```

To remove the theme later:

```bash
sudo ./install.sh --uninstall
```

## Preview Without Rebooting

Test any variant directly in UEFI QEMU before installing it:

```bash
# Save a screenshot
./scripts/preview-qemu.sh --variant amoled --resolution 1200p

# Check how scrolling looks with 15 entries
./scripts/preview-qemu.sh --variant obsidian --many-entries

# Open a live QEMU window
./scripts/preview-qemu.sh --variant obsidian --live

# Regenerate the hero contact sheet
python3 scripts/make-hero.py
```

If you want to run live previews, install `qemu-desktop`, `edk2-ovmf`, `xorriso`, and `mtools`.

## Requirements

On CachyOS or Arch:

```bash
sudo pacman -S python python-pillow librsvg grub
```

For fonts, you can stick with the default JetBrains Mono Nerd Font, switch to Noto Sans (`--font noto`), or use Terminus (`--font terminus`, install `terminus-font`).

> **Heads up on fonts:** GRUB 2 only renders 1-bit bitmap fonts with no grayscale antialiasing, so menu text won't look as smooth as your desktop. The build script turns on autohinting and snaps sizes to even pixels to keep things as sharp as GRUB allows.

## License

MIT — check [LICENSE](LICENSE) for details.
