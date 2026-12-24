#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEMES_DEST="/usr/share/grub/themes"
GRUB_DEFAULT="/etc/default/grub"

if [[ -f /boot/grub/grub.cfg ]]; then
  GRUB_CFG="/boot/grub/grub.cfg"
elif [[ -f /boot/grub2/grub.cfg ]]; then
  GRUB_CFG="/boot/grub2/grub.cfg"
else
  GRUB_CFG="/boot/grub/grub.cfg"
fi

VARIANT="obsidian"
RESOLUTION="auto"
FONT_PROFILE="jetbrains"
BG_STYLE="auto"
TIMEOUT_STYLE="bar"
ACCENT=""
NO_WATERMARK=0
DRY_RUN=0
ACTION="install"
RUN_MKCONFIG=1
INTERACTIVE=0

if [[ $# -eq 0 && -t 0 ]]; then
  INTERACTIVE=1
fi

usage() {
  cat <<EOF
CachyOS Minimal GRUB Theme Installer

Usage:
  sudo ./install.sh [options]

Options:
  -v, --variant <name>        Variant: obsidian | amoled | ember | slate | sage | paper | linen (default: obsidian)
  -r, --resolution <res>      Resolution: auto | preset (1080p, 1200p, 1440p, 4k, uw1080, uw1440, uw1600, suw1440) | WxH (default: auto)
  -f, --font <profile>        Font profile: jetbrains | noto | terminus (default: jetbrains)
      --bg-style <style>      Background style: auto | solid | dots | grid (default: auto)
      --timeout-style <style> Timeout indicator: bar | text | none (default: bar)
      --accent <#rrggbb>      Override accent color (e.g. #cf6f62)
      --no-watermark          Omit the subtle CachyOS background watermark
      --no-dots               Alias for --bg-style solid
      --dry-run               Show planned actions without modifying system files
      --no-mkconfig           Skip running grub-mkconfig after updating $GRUB_DEFAULT
  -u, --uninstall             Remove installed cachy-* minimal theme entries
  -h, --help                  Show this help message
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
    --dry-run) DRY_RUN=1; shift ;;
    --no-mkconfig) RUN_MKCONFIG=0; shift ;;
    -u|--uninstall) ACTION="uninstall"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

validate_variant() {
  case "$1" in
    obsidian|amoled|ember|slate|sage|paper|linen) ;;
    *) echo "Invalid variant: '$1'. Choose obsidian, amoled, ember, slate, sage, paper, or linen." >&2; exit 1 ;;
  esac
}

validate_font() {
  case "$1" in
    jetbrains|noto|terminus) ;;
    *) echo "Invalid font profile: '$1'. Choose jetbrains, noto, or terminus." >&2; exit 1 ;;
  esac
}

validate_bg_style() {
  case "$1" in
    auto|solid|dots|grid) ;;
    *) echo "Invalid bg-style: '$1'. Choose auto, solid, dots, or grid." >&2; exit 1 ;;
  esac
}

validate_timeout_style() {
  case "$1" in
    bar|text|none) ;;
    *) echo "Invalid timeout-style: '$1'. Choose bar, text, or none." >&2; exit 1 ;;
  esac
}

