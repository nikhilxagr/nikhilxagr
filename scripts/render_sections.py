"""Render static and profile-driven SVG sections for nikhilxagr README."""

from __future__ import annotations

import json
from pathlib import Path

from theme import (
    FONT_MONO,
    FONT_SANS,
    THEMES,
    Theme,
    card_shell,
    esc,
    pill,
    svg_wrap,
    text_el,
    wrap_lines,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile.json"
OUT_DIR = ROOT / "assets" / "sections"


def icon_svg(kind: str, x: float, y: float, color: str) -> str:
    """Return a clean 16x16 1.5px-stroke Lucide-style vector icon positioned at (x, y)."""
    paths = {
        "globe": (
            '<circle cx="8" cy="8" r="6" />'
            '<path d="M2 8h12M8 2a9.5 9.5 0 0 1 0 12M8 2a9.5 9.5 0 0 0 0 12" />'
        ),
        "link": (
            '<path d="M6.5 9.5l3-3M5 7l-1.5 1.5a2.8 2.8 0 0 0 4 4L9 11" />'
            '<path d="M11 9l1.5-1.5a2.8 2.8 0 0 0-4-4L7 5" />'
        ),
        "code": '<path d="M5.5 4.5L2 8l3.5 3.5M10.5 4.5L14 8l-3.5 3.5M9 3l-2 10" />',
        "terminal": '<path d="M3 4.5L6.5 8 3 11.5M8 11.5h5" />',
        "shield": '<path d="M8 1.8L13 4v4c0 3.2-2.1 5.4-5 6.3C5.1 13.4 3 11.2 3 8V4l5-2.2z" />',
        "mail": (
            '<rect x="2" y="3.5" width="12" height="9" rx="1.8" />'
            '<path d="M2.5 4.5L8 8.5l5.5-4" />'
        ),
        "layers": (
            '<path d="M8 2L2 5.2 8 8.4l6-3.2L8 2z" />'
            '<path d="M2 8l6 3.2L14 8M2 10.8L8 14l6-3.2" />'
        ),
        "server": (
            '<rect x="2" y="2.5" width="12" height="4.5" rx="1.2" />'
            '<rect x="2" y="9" width="12" height="4.5" rx="1.2" />'
            '<circle cx="4.5" cy="4.75" r="0.7" fill="currentColor" stroke="none" />'
            '<circle cx="4.5" cy="11.25" r="0.7" fill="currentColor" stroke="none" />'
        ),
        "cpu": (
            '<rect x="4.5" y="4.5" width="7" height="7" rx="1" />'
            '<path d="M6.5 2v2.5M9.5 2v2.5M6.5 11.5V14M9.5 11.5V14M2 6.5h2.5M2 9.5h2.5M11.5 6.5H14M11.5 9.5H14" />'
        ),
        "compass": (
            '<circle cx="8" cy="8" r="6" />'
            '<path d="M10.5 5.5L9 9l-3.5 1.5L7 7l3.5-1.5z" />'
        ),
        "award": (
            '<circle cx="8" cy="6" r="3.8" />'
            '<path d="M5.8 9.2L5 14l3-1.6L11 14l-.8-4.8" />'
        ),
    }
    body = paths.get(kind, paths["code"])
    return (
        f'  <g transform="translate({x}, {y})" stroke="{color}" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round" fill="none" color="{color}">'
        f"{body}</g>"
    )


def render_hero(t: Theme, p: dict) -> str:
    w, h = 804, 176
    parts = [card_shell(t, w, h, 12)]

    # Subtle architectural dot matrix in upper-right quadrant (quiet world texture)
    dots = []
    for r in range(6):
        for c in range(14):
            dx = 564 + c * 16
            dy = 20 + r * 16
            dots.append(f'<circle cx="{dx}" cy="{dy}" r="1" fill="{t.dot_grid}" />')
    parts.append("  <g>" + "".join(dots) + "</g>")

    # Top status header strip
    parts.append(f'  <circle cx="28" cy="28" r="4" fill="{t.accent}" />')
    parts.append(
        text_el(
            40,
            32,
            f"@{p['username']}  ·  {p['location']}",
            t.text_muted,
            size=12,
            weight=500,
            font=FONT_MONO,
        )
    )
    avail_svg, avail_w = pill(t, 0, 16, p["availability"], height=24, accent=True, mono=False, char_width=6.2)
    avail_x = w - 24 - avail_w
    avail_svg, _ = pill(t, avail_x, 16, p["availability"], height=24, accent=True, mono=False, char_width=6.2)
    parts.append(avail_svg)

    # Top hairline separator
    parts.append(f'  <line x1="24" y1="50" x2="{w - 24}" y2="50" stroke="{t.border}" />')

    # Main left column: Identity & mission
    parts.append(
        text_el(24, 88, p["name"], t.text_primary, size=28, weight=600, letter_spacing="-0.02em")
    )
    parts.append(text_el(24, 112, p["role"], t.accent_text, size=14, weight=500))

    tagline_lines = wrap_lines(p["tagline"], 64)
    for idx, line in enumerate(tagline_lines[:2]):
        parts.append(text_el(24, 136 + idx * 18, line, t.text_secondary, size=12, weight=400))

    # Right column: Aligned telemetry summary
    div_x = 516
    parts.append(f'  <line x1="{div_x}" y1="64" x2="{div_x}" y2="156" stroke="{t.border}" />')

    rows = [
        ("Education", p["education"]),
        ("DSA", p["dsaSummary"]),
        ("Security", p["securitySummary"]),
    ]
    for i, (label, val) in enumerate(rows):
        ry = 78 + i * 32
        parts.append(f'  <rect x="{div_x + 20}" y="{ry - 13}" width="244" height="24" rx="6" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(div_x + 30, ry + 3, label, t.text_muted, size=11, weight=500))
        parts.append(
            text_el(
                div_x + 254,
                ry + 3,
                val,
                t.text_primary,
                size=11,
                weight=600,
                font=FONT_MONO,
                anchor="end",
            )
        )

    return svg_wrap(w, h, "\n".join(parts), f"{p['name']} — {p['role']}")


def render_link_pill(t: Theme, link: dict) -> tuple[str, int]:
    label = link["label"]
    primary = bool(link.get("primary"))
    icon_map = {
        "portfolio": "globe",
        "linkedin": "link",
        "leetcode": "code",
        "gfg": "terminal",
        "tryhackme": "shield",
        "email": "mail",
    }
    h = 34
    text_w = round(len(label) * 6.9)
    w = 14 + 16 + 8 + text_w + 14
    fill = t.accent_soft if primary else t.bg
    stroke = t.accent_border if primary else t.border
    icon_col = t.accent_text if primary else t.text_secondary
    txt_col = t.accent_text if primary else t.text_primary

    parts = [
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{fill}" stroke="{stroke}" />',
        icon_svg(icon_map.get(link["id"], "link"), 13, 9, icon_col),
        text_el(37, 21.5, label, txt_col, size=12, weight=500),
    ]
    return svg_wrap(w, h, "\n".join(parts), label), w


def render_project_card(t: Theme, proj: dict) -> str:
    w, h = 400, 192
    parts = [card_shell(t, w, h, 12)]

    # Header index pill + tag
    idx_label = f"{proj['index']}  /  {proj['tag']}"
    parts.append(text_el(20, 28, idx_label, t.accent_text, size=11, weight=600, font=FONT_MONO))

    # Project name
    parts.append(
        text_el(20, 56, proj["name"], t.text_primary, size=20, weight=600, letter_spacing="-0.01em")
    )

    # Description (max 2-3 lines)
    desc_lines = wrap_lines(proj["description"], 48)
    for i, line in enumerate(desc_lines[:3]):
        parts.append(text_el(20, 80 + i * 18, line, t.text_secondary, size=12, weight=400))

    # Stack chips (auto-wrap across up to 2 rows cleanly)
    cx, cy = 20, 134
    for tech in proj["stack"]:
        chip_svg, cw = pill(t, cx, cy, tech, height=22, pad_x=8, font_size=11, mono=False, char_width=6.0)
        if cx + cw > w - 20:
            cx = 20
            cy += 26
            chip_svg, cw = pill(t, cx, cy, tech, height=22, pad_x=8, font_size=11, mono=False, char_width=6.0)
        if cy <= 162:
            parts.append(chip_svg)
        cx += cw + 6

    # Footer action cue
    parts.append(text_el(w - 20, 28, "Source ->", t.text_muted, size=11, weight=500, anchor="end"))

    return svg_wrap(w, h, "\n".join(parts), f"{proj['name']} — {proj['tag']}")


def render_project_art(t: Theme, proj: dict) -> str:
    """Render a distinct, product-specific architectural schematic SVG (400x192)."""
    w, h = 400, 192
    pid = proj["id"]
    parts = [card_shell(t, w, h, 12)]

    # Top bar inside art card
    parts.append(
        text_el(20, 26, "System flow", t.text_muted, size=11, weight=500, font=FONT_MONO)
    )
    parts.append(
        text_el(
            w - 20,
            26,
            f"{proj.get('liveLabel', 'Live')} ->",
            t.accent_text,
            size=11,
            weight=600,
            anchor="end",
        )
    )
    parts.append(f'  <line x1="20" y1="36" x2="{w - 20}" y2="36" stroke="{t.border}" />')

    if pid == "skilltwin":
        # Pipeline: Inputs -> Corroboration Matrix -> Outputs
        # Left inputs
        for i, lbl in enumerate(["Resume PDF", "Target JD", "GitHub API"]):
            by = 54 + i * 38
            parts.append(f'  <rect x="20" y="{by}" width="94" height="28" rx="6" fill="{t.surface}" stroke="{t.border}" />')
            parts.append(text_el(67, by + 18, lbl, t.text_secondary, size=11, weight=500, anchor="middle"))
            parts.append(f'  <path d="M114 {by + 14} C134 {by + 14}, 134 106, 152 106" stroke="{t.border_strong}" stroke-width="1.3" fill="none" />')

        # Center matrix box
        parts.append(f'  <rect x="152" y="54" width="116" height="104" rx="8" fill="{t.surface}" stroke="{t.accent_border}" />')
        parts.append(text_el(210, 72, "Evidence Match", t.accent_text, size=11, weight=600, anchor="middle"))
        bars = [("TS/React", 0.92, t.accent), ("Node/API", 0.86, t.accent), ("Testing", 0.72, t.cyan), ("System", 0.64, t.amber)]
        for i, (bl, pct, col) in enumerate(bars):
            by = 86 + i * 18
            parts.append(text_el(162, by, bl, t.text_muted, size=10, weight=500, font=FONT_MONO))
            parts.append(f'  <rect x="214" y="{by - 7}" width="44" height="5" rx="2.5" fill="{t.surface_alt}" />')
            parts.append(f'  <rect x="214" y="{by - 7}" width="{round(44 * pct)}" height="5" rx="2.5" fill="{col}" />')

        # Arrow to outputs
        parts.append(f'  <line x1="268" y1="84" x2="294" y2="84" stroke="{t.accent}" stroke-width="1.5" />')
        parts.append(f'  <line x1="268" y1="128" x2="294" y2="128" stroke="{t.border_strong}" stroke-width="1.5" />')

        # Right outputs
        parts.append(f'  <rect x="294" y="64" width="86" height="40" rx="6" fill="{t.accent_soft}" stroke="{t.accent_border}" />')
        parts.append(text_el(337, 81, "LaTeX PDF", t.accent_text, size=11, weight=600, anchor="middle"))
        parts.append(text_el(337, 96, "ATS compiled", t.text_muted, size=10, anchor="middle"))

        parts.append(f'  <rect x="294" y="114" width="86" height="40" rx="6" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(337, 131, "Gap Twin", t.text_primary, size=11, weight=600, anchor="middle"))
        parts.append(text_el(337, 146, "Verified URL", t.text_muted, size=10, anchor="middle"))

    elif pid == "vaultguard":
        # Zero-plaintext security chain: Master Key -> Argon2id -> AES-256-GCM -> MV3 Autofill
        nodes = [
            (20, "Master Key", "Session TTL", False),
            (114, "Argon2id", "Key derive", False),
            (208, "AES-256", "GCM + Index", True),
            (302, "Chrome MV3", "Domain fill", False),
        ]
        for i, (nx, title, sub, hi) in enumerate(nodes):
            fill = t.accent_soft if hi else t.surface
            stroke = t.accent_border if hi else t.border
            tc = t.accent_text if hi else t.text_primary
            parts.append(f'  <rect x="{nx}" y="60" width="78" height="62" rx="8" fill="{fill}" stroke="{stroke}" />')
            parts.append(text_el(nx + 39, 86, title, tc, size=11, weight=600, anchor="middle"))
            parts.append(text_el(nx + 39, 104, sub, t.text_muted, size=10, anchor="middle"))
            if i < len(nodes) - 1:
                ax1 = nx + 78
                ax2 = nx + 94
                parts.append(f'  <line x1="{ax1}" y1="91" x2="{ax2}" y2="91" stroke="{t.accent}" stroke-width="1.5" />')
                parts.append(f'  <path d="M{ax2 - 4} 87l4 4-4 4" stroke="{t.accent}" stroke-width="1.5" fill="none" stroke-linecap="round" />')

        # Bottom encrypted record preview bar
        parts.append(f'  <rect x="20" y="138" width="360" height="34" rx="6" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <circle cx="34" cy="155" r="3.5" fill="{t.accent}" />')
        parts.append(text_el(46, 159, "cipher: 9f4c...e8a1   iv: 12B   tag: verified", t.text_secondary, size=11, font=FONT_MONO))

    elif pid == "kiranasaathi":
        # Offline-first POS -> Dexie IndexedDB -> Reorder Engine -> WhatsApp PO + Cloud Sync
        parts.append(f'  <rect x="20" y="54" width="112" height="54" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(76, 76, "Counter POS", t.text_primary, size=11, weight=600, anchor="middle"))
        parts.append(text_el(76, 94, "EN / HI · Paise", t.text_muted, size=10, anchor="middle"))

        parts.append(f'  <rect x="148" y="54" width="104" height="54" rx="8" fill="{t.accent_soft}" stroke="{t.accent_border}" />')
        parts.append(text_el(200, 76, "Dexie.js DB", t.accent_text, size=11, weight=600, anchor="middle"))
        parts.append(text_el(200, 94, "Offline IndexedDB", t.text_muted, size=10, anchor="middle"))

        parts.append(f'  <rect x="268" y="54" width="112" height="54" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(324, 76, "Reorder Math", t.text_primary, size=11, weight=600, anchor="middle"))
        parts.append(text_el(324, 94, "14d velocity", t.text_muted, size=10, anchor="middle"))

        # Connectors
        parts.append(f'  <line x1="132" y1="81" x2="148" y2="81" stroke="{t.accent}" stroke-width="1.5" />')
        parts.append(f'  <line x1="252" y1="81" x2="268" y2="81" stroke="{t.accent}" stroke-width="1.5" />')
        parts.append(f'  <path d="M200 108v18M324 108v18" stroke="{t.border_strong}" stroke-width="1.3" />')

        # Bottom two outputs
        parts.append(f'  <rect x="20" y="126" width="172" height="44" rx="6" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(34, 146, "Cloud Delta Sync", t.text_primary, size=11, weight=600))
        parts.append(text_el(34, 161, "Express + Zod + MongoDB", t.text_muted, size=10))

        parts.append(f'  <rect x="208" y="126" width="172" height="44" rx="6" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(222, 146, "1-Tap WhatsApp PO", t.accent_text, size=11, weight=600))
        parts.append(text_el(222, 161, "Distributor batch export", t.text_muted, size=10))

    else:  # vistagram
        # Real-time media + Socket.IO event bus
        # Left column: Content surfaces
        surfaces = [("Posts & Reels", "Feed stream"), ("Stories", "iTunes audio"), ("Direct Chat", "1-on-1 live")]
        for i, (st, sub) in enumerate(surfaces):
            by = 50 + i * 42
            parts.append(f'  <rect x="20" y="{by}" width="112" height="34" rx="6" fill="{t.surface}" stroke="{t.border}" />')
            parts.append(text_el(32, by + 15, st, t.text_primary, size=11, weight=600))
            parts.append(text_el(32, by + 27, sub, t.text_muted, size=10))
            parts.append(f'  <line x1="132" y1="{by + 17}" x2="156" y2="109" stroke="{t.border_strong}" stroke-width="1.2" />')

        # Center hub: Express 5 + Socket.IO
        parts.append(f'  <rect x="156" y="64" width="108" height="90" rx="8" fill="{t.accent_soft}" stroke="{t.accent_border}" />')
        parts.append(text_el(210, 90, "Express 5", t.accent_text, size=12, weight=600, anchor="middle"))
        parts.append(text_el(210, 107, "+ Socket.IO", t.text_primary, size=11, weight=500, anchor="middle"))
        parts.append(text_el(210, 126, "JWT · Dedup", t.text_muted, size=10, font=FONT_MONO, anchor="middle"))
        parts.append(text_el(210, 141, "Notifications", t.text_muted, size=10, anchor="middle"))

        # Right targets
        targets = [("Cloudinary CDN", "Media pipeline"), ("MongoDB Atlas", "Social graph"), ("Web + APK", "Vercel & Android")]
        for i, (tt, sub) in enumerate(targets):
            by = 50 + i * 42
            parts.append(f'  <line x1="264" y1="109" x2="288" y2="{by + 17}" stroke="{t.border_strong}" stroke-width="1.2" />')
            parts.append(f'  <rect x="288" y="{by}" width="92" height="34" rx="6" fill="{t.surface}" stroke="{t.border}" />')
            parts.append(text_el(298, by + 15, tt, t.text_primary, size=11, weight=600))
            parts.append(text_el(298, by + 27, sub, t.text_muted, size=10))

    return svg_wrap(w, h, "\n".join(parts), f"{proj['name']} architecture diagram")


def render_secondary_card(t: Theme, proj: dict) -> str:
    w, h = 400, 128
    parts = [card_shell(t, w, h, 12)]
    parts.append(text_el(20, 26, proj["tag"], t.accent_text, size=11, weight=600, font=FONT_MONO))
    parts.append(text_el(w - 20, 26, "Open ->", t.text_muted, size=11, weight=500, anchor="end"))
    parts.append(text_el(20, 50, proj["name"], t.text_primary, size=16, weight=600))

    lines = wrap_lines(proj["description"], 52)
    for i, line in enumerate(lines[:2]):
        parts.append(text_el(20, 70 + i * 16, line, t.text_secondary, size=12, weight=400))

    stack_text = " · ".join(proj["stack"])
    parts.append(text_el(20, 110, stack_text, t.text_muted, size=11, weight=500, font=FONT_MONO))
    return svg_wrap(w, h, "\n".join(parts), proj["name"])


def render_stack_card(t: Theme, group: dict) -> str:
    w, h = 400, 148
    parts = [card_shell(t, w, h, 12)]

    icon_map = {
        "frontend": "layers",
        "backend": "server",
        "security": "shield",
        "delivery": "cpu",
    }
    parts.append(icon_svg(icon_map.get(group["id"], "code"), 20, 19, t.accent_text))
    parts.append(text_el(44, 31, group["title"], t.text_primary, size=15, weight=600))
    parts.append(text_el(20, 52, group["subtitle"], t.text_muted, size=12, weight=400))
    parts.append(f'  <line x1="20" y1="64" x2="{w - 20}" y2="64" stroke="{t.border}" />')

    cx, cy = 20, 78
    for item in group["items"]:
        chip_svg, cw = pill(t, cx, cy, item, height=24, pad_x=9, font_size=11, char_width=6.1)
        if cx + cw > w - 20:
            cx = 20
            cy += 30
            chip_svg, cw = pill(t, cx, cy, item, height=24, pad_x=9, font_size=11, char_width=6.1)
        if cy <= 116:
            parts.append(chip_svg)
        cx += cw + 6

    return svg_wrap(w, h, "\n".join(parts), group["title"])


def render_focus_card(t: Theme, p: dict) -> str:
    w, h = 400, 152
    parts = [card_shell(t, w, h, 12)]
    parts.append(icon_svg("compass", 20, 19, t.accent_text))
    parts.append(text_el(44, 31, "Current focus & education", t.text_primary, size=15, weight=600))
    parts.append(text_el(20, 54, p["education"], t.accent_text, size=12, weight=600, font=FONT_MONO))
    parts.append(f'  <line x1="20" y1="66" x2="{w - 20}" y2="66" stroke="{t.border}" />')

    for i, pt in enumerate(p["focusPoints"][:3]):
        ry = 86 + i * 22
        parts.append(f'  <rect x="20" y="{ry - 7}" width="5" height="5" rx="1.5" fill="{t.accent}" />')
        parts.append(text_el(33, ry - 1, pt, t.text_secondary, size=12, weight=400))

    return svg_wrap(w, h, "\n".join(parts), "Current focus and education")


def render_profiles_card(t: Theme, p: dict) -> str:
    w, h = 400, 152
    parts = [card_shell(t, w, h, 12)]
    parts.append(icon_svg("award", 20, 19, t.accent_text))
    parts.append(text_el(44, 31, "Coding & security profiles", t.text_primary, size=15, weight=600))
    parts.append(f'  <line x1="20" y1="46" x2="{w - 20}" y2="46" stroke="{t.border}" />')

    for i, row in enumerate(p["practiceProfiles"][:4]):
        ry = 68 + i * 22
        parts.append(text_el(20, ry, row["platform"], t.text_primary, size=12, weight=600))
        parts.append(text_el(128, ry, row["handle"], t.text_muted, size=11, font=FONT_MONO))
        parts.append(text_el(w - 20, ry, row["metric"], t.accent_text, size=11, weight=500, anchor="end"))

    return svg_wrap(w, h, "\n".join(parts), "Coding and security profiles")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    profile = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    for t in THEMES:
        (OUT_DIR / f"hero-{t.name}.svg").write_text(render_hero(t, profile), encoding="utf-8")

        for link in profile["links"]:
            svg, _ = render_link_pill(t, link)
            (OUT_DIR / f"link-{link['id']}-{t.name}.svg").write_text(svg, encoding="utf-8")

        for proj in profile["projects"]:
            (OUT_DIR / f"project-{proj['id']}-{t.name}.svg").write_text(
                render_project_card(t, proj), encoding="utf-8"
            )
            (OUT_DIR / f"art-{proj['id']}-{t.name}.svg").write_text(
                render_project_art(t, proj), encoding="utf-8"
            )

        for sec in profile["secondaryProjects"]:
            (OUT_DIR / f"secondary-{sec['id']}-{t.name}.svg").write_text(
                render_secondary_card(t, sec), encoding="utf-8"
            )

        for grp in profile["stackGroups"]:
            (OUT_DIR / f"stack-{grp['id']}-{t.name}.svg").write_text(
                render_stack_card(t, grp), encoding="utf-8"
            )

        (OUT_DIR / f"focus-{t.name}.svg").write_text(render_focus_card(t, profile), encoding="utf-8")
        (OUT_DIR / f"profiles-{t.name}.svg").write_text(render_profiles_card(t, profile), encoding="utf-8")

    print(f"Rendered section SVGs to {OUT_DIR}")


if __name__ == "__main__":
    main()
