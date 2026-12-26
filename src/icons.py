"""Minimalist geometric SVG definitions for CachyOS logo and OS/system icons."""

# Authentic CachyOS logo silhouette derived from org.cachyos.hello.svg
# ViewBox: 0 0 18 18
CACHYOS_MAIN_PATH = (
    "M 4.3286 1.9244 H 12.6744 L 10.5617 5.5772 H 6.0357 "
    "L 4.1498 8.8377 L 6.0619 12.1437 H 14.8905 L 12.7241 15.8893 "
    "H 4.1494 L 0.0125 8.7368 L 3.973 1.8893 Z"
)

CACHYOS_BUBBLES = [
    (16.49, 10.64, 1.38),  # large lower-right bubble
    (13.49, 7.33, 1.04),   # medium middle bubble
    (14.98, 3.59, 0.56),   # small upper bubble
]


def cachyos_logo_svg(primary: str, secondary: str, opacity: float = 1.0) -> str:
    """Return a clean flat two-tone minimalist CachyOS logo SVG."""
    bubbles_svg = "\n".join(
        f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{primary}"/>'
        for cx, cy, r in CACHYOS_BUBBLES
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.5 0 19.2 18" width="256" height="240">
  <g opacity="{opacity}">
    <path d="{CACHYOS_MAIN_PATH}" fill="{secondary}"/>
    <path d="M 3.973 1.8893 L 10.5617 5.5772 H 6.0357 L 4.1498 8.8377 L 6.0619 12.1437 L 4.1494 15.8893 L 0.0125 8.7368 L 3.973 1.8893 Z" fill="{primary}"/>
{bubbles_svg}
  </g>
</svg>
"""


def cachyos_watermark_svg(color: str, opacity: float) -> str:
    """Return a single-color whisper-faint geometric CachyOS watermark SVG."""
    bubbles_svg = "\n".join(
        f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
        for cx, cy, r in CACHYOS_BUBBLES
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.5 0 19.2 18" width="512" height="480">
  <g opacity="{opacity}">
    <path d="{CACHYOS_MAIN_PATH}" fill="{color}"/>
{bubbles_svg}
  </g>
</svg>
"""


# Monochrome 24x24 geometric icons for GRUB menu entries.
# Placeholders: {color} (primary icon stroke/fill), {accent} (used only for cachyos mark).
ICON_SVGS = {
    "cachyos": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.8 -0.8 20.0 19.6">
  <path d="{CACHYOS_MAIN_PATH}" fill="{{accent}}" opacity="0.82"/>
  <path d="M 3.973 1.8893 L 10.5617 5.5772 H 6.0357 L 4.1498 8.8377 L 6.0619 12.1437 L 4.1494 15.8893 L 0.0125 8.7368 L 3.973 1.8893 Z" fill="{{accent}}"/>
  <circle cx="16.49" cy="10.64" r="1.38" fill="{{accent}}"/>
  <circle cx="13.49" cy="7.33" r="1.04" fill="{{accent}}"/>
  <circle cx="14.98" cy="3.59" r="0.56" fill="{{accent}}"/>
</svg>""",

    "arch": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="{color}" d="M12 2.2c-.8 2.1-1.6 3.9-2.5 5.6.9.6 1.8 1.2 2.8 1.8-.9-.4-1.7-.9-2.4-1.4C8.3 11.4 6.5 14.7 3 21.3c3.1-1.7 5.6-2.8 7.8-3.1-.1-.5-.2-1-.2-1.6 0-2 .9-3.6 2-3.6s1.8 1.6 1.8 3.6c0 .6-.1 1.1-.2 1.6 2.2.4 4.7 1.4 7.8 3.1-1.3-2.5-2.5-4.7-3.6-6.8-.9-.7-1.9-1.4-3-2 1 .4 1.9.9 2.7 1.4C15.9 9.7 14 6.2 12 2.2z"/>
</svg>""",

    "linux": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="{color}" d="M12 2.5c-2.6 0-4.3 2.1-4.3 5 0 1.4.2 2.6-.4 3.8C6 13.7 4.7 15.8 5.2 18.1c.2.9 1 1.6 1.8 1.8.4.8 1.5 1.4 2.8 1.4.8 0 1.5-.3 1.9-.7h.6c.4.4 1.1.7 1.9.7 1.3 0 2.4-.6 2.8-1.4.8-.2 1.6-.9 1.8-1.8.5-2.3-.8-4.4-2.1-6.8-.6-1.2-.4-2.4-.4-3.8 0-2.9-1.7-5-4.3-5zm0 8.5c1.8 0 3.3 2 3.3 4.6 0 1.6-.5 2.7-1.4 3.3-.6-.2-1.2-.3-1.9-.3s-1.3.1-1.9.3c-.9-.6-1.4-1.7-1.4-3.3 0-2.6 1.5-4.6 3.3-4.6zm-1.6-3.7a.85.85 0 1 1 0 1.7.85.85 0 0 1 0-1.7zm3.2 0a.85.85 0 1 1 0 1.7.85.85 0 0 1 0-1.7z"/>
</svg>""",

    "windows": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3" y="3" width="8.1" height="8.1" rx="0.8" fill="{color}"/>
  <rect x="12.9" y="3" width="8.1" height="8.1" rx="0.8" fill="{color}"/>
  <rect x="3" y="12.9" width="8.1" height="8.1" rx="0.8" fill="{color}"/>
  <rect x="12.9" y="12.9" width="8.1" height="8.1" rx="0.8" fill="{color}"/>
</svg>""",

    "macosx": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="{color}" d="M16.4 12.6c0-2.2 1.8-3.3 1.9-3.4-1-1.5-2.6-1.7-3.2-1.7-1.3-.1-2.6.8-3.3.8-.7 0-1.7-.8-2.9-.8-1.5 0-2.8.9-3.6 2.2-1.5 2.7-.4 6.6 1.1 8.8.7 1.1 1.6 2.3 2.7 2.2 1.1 0 1.5-.7 2.8-.7s1.7.7 2.8.7c1.2 0 1.9-1.1 2.7-2.1.8-1.2 1.2-2.4 1.2-2.5 0 0-2.2-.9-2.2-3.5zM14.2 6c.6-.7 1-1.7.9-2.7-.9 0-1.9.6-2.5 1.3-.5.6-1 1.6-.9 2.6 1 .1 1.9-.5 2.5-1.2z"/>
</svg>""",

    "ubuntu": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="6.4" fill="none" stroke="{color}" stroke-width="2.1"/>
  <circle cx="12" cy="4.2" r="2.1" fill="{color}"/>
  <circle cx="5.2" cy="15.9" r="2.1" fill="{color}"/>
  <circle cx="18.8" cy="15.9" r="2.1" fill="{color}"/>
</svg>""",

    "debian": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M13.2 19.6c-4.4.4-8.2-2.9-8.5-7.4-.3-4.6 3.2-8.4 7.8-8.5 3.6-.1 6.6 2.4 6.6 5.9 0 2.9-2.2 5.1-5.1 5.1-2.1 0-3.7-1.4-3.7-3.3 0-1.4 1-2.5 2.4-2.5 1 0 1.8.7 1.8 1.6"/>
</svg>""",

    "fedora": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="9" fill="none" stroke="{color}" stroke-width="1.9"/>
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M15.6 8.8c0-1.3-1-2.2-2.3-2.2-1.4 0-2.4 1-2.4 2.4v6.1c0 1.4-1 2.4-2.3 2.4-1.2 0-2.1-.8-2.1-1.9 0-1.2.9-2.1 2.1-2.1h4.8"/>
</svg>""",

    "opensuse": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="8.6" fill="none" stroke="{color}" stroke-width="1.9"/>
  <circle cx="14.5" cy="10.2" r="2.2" fill="none" stroke="{color}" stroke-width="1.6"/>
  <circle cx="14.8" cy="10.2" r="0.8" fill="{color}"/>
  <path fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" d="M6.5 14.4c1.6 1.2 3.8 1.8 6.4 1.6 2.1-.2 3.9-.9 5.2-2.1"/>
</svg>""",

    "manjaro": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="{color}" d="M3.5 3.5h11v4.6H8.1v12.4H3.5V3.5zm6.1 6.1h4.9v10.9H9.6V9.6zm6.4-6.1h4.5v17H16v-17z"/>
</svg>""",

    "endeavouros": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="{color}" d="M12.6 3.5 3.2 18.8h12.2c2.8 0 5.4-1.2 5.4-3.7 0-2.8-4.2-7.8-8.2-11.6zm-.8 4.4c2.4 2.4 4.8 5.2 4.8 6.8 0 .8-.9 1.5-2.6 1.5H7.2l4.6-8.3z"/>
</svg>""",

    "garuda": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" d="M4 15.5 9.5 6.5h6.2L20 11l-4.2 1.2-2.8 5.3H7.5l-3.5-2zm9-9 1.8-2.5"/>
</svg>""",

    "nixos": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <g fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
    <path d="M9 4.5 14.2 13.5"/>
    <path d="M15 4.5 9.8 13.5"/>
    <path d="M4.2 12h10.4"/>
    <path d="M9.4 12h10.4"/>
    <path d="M9 19.5l5.2-9"/>
    <path d="M15 19.5l-5.2-9"/>
  </g>
</svg>""",

    "gentoo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" d="M12.2 3.8c-4.5-.1-8.1 2.7-8.1 6.1 0 2.4 2.2 3.7 3.8 4.4-1.8 1.5-3.4 3.4-2.5 5 1.1 2 5.9 1.2 10.6-2.4 3.2-2.5 4.4-5.7 3.4-8.4-.9-2.5-3.8-4.6-7.2-4.7z"/>
  <circle cx="12.2" cy="10.2" r="1.6" fill="{color}"/>
</svg>""",

    "void": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M6.2 17.8A8.2 8.2 0 0 1 17.8 6.2"/>
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M17.8 6.2A8.2 8.2 0 0 1 6.2 17.8" opacity="0.45"/>
  <circle cx="12" cy="12" r="3" fill="{color}"/>
</svg>""",

    "alpine": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" d="M12 3.5 20.5 8.5v7L12 20.5 3.5 15.5v-7L12 3.5z"/>
  <path fill="{color}" d="M6.2 14.8 10.5 8.6l2.3 3.4 1.8-2.2 3.2 5H6.2z"/>
</svg>""",

    "linuxmint": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" d="M4.5 6.5v6.8a6.2 6.2 0 0 0 6.2 6.2h5.1a3.7 3.7 0 0 0 3.7-3.7V9.5a3 3 0 0 0-3-3H4.5z"/>
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M9.5 10.2v5m3-5v5m3-3v3m-6-3a1.5 1.5 0 0 1 3 0m0 0a1.5 1.5 0 0 1 3 0"/>
</svg>""",

    "pop-os": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="9" fill="none" stroke="{color}" stroke-width="1.9"/>
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M8.8 14.8V8.4h2.1a2.1 2.1 0 0 1 0 4.2H8.8m5.6-4.2 1.2 4.4M7.5 16.8h9"/>
</svg>""",

    "freebsd": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12.8" r="7.5" fill="none" stroke="{color}" stroke-width="2"/>
  <path fill="{color}" d="M4.5 5.2 9.4 7.5 6.8 10.2zM19.5 5.2l-4.9 2.3 2.6 2.7z"/>
</svg>""",

    "steamos": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="15.2" cy="8.8" r="4.2" fill="none" stroke="{color}" stroke-width="1.9"/>
  <circle cx="15.2" cy="8.8" r="1.6" fill="{color}"/>
  <circle cx="7.4" cy="16.4" r="2.8" fill="none" stroke="{color}" stroke-width="1.9"/>
  <path stroke="{color}" stroke-width="2" stroke-linecap="round" d="M12.1 11.7 9.5 14.3"/>
</svg>""",

    "android": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M5.5 15.5a6.5 6.5 0 0 1 13 0H5.5z"/>
  <path stroke="{color}" stroke-width="1.8" stroke-linecap="round" d="M8.8 9.2 7.2 6.5m8 2.7 1.6-2.7"/>
  <circle cx="9.6" cy="13" r="0.9" fill="{color}"/>
  <circle cx="14.4" cy="13" r="0.9" fill="{color}"/>
</svg>""",

    "efi": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="6.5" y="6.5" width="11" height="11" rx="2" fill="none" stroke="{color}" stroke-width="1.9"/>
  <rect x="10" y="10" width="4" height="4" rx="0.6" fill="{color}"/>
  <path stroke="{color}" stroke-width="1.7" stroke-linecap="round" d="M9.5 3.5v3m5-3v3m-5 11v3m5-3v3M3.5 9.5h3m-3 5h3m11-5h3m-3 5h3"/>
</svg>""",

    "memtest": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3.5" y="7" width="17" height="9" rx="1.4" fill="none" stroke="{color}" stroke-width="1.9"/>
  <rect x="6.5" y="9.8" width="2.4" height="3.4" rx="0.4" fill="{color}"/>
  <rect x="10.8" y="9.8" width="2.4" height="3.4" rx="0.4" fill="{color}"/>
  <rect x="15.1" y="9.8" width="2.4" height="3.4" rx="0.4" fill="{color}"/>
  <path stroke="{color}" stroke-width="1.8" stroke-linecap="round" d="M7 16v2.2m3.5-2.2v2.2m3-2.2v2.2m3.5-2.2v2.2"/>
</svg>""",

    "recovery": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linejoin="round" d="M12 3.2 19 6.3v5.4c0 4.6-2.9 7.8-7 9.1-4.1-1.3-7-4.5-7-9.1V6.3L12 3.2z"/>
  <path stroke="{color}" stroke-width="2" stroke-linecap="round" d="M12 8.7v6.6m-3.3-3.3h6.6"/>
</svg>""",

    "snapshot": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M4.8 12a7.2 7.2 0 1 0 2.1-5.1L4.6 9.2"/>
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" d="M4.5 4.8v4.5H9"/>
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" d="M12 8.2V12l2.6 1.8"/>
</svg>""",

    "cachyos-recovery": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linejoin="round" d="M12 3.2 19 6.3v5.4c0 4.6-2.9 7.8-7 9.1-4.1-1.3-7-4.5-7-9.1V6.3L12 3.2z"/>
  <path stroke="{accent}" stroke-width="2" stroke-linecap="round" d="M12 8.7v6.6m-3.3-3.3h6.6"/>
</svg>""",

    "cachyos-eac": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linejoin="round" d="M12 3.2 19 6.3v5.4c0 4.6-2.9 7.8-7 9.1-4.1-1.3-7-4.5-7-9.1V6.3L12 3.2z"/>
  <path fill="none" stroke="{accent}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" d="M8.6 12.1l2.3 2.3 4.6-4.7"/>
</svg>""",

    "restart": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M18.8 12a6.8 6.8 0 1 1-2-4.8"/>
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M16.8 3.6v3.8h-3.8"/>
</svg>""",

    "shutdown": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M12 3.8v7.6"/>
  <path fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" d="M7.6 6.8a6.8 6.8 0 1 0 8.8 0"/>
</svg>""",

    "edit": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linejoin="round" d="M4.5 19.5h3.8L18.4 9.4a1.6 1.6 0 0 0 0-2.3l-1.5-1.5a1.6 1.6 0 0 0-2.3 0L4.5 15.7v3.8z"/>
  <path stroke="{color}" stroke-width="1.8" d="M13 7.2l3.8 3.8"/>
</svg>""",

    "help": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="8.6" fill="none" stroke="{color}" stroke-width="1.9"/>
  <path fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M9.6 9.4a2.5 2.5 0 0 1 4.9.7c0 1.8-2.5 2.2-2.5 3.9"/>
  <circle cx="12" cy="17" r="1" fill="{color}"/>
</svg>""",

    "unknown": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="4.5" y="5.5" width="15" height="11" rx="2" fill="none" stroke="{color}" stroke-width="1.9"/>
  <path stroke="{color}" stroke-width="1.9" stroke-linecap="round" d="M8.5 19.5h7M12 16.5v3"/>
  <path stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M8.2 9.4l2 1.6-2 1.6m3.6 0h3.6"/>
</svg>""",
}

# Map additional GRUB --class names to our canonical minimalist icons.
ICON_ALIASES = {
    "archlinux": "arch",
    "arcolinux": "arch",
    "artix": "arch",
    "archcraft": "arch",
    "antergos": "arch",
    "chakra": "arch",
    "parabola": "arch",
    "xerolinux": "arch",
    "xero": "arch",
    "gnu-linux": "linux",
    "lfs": "linux",
    "slackware": "linux",
    "solus": "linux",
    "kaos": "linux",
    "mageia": "linux",
    "bedrock": "linux",
    "chromeos": "linux",
    "deepin": "linux",
    "windows11": "windows",
    "kubuntu": "ubuntu",
    "xubuntu": "ubuntu",
    "lubuntu": "ubuntu",
    "mate": "ubuntu",
    "neon": "ubuntu",
    "elementary": "ubuntu",
    "zorin": "ubuntu",
    "regolith": "ubuntu",
    "vanillaos": "ubuntu",
    "kali": "debian",
    "mx-linux": "debian",
    "devuan": "debian",
    "siduction": "debian",
    "nobara": "fedora",
    "silverblue": "fedora",
    "ultramarine": "fedora",
    "rocky": "fedora",
    "alma": "fedora",
    "centos": "fedora",
    "korora": "fedora",
    "pop": "pop-os",
    "linuxlite": "linuxmint",
    "nix": "nixos",
    "AlpineLinux": "alpine",
    "find.efi": "efi",
    "find.none": "unknown",
    "unset": "unknown",
    "anonymous": "unknown",
    "ventoy": "efi",
    "driver": "efi",
    "cancel": "restart",
    "SystemRescueCD": "recovery",
    "snapper": "snapshot",
    "snapshots": "snapshot",
    "btrfs": "snapshot",
    "btrfs-snapshots": "snapshot",
    "grub-btrfs": "snapshot",
    "grub-btrfs-snapshot": "snapshot",
    "timeshift": "snapshot",
    "cachy-recovery": "cachyos-recovery",
    "eac": "cachyos-eac",
    "eac-cachyos": "cachyos-eac",
    "cachy-eac": "cachyos-eac",
    "cachyos-gaming": "cachyos-eac",
    "cachyos-lts": "cachyos",
    "cachyos-bore": "cachyos",
    "cachyos-hardened": "cachyos",
    "cachyos-rc": "cachyos",
    "cachyos-zen": "cachyos",
    "uefi": "efi",
    "firmware": "efi",
}