validate_accent() {
  if [[ -n "$1" && ! "$1" =~ ^#[0-9a-fA-F]{6}$ ]]; then
    echo "Invalid accent: '$1'. Expected #rrggbb (e.g. #cf6f62)." >&2
    exit 1
  fi
}

check_dependencies() {
  local missing=()
  if ! command -v python3 >/dev/null 2>&1; then
    missing+=("python" "python-pillow")
  elif ! python3 -c "import PIL" >/dev/null 2>&1; then
    missing+=("python-pillow")
  fi
  command -v rsvg-convert >/dev/null 2>&1 || missing+=("librsvg")
  command -v grub-mkfont >/dev/null 2>&1 || missing+=("grub")

  if [[ ${#missing[@]} -eq 0 ]]; then
    return 0
  fi

  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] Would run: pacman -S --needed ${missing[*]}"
    return 0
  fi

  if [[ $EUID -eq 0 ]] && command -v pacman >/dev/null 2>&1; then
    echo "Installing missing dependencies: ${missing[*]}..."
    pacman -S --needed --noconfirm "${missing[@]}"
    return 0
  fi

  echo "Missing required dependencies: ${missing[*]}" >&2
  echo "Install on CachyOS/Arch: sudo pacman -S ${missing[*]}" >&2
  exit 1
}

detect_resolution() {
  local mode
  for f in /sys/class/drm/card*-*/modes; do
    [[ -r "$f" ]] || continue
    mode="$(head -n 1 "$f" 2>/dev/null || true)"
    if [[ "$mode" =~ ^[0-9]+x[0-9]+$ ]]; then
      echo "$mode"
      return 0
    fi
  done
  return 1
}

resolve_gfxmode() {
  case "$1" in
    1080p)   echo "1920x1080,auto" ;;
    1200p)   echo "1920x1200,1920x1080,auto" ;;
    1440p)   echo "2560x1440,auto" ;;
    4k)      echo "3840x2160,auto" ;;
    uw1080)  echo "2560x1080,1920x1080,auto" ;;
    uw1440)  echo "3440x1440,2560x1440,auto" ;;
    uw1600)  echo "3840x1600,2560x1440,auto" ;;
    suw1440) echo "5120x1440,3440x1440,auto" ;;
    *x*)     echo "${1},1920x1080,auto" ;;
    *)
      echo "Invalid resolution: '$1'. Use auto, a preset, or WxH (e.g. 3440x1440)." >&2
      return 1
      ;;
  esac
}

set_grub_key() {
  local key="$1"
  local value="$2"
  if grep -qE "^#?\s*${key}=" "$GRUB_DEFAULT"; then
    sed -i -E "s|^#?\s*${key}=.*|${key}=${value}|" "$GRUB_DEFAULT"
  else
    printf '\n%s=%s\n' "$key" "$value" >> "$GRUB_DEFAULT"
  fi
}

backup_grub() {
  if [[ -f "$GRUB_DEFAULT" && ! -f "${GRUB_DEFAULT}.cachy-minimal.bak" ]]; then
    cp -a "$GRUB_DEFAULT" "${GRUB_DEFAULT}.cachy-minimal.bak"
    echo "Backed up $GRUB_DEFAULT -> ${GRUB_DEFAULT}.cachy-minimal.bak"
  fi
}

