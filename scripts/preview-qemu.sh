#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VARIANT="obsidian"
RESOLUTION="1200p"
FONT_PROFILE="jetbrains"
BG_STYLE="auto"
TIMEOUT_STYLE="bar"
ACCENT=""
NO_WATERMARK=0
OUT_PNG=""
LIVE=0
MANY_ENTRIES=0

usage() {
  cat <<EOF
Preview a CachyOS Minimal GRUB theme in real UEFI QEMU (no changes to /boot).

Usage:
  ./scripts/preview-qemu.sh [options]

Options:
  -v, --variant <name>        Variant: obsidian | amoled | ember | slate | sage | paper | linen (default: obsidian)
  -r, --resolution <res>      Preset or WxH (default: 1200p)
  -f, --font <profile>        Font profile: jetbrains | noto | terminus (default: jetbrains)
      --bg-style <style>      Background style: auto | solid | dots | grid (default: auto)
      --timeout-style <style> Timeout indicator: bar | text | none (default: bar)
      --accent <#rrggbb>      Override accent color (e.g. #cf6f62)
      --no-watermark          Omit background watermark
      --no-dots               Alias for --bg-style solid
      --many-entries          Populate 15 entries to test scrolling/overflow
      --live                Open an interactive QEMU window instead of capturing a PNG
  -o, --output <path>       Output PNG path (default: previews/cachy-<variant>.png)
  -h, --help                Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -v|--variant) VARIANT="${2:-}"; shift 2 ;;
    -r|--resolution) RESOLUTION="${2:-}"; shift 2 ;;
    -f|--font) FONT_PROFILE="${2:-}"; shift 2 ;;
    --bg-style) BG_STYLE="${2:-}"; shift 2 ;;
    --timeout-style) TIMEOUT_STYLE="${2:-}"; shift 2 ;;
    --accent) ACCENT="${2:-}"; shift 2 ;;
    --no-watermark) NO_WATERMARK=1; shift ;;
    --no-dots) BG_STYLE="solid"; shift ;;
    --many-entries) MANY_ENTRIES=1; shift ;;
    --live) LIVE=1; shift ;;
    -o|--output) OUT_PNG="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

for tool in qemu-system-x86_64 grub-mkrescue xorriso mformat python3; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing required tool: $tool" >&2
    exit 1
  fi
done

OVMF_CODE=""
for p in /usr/share/edk2/x64/OVMF_CODE.4m.fd /usr/share/OVMF/x64/OVMF_CODE.fd /usr/share/edk2-ovmf/x64/OVMF_CODE.fd; do
  if [[ -f "$p" ]]; then
    OVMF_CODE="$p"
    break
  fi
done
if [[ -z "$OVMF_CODE" ]]; then
  echo "Could not find OVMF firmware (OVMF_CODE*.fd). Install edk2-ovmf." >&2
  exit 1
fi

TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMPDIR"' EXIT

BUILD_ARGS=(--variant "$VARIANT" --resolution "$RESOLUTION" --font "$FONT_PROFILE" --bg-style "$BG_STYLE" --timeout-style "$TIMEOUT_STYLE" --no-previews --out-dir "$TMPDIR/build")
if [[ -n "$ACCENT" ]]; then
  BUILD_ARGS+=(--accent "$ACCENT")
fi
if [[ $NO_WATERMARK -eq 1 ]]; then
  BUILD_ARGS+=(--no-watermark)
fi
python3 "${SCRIPT_DIR}/build.py" "${BUILD_ARGS[@]}"

THEME_NAME="cachy-${VARIANT}"
THEME_DIR="${TMPDIR}/build/${THEME_NAME}"
mkdir -p "${TMPDIR}/iso/boot/grub/themes"
cp -r "$THEME_DIR" "${TMPDIR}/iso/boot/grub/themes/"

GFXMODE="$RESOLUTION"
case "$RESOLUTION" in
  1080p) GFXMODE="1920x1080,auto" ;;
  1200p) GFXMODE="1920x1200,1920x1080,auto" ;;
  1440p) GFXMODE="2560x1440,auto" ;;
  4k)    GFXMODE="3840x2160,auto" ;;
  uw1080) GFXMODE="2560x1080,1920x1080,auto" ;;
  uw1440) GFXMODE="3440x1440,2560x1440,auto" ;;
  uw1600) GFXMODE="3840x1600,2560x1440,auto" ;;
  suw1440) GFXMODE="5120x1440,3440x1440,auto" ;;
  *x*) GFXMODE="${RESOLUTION},1920x1080,auto" ;;
