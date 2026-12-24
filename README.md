# CachyOS Minimal GRUB Theme

![CachyOS Minimal GRUB Theme — all 7 variants](previews/hero.png)

This is a minimal GRUB theme for CachyOS. It gives you a calm, flat, and clean boot screen with a few simple variants to pick from.

## Variants

| Variant | Style | Preview |
| --- | --- | --- |
| **obsidian** | Matte charcoal with muted CachyOS teal | ![Obsidian](previews/cachy-obsidian.png) |
| **amoled** | Pure `#000000` for OLED screens | ![AMOLED](previews/cachy-amoled.png) |
| **ember** | Warm charcoal-umber with terracotta-red | ![Ember](previews/cachy-ember.png) |
| **slate** | Cool blue-grey with soft cyan | ![Slate](previews/cachy-slate.png) |
| **sage** | Deep forest charcoal with calm emerald-teal | ![Sage](previews/cachy-sage.png) |
| **paper** | Cool off-white with crisp teal accents | ![Paper](previews/cachy-paper.png) |
| **linen** | Warm cream parchment with ochre-amber | ![Linen](previews/cachy-linen.png) |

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

## Requirements

On CachyOS or Arch:

```bash
sudo pacman -S python python-pillow librsvg grub
```

For fonts, you can stick with the default JetBrains Mono Nerd Font, switch to Noto Sans (`--font noto`), or use Terminus (`--font terminus`, install `terminus-font`).

> **Heads up on fonts:** GRUB 2 only renders 1-bit bitmap fonts with no grayscale antialiasing, so menu text won't look as smooth as your desktop. The build script turns on autohinting and snaps sizes to even pixels to keep things as sharp as GRUB allows.

## Disclaimer

The CachyOS name and logo are trademarks/assets of the [CachyOS](https://cachyos.org/) project. This is an unofficial community theme and is not affiliated with or endorsed by the CachyOS team.

## License

MIT — check [LICENSE](LICENSE) for details.