if [[ $INTERACTIVE -eq 1 ]]; then
  echo "CachyOS Minimal GRUB Theme — Interactive Setup"
  echo ""
  echo "Dark variants:"
  echo "  1) obsidian  — Matte charcoal with muted teal (default)"
  echo "  2) amoled    — Pure #000000 OLED-friendly canvas"
  echo "  3) ember     — Warm charcoal-umber with terracotta-red"
  echo "  4) slate     — Cool blue-grey with desaturated cyan"
  echo "  5) sage      — Deep forest charcoal with emerald-teal"
  echo "Light variants:"
  echo "  6) paper     — Cool matte off-white with teal"
  echo "  7) linen     — Warm parchment cream with ochre-amber"
  read -r -p "Variant [1-7]: " v_choice
  case "${v_choice:-1}" in
    1) VARIANT="obsidian" ;;
    2) VARIANT="amoled" ;;
    3) VARIANT="ember" ;;
    4) VARIANT="slate" ;;
    5) VARIANT="sage" ;;
    6) VARIANT="paper" ;;
    7) VARIANT="linen" ;;
    *) echo "Invalid choice: ${v_choice}" >&2; exit 1 ;;
  esac

  echo ""
  echo "Select font:"
  echo "  1) jetbrains — JetBrains Mono (default)"
  echo "  2) terminus  — Native pixel bitmap font (requires terminus-font)"
  echo "  3) noto      — Noto Sans"
  read -r -p "Font [1-3]: " f_choice
  case "${f_choice:-1}" in
    1) FONT_PROFILE="jetbrains" ;;
    2) FONT_PROFILE="terminus" ;;
    3) FONT_PROFILE="noto" ;;
    *) echo "Invalid choice: ${f_choice}" >&2; exit 1 ;;
  esac

  echo ""
  echo "Background style:"
  echo "  1) auto  — Subtle dots (pure solid on amoled)"
  echo "  2) solid — Pure flat matte canvas"
  echo "  3) dots  — Subtle precision dot matrix"
  echo "  4) grid  — Faint hairline grid"
  read -r -p "Background [1-4]: " b_choice
  case "${b_choice:-1}" in
    1) BG_STYLE="auto" ;;
    2) BG_STYLE="solid" ;;
    3) BG_STYLE="dots" ;;
    4) BG_STYLE="grid" ;;
    *) echo "Invalid choice: ${b_choice}" >&2; exit 1 ;;
  esac

  echo ""
  echo "Timeout style:"
  echo "  1) bar  — Thin hairline progress bar (default)"
  echo "  2) text — Quiet 'booting in Ns' label"
  echo "  3) none — Hidden"
  read -r -p "Timeout [1-3]: " t_choice
  case "${t_choice:-1}" in
    1) TIMEOUT_STYLE="bar" ;;
    2) TIMEOUT_STYLE="text" ;;
    3) TIMEOUT_STYLE="none" ;;
    *) echo "Invalid choice: ${t_choice}" >&2; exit 1 ;;
  esac

  echo ""
  read -r -p "Accent override #rrggbb (Enter to keep default): " ACCENT
  read -r -p "Include subtle CachyOS watermark? [Y/n]: " wm_choice
  if [[ "${wm_choice,,}" == "n" ]]; then
    NO_WATERMARK=1
  fi

  read -r -p "Dry-run only (preview without modifying /boot)? [y/N]: " dr_choice
  if [[ "${dr_choice,,}" == "y" ]]; then
    DRY_RUN=1
  fi
  echo ""
fi

validate_variant "$VARIANT"
validate_font "$FONT_PROFILE"
validate_bg_style "$BG_STYLE"
validate_timeout_style "$TIMEOUT_STYLE"
validate_accent "$ACCENT"

if [[ "$ACTION" == "uninstall" ]]; then
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] Would remove ${THEMES_DEST}/cachy-{obsidian,amoled,ember,slate,sage,paper,linen}"
    echo "[dry-run] Would clear GRUB_THEME in ${GRUB_DEFAULT} if pointing to cachy-*"
    if [[ $RUN_MKCONFIG -eq 1 ]]; then
      echo "[dry-run] Would run: grub-mkconfig -o ${GRUB_CFG}"
    fi
    exit 0
  fi

  if [[ $EUID -ne 0 ]]; then
    echo "Please run as root (e.g., sudo ./install.sh --uninstall), or use --dry-run to preview." >&2
    exit 1
  fi

  echo "Removing CachyOS minimal GRUB themes from $THEMES_DEST..."
  for v in obsidian amoled ember slate sage paper linen; do
    rm -rf "${THEMES_DEST}/cachy-${v}"
  done

  if [[ -f "$GRUB_DEFAULT" ]] && grep -qE "^GRUB_THEME=.*cachy-(obsidian|amoled|ember|slate|sage|paper|linen)" "$GRUB_DEFAULT"; then
    backup_grub
    sed -i -E 's|^GRUB_THEME=.*|#GRUB_THEME=""|' "$GRUB_DEFAULT"
    echo "Cleared GRUB_THEME in $GRUB_DEFAULT"
  fi

  if [[ $RUN_MKCONFIG -eq 1 && -f "$GRUB_CFG" ]]; then
    grub-mkconfig -o "$GRUB_CFG"
  fi
  echo "Done."
  exit 0