esac

{
  echo "set timeout=30"
  echo "set default=0"
  echo "insmod all_video"
  echo "insmod gfxterm"
  echo "insmod png"
  echo "set gfxmode=${GFXMODE}"
  for pf2 in "${THEME_DIR}"/*.pf2; do
    echo "loadfont /boot/grub/themes/${THEME_NAME}/$(basename "$pf2")"
  done
  echo "terminal_output gfxterm"
  echo "set theme=/boot/grub/themes/${THEME_NAME}/theme.txt"
  echo ""
  echo 'menuentry "CachyOS" --class cachyos { echo "Booting CachyOS..." }'
  echo 'menuentry "CachyOS (linux-cachyos-lts)" --class cachyos { echo "Booting LTS..." }'
  echo 'menuentry "Windows Boot Manager" --class windows { echo "Booting Windows..." }'
  echo 'menuentry "Arch Linux" --class arch { echo "Booting Arch..." }'
  echo 'menuentry "Fedora Workstation" --class fedora { echo "Booting Fedora..." }'
  if [[ $MANY_ENTRIES -eq 1 ]]; then
    echo 'menuentry "CachyOS Snapshot #42 (2026-12-24)" --class recovery { echo "Snapshot 42" }'
    echo 'menuentry "CachyOS Snapshot #41 (2026-12-23)" --class recovery { echo "Snapshot 41" }'
    echo 'menuentry "Ubuntu" --class ubuntu { echo "Ubuntu" }'
    echo 'menuentry "Debian" --class debian { echo "Debian" }'
    echo 'menuentry "NixOS" --class nixos { echo "NixOS" }'
    echo 'menuentry "openSUSE Tumbleweed" --class opensuse { echo "openSUSE" }'
    echo 'menuentry "Memory Test (memtest86+)" --class memtest { echo "Memtest" }'
    echo 'menuentry "Reboot" --class restart { reboot }'
    echo 'menuentry "Shutdown" --class shutdown { halt }'
  fi
  echo 'menuentry "UEFI Firmware Settings" --class efi { echo "Firmware..." }'
} > "${TMPDIR}/iso/boot/grub/grub.cfg"

ISO_PATH="${TMPDIR}/preview.iso"
grub-mkrescue -o "$ISO_PATH" "${TMPDIR}/iso" 2>/dev/null

if [[ $LIVE -eq 1 ]]; then
  exec qemu-system-x86_64 -m 512 -vga std \
    -drive "if=pflash,format=raw,readonly=on,file=${OVMF_CODE}" \
    -cdrom "$ISO_PATH"
fi

if [[ -z "$OUT_PNG" ]]; then
  OUT_PNG="${SCRIPT_DIR}/previews/${THEME_NAME}.png"
fi
mkdir -p "$(dirname "$OUT_PNG")"

python3 - "$OVMF_CODE" "$ISO_PATH" "${TMPDIR}/screen.ppm" "$OUT_PNG" <<'PY'
import subprocess, sys, time
from PIL import Image

ovmf, iso, ppm, out_png = sys.argv[1:5]
proc = subprocess.Popen(
    [
        "qemu-system-x86_64",
        "-m", "512",
        "-display", "none",
        "-vga", "std",
        "-drive", f"if=pflash,format=raw,readonly=on,file={ovmf}",
        "-cdrom", iso,
        "-monitor", "stdio",
    ],
    stdin=subprocess.PIPE,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
try:
    time.sleep(6)
    proc.stdin.write(f"screendump {ppm}\n".encode())
    proc.stdin.flush()
    time.sleep(1.5)
    proc.stdin.write(b"quit\n")
    proc.stdin.flush()
    proc.wait(timeout=5)
finally:
    if proc.poll() is None:
        proc.kill()

img = Image.open(ppm)
img.save(out_png, optimize=True)
print(f"Captured {out_png} ({img.size[0]}x{img.size[1]})")
PY