fi

if [[ "$RESOLUTION" == "auto" ]]; then
  if RESOLUTION="$(detect_resolution)"; then
    echo "Auto-detected display resolution: ${RESOLUTION}"
  else
    RESOLUTION="1920x1080"
    echo "Warning: Could not auto-detect display mode from /sys/class/drm; falling back to ${RESOLUTION}." >&2
  fi
fi

GFXMODE="$(resolve_gfxmode "$RESOLUTION")"
check_dependencies

THEME_NAME="cachy-${VARIANT}"
THEME_SRC="${SCRIPT_DIR}/themes/${THEME_NAME}"
BUILD_ARGS=(--variant "$VARIANT" --resolution "$RESOLUTION" --font "$FONT_PROFILE" --bg-style "$BG_STYLE" --timeout-style "$TIMEOUT_STYLE" --no-previews)
if [[ -n "$ACCENT" ]]; then
  BUILD_ARGS+=(--accent "$ACCENT")
fi
if [[ $NO_WATERMARK -eq 1 ]]; then
  BUILD_ARGS+=(--no-watermark)
fi

if [[ $DRY_RUN -eq 1 ]]; then
  echo "[dry-run] Would run: python3 ${SCRIPT_DIR}/build.py ${BUILD_ARGS[*]}"
  echo "[dry-run] Would install ${THEME_SRC} -> ${THEMES_DEST}/${THEME_NAME}"
  echo "[dry-run] Would set GRUB_THEME=\"${THEMES_DEST}/${THEME_NAME}/theme.txt\" in ${GRUB_DEFAULT}"
  echo "[dry-run] Would set GRUB_GFXMODE=\"${GFXMODE}\" in ${GRUB_DEFAULT}"
  if [[ $RUN_MKCONFIG -eq 1 ]]; then
    echo "[dry-run] Would run: grub-mkconfig -o ${GRUB_CFG}"
  fi
  exit 0
fi

if [[ $EUID -ne 0 ]]; then
  echo "Please run as root (e.g., sudo ./install.sh --variant $VARIANT), or use --dry-run to preview." >&2
  exit 1
fi

echo "Building ${THEME_NAME} for ${RESOLUTION} (font=${FONT_PROFILE}, bg=${BG_STYLE}, timeout=${TIMEOUT_STYLE})..."
python3 "${SCRIPT_DIR}/build.py" "${BUILD_ARGS[@]}"

if [[ -n "${SUDO_USER:-}" ]]; then
  chown -R "${SUDO_USER}:${SUDO_GID:-$SUDO_USER}" "$THEME_SRC"
fi

echo "Installing ${THEME_NAME} to ${THEMES_DEST}/${THEME_NAME}..."
mkdir -p "$THEMES_DEST"
rm -rf "${THEMES_DEST}/${THEME_NAME}"
cp -r "$THEME_SRC" "${THEMES_DEST}/${THEME_NAME}"

backup_grub
set_grub_key "GRUB_THEME" "\"${THEMES_DEST}/${THEME_NAME}/theme.txt\""
set_grub_key "GRUB_GFXMODE" "\"${GFXMODE}\""
echo "Set GRUB_THEME=\"${THEMES_DEST}/${THEME_NAME}/theme.txt\""
echo "Set GRUB_GFXMODE=\"${GFXMODE}\""

if [[ $RUN_MKCONFIG -eq 1 ]]; then
  if ! command -v grub-mkconfig >/dev/null 2>&1; then
    echo "Warning: grub-mkconfig not found; regenerate ${GRUB_CFG} manually." >&2
  else
    echo "Regenerating $GRUB_CFG..."
    grub-mkconfig -o "$GRUB_CFG"
  fi
fi

echo "Installed ${THEME_NAME} (${RESOLUTION}, font=${FONT_PROFILE})."
