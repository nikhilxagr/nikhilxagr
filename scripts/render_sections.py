"""Render minimal, distinct SVG sections and product visuals for nikhilxagr."""

from __future__ import annotations

import json
from pathlib import Path

from theme import (
    FONT_MONO,
    THEMES,
    Theme,
    svg_wrap,
    text_el,
    wrap_lines,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile.json"
OUT_DIR = ROOT / "assets" / "sections"

COL_W = 390
FULL_W = 784


def mini_icon(kind: str, x: float, y: float, color: str) -> str:
    """Clean 14x14 1.4px stroke glyph positioned at (x, y)."""
    paths = {
        "coffee": (
            '<path d="M2.5 5h7v4a3 3 0 0 1-3 3h-1a3 3 0 0 1-3-3V5z" />'
            '<path d="M9.5 6h1.3a1.5 1.5 0 0 1 0 3H9.5" />'
            '<path d="M4.5 2.5v1M7 2v1.5" />'
        ),
        "globe": (
            '<circle cx="7" cy="7" r="5" />'
            '<path d="M2 7h10M7 2a8 8 0 0 1 0 10M7 2a8 8 0 0 0 0 10" />'
        ),
        "link": (
            '<path d="M5.5 8.5l3-3M4.5 6.5l-1 1a2.4 2.4 0 0 0 3.4 3.4l1-1" />'
            '<path d="M9.5 7.5l1-1a2.4 2.4 0 0 0-3.4-3.4l-1 1" />'
        ),
        "mail": (
            '<rect x="2" y="3.2" width="10" height="7.6" rx="1.4" />'
            '<path d="M2.5 4.2L7 7.4l4.5-3.2" />'
        ),
        "terminal": '<path d="M2.5 4L5.5 7 2.5 10M7 10h4.5" />',
        "dot": '<circle cx="7" cy="7" r="3" fill="currentColor" stroke="none" />',
        "box": '<rect x="2.5" y="2.5" width="9" height="9" rx="2" />',
        "diamond": '<path d="M7 2L12 7 7 12 2 7 7 2z" />',
        "shield": '<path d="M7 1.8L11.5 3.8v3.4c0 2.8-1.9 4.7-4.5 5.5-2.6-.8-4.5-2.7-4.5-5.5V3.8L7 1.8z" />',
        "code": '<path d="M5 4L2 7l3 3M9 4l3 3-3 3" />',
    }
    body = paths.get(kind, paths["box"])
    return (
        f'  <g transform="translate({x}, {y})" stroke="{color}" stroke-width="1.4" '
        f'stroke-linecap="round" stroke-linejoin="round" fill="none" color="{color}">'
        f"{body}</g>"
    )


def render_hero(t: Theme, p: dict) -> str:
    """Single-column editorial header distinct from 2-column split templates (784x116)."""
    w, h = FULL_W, 116
    parts = [
        f'  <circle cx="5" cy="14" r="3.5" fill="{t.accent}" />',
        text_el(
            16,
            18,
            f"@{p['username']}  ·  {p['location']}  ·  {p['availability']}",
            t.text_muted,
            size=12,
            weight=500,
            font=FONT_MONO,
        ),
        text_el(0, 56, p["name"], t.text_primary, size=34, weight=600, letter_spacing="-0.025em"),
        text_el(0, 80, p["role"], t.accent_text, size=14, weight=600),
        text_el(0, 102, p["tagline"], t.text_secondary, size=13, weight=400),
    ]
    return svg_wrap(w, h, "\n".join(parts), f"{p['name']} — {p['role']}")


def render_link_pill(t: Theme, link: dict) -> str:
    """Compact pill button with crisp vector icon (different from underlined links)."""
    label = link["label"]
    accent = bool(link.get("accent"))
    icon_map = {
        "portfolio": "globe",
        "linkedin": "link",
        "email": "mail",
        "coffee": "coffee",
        "leetcode": "code",
        "gfg": "terminal",
        "tryhackme": "shield",
    }
    h = 30
    text_w = round(len(label) * 6.8)
    w = 12 + 14 + 7 + text_w + 13
    fill = t.accent_soft if accent else t.surface
    stroke = t.amber if accent else t.border
    icon_col = t.amber if accent else t.accent_text
    txt_col = t.text_primary

    parts = [
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{fill}" stroke="{stroke}" stroke-opacity="{0.65 if accent else 1}" />',
        mini_icon(icon_map.get(link["id"], "link"), 11, 8, icon_col),
        text_el(32, 19.5, label, txt_col, size=12, weight=500),
    ]
    return svg_wrap(w, h, "\n".join(parts), label)


def render_project_card(t: Theme, proj: dict) -> str:
    """Project copy card with improved typographic hierarchy (390x168)."""
    w, h = COL_W, 168
    eyebrow = f"{proj['index']}  ·  {proj['category']}"
    parts = [
        text_el(0, 16, eyebrow, t.accent_text, size=11, weight=600, font=FONT_MONO),
        text_el(0, 42, proj["name"], t.text_primary, size=21, weight=600, letter_spacing="-0.02em"),
    ]
    desc_lines = wrap_lines(proj["description"], 56)
    for i, line in enumerate(desc_lines):
        parts.append(text_el(0, 66 + i * 19, line, t.text_secondary, size=13, weight=400))

    stack_y = 66 + len(desc_lines) * 19 + 8
    parts.append(text_el(0, stack_y, proj["stack"], t.text_muted, size=11, weight=500, font=FONT_MONO))

    cta = "Read the source"
    parts.append(text_el(0, 154, cta, t.text_primary, size=12, weight=600))
    parts.append(
        f'  <path d="M104 150h10m-3.5-3.5L114 150l-3.5 3.5" stroke="{t.accent}" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round" />'
    )

    return svg_wrap(w, h, "\n".join(parts), proj["name"])


def render_project_art(t: Theme, proj: dict) -> str:
    """Minimal, bespoke product diagram on open canvas (390x168)."""
    w, h = COL_W, 168
    pid = proj["id"]
    parts: list[str] = []

    if pid == "vistagram":
        tiles = [(18, "Feed"), (104, "Reels"), (190, "Stories"), (276, "Chat")]
        for idx, (tx, lbl) in enumerate(tiles):
            parts.append(f'  <rect x="{tx}" y="12" width="74" height="86" rx="8" fill="{t.surface}" stroke="{t.border}" />')
            if idx == 0:
                parts.append(f'  <circle cx="{tx + 53}" cy="32" r="7" fill="{t.accent}" />')
                parts.append(f'  <path d="M{tx + 11} 78 L{tx + 33} 52 L{tx + 49} 68 L{tx + 59} 58 L{tx + 66} 78 Z" fill="{t.accent_soft}" stroke="{t.accent}" stroke-width="1.3" />')
            elif idx == 1:
                parts.append(f'  <circle cx="{tx + 37}" cy="55" r="16" fill="{t.surface_subtle}" stroke="{t.border_strong}" />')
                parts.append(f'  <path d="M{tx + 33} 48 L{tx + 45} 55 L{tx + 33} 62 Z" fill="{t.accent}" />')
            elif idx == 2:
                heights = [14, 28, 20, 34, 24, 16, 26]
                for bi, bh in enumerate(heights):
                    bx = tx + 14 + bi * 7
                    by = 55 - bh / 2
                    col = t.accent if bi in (2, 3, 4) else t.border_strong
                    parts.append(f'  <rect x="{bx}" y="{by:.1f}" width="4" height="{bh}" rx="2" fill="{col}" />')
            else:
                parts.append(f'  <rect x="{tx + 13}" y="34" width="38" height="10" rx="5" fill="{t.border}" />')
                parts.append(f'  <rect x="{tx + 23}" y="52" width="38" height="10" rx="5" fill="{t.accent}" />')
                parts.append(f'  <rect x="{tx + 13}" y="70" width="28" height="10" rx="5" fill="{t.border}" />')
            parts.append(text_el(tx + 37, 114, lbl, t.text_muted, size=11, weight=500, anchor="middle"))

    elif pid == "whatsapp":
        parts.append(f'  <circle cx="52" cy="54" r="24" stroke="{t.accent}" stroke-width="2.2" stroke-dasharray="48 6 48 6" />')
        parts.append(f'  <circle cx="52" cy="54" r="17" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(52, 58, "24h", t.accent_text, size=11, weight=600, font=FONT_MONO, anchor="middle"))
        parts.append(text_el(52, 100, "Status", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <rect x="114" y="16" width="164" height="28" rx="10" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="128" y="27" width="94" height="6" rx="3" fill="{t.border_strong}" />')

        parts.append(f'  <rect x="168" y="54" width="186" height="28" rx="10" fill="{t.accent_soft}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(f'  <rect x="182" y="65" width="110" height="6" rx="3" fill="{t.accent}" />')
        parts.append(f'  <path d="M326 69l3 3 6-6M332 69l3 3 6-6" stroke="{t.accent_text}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="114" y="94" width="64" height="22" rx="11" fill="{t.surface}" stroke="{t.border}" />')
        for di, dx in enumerate([134, 146, 158]):
            parts.append(f'  <circle cx="{dx}" cy="105" r="2.8" fill="{t.accent if di == 2 else t.text_muted}" />')
        parts.append(text_el(192, 109, "Socket.IO live", t.text_muted, size=11, font=FONT_MONO))

    elif pid == "uber":
        # Minimalist route arc + rider/driver auth endpoints
        parts.append(f'  <rect x="18" y="14" width="162" height="92" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <path d="M40 84 C70 84, 72 36, 156 36" stroke="{t.accent}" stroke-width="2" stroke-dasharray="4 4" fill="none" />')
        parts.append(f'  <circle cx="40" cy="84" r="5" fill="{t.accent}" />')
        parts.append(f'  <circle cx="156" cy="36" r="5" fill="{t.text_primary}" stroke="{t.accent}" stroke-width="2" />')
        parts.append(text_el(40, 68, "Pickup", t.text_muted, size=10, font=FONT_MONO))
        parts.append(text_el(156, 54, "Drop", t.text_muted, size=10, font=FONT_MONO, anchor="end"))

        parts.append(f'  <rect x="196" y="14" width="164" height="40" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(208, 32, "POST /users/register", t.text_primary, size=10.5, weight=600, font=FONT_MONO))
        parts.append(text_el(208, 46, "Rider & driver schema", t.text_muted, size=10))

        parts.append(f'  <rect x="196" y="66" width="164" height="40" rx="8" fill="{t.surface}" stroke="{t.accent}" stroke-opacity="0.4" />')
        parts.append(text_el(208, 84, "POST /users/login", t.accent_text, size=10.5, weight=600, font=FONT_MONO))
        parts.append(text_el(208, 98, "bcrypt + JWT session", t.text_muted, size=10))

    elif pid == "snapurl":
        # Long URL -> NanoID compression -> click analytics bars
        parts.append(f'  <rect x="18" y="16" width="212" height="32" rx="7" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(30, 36, "https://docs.example.com/long...", t.text_muted, size=10.5, font=FONT_MONO))

        parts.append(f'  <path d="M124 52v14m-4-4l4 4 4-4" stroke="{t.accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="18" y="72" width="212" height="34" rx="7" fill="{t.accent_soft}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(text_el(30, 93, "snapurl.app / x9k2m", t.accent_text, size=11.5, weight=600, font=FONT_MONO))

        # Mini analytics bars on right
        parts.append(f'  <rect x="246" y="16" width="114" height="90" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(258, 34, "Click metrics", t.text_muted, size=10, font=FONT_MONO))
        bars = [20, 32, 26, 44, 38]
        for bi, bh in enumerate(bars):
            bx = 262 + bi * 18
            by = 92 - bh
            col = t.accent if bi == 3 else t.border_strong
            parts.append(f'  <rect x="{bx}" y="{by}" width="10" height="{bh}" rx="2" fill="{col}" />')

    else:  # vaultguard
        parts.append(f'  <rect x="18" y="16" width="138" height="84" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="32" y="32" width="52" height="6" rx="3" fill="{t.border_strong}" />')
        for di in range(8):
            parts.append(f'  <circle cx="{36 + di * 12}" cy="56" r="3.5" fill="{t.accent}" />')
        parts.append(text_el(32, 84, "AES-256-GCM", t.text_muted, size=10, font=FONT_MONO))
        parts.append(text_el(87, 116, "Encrypted", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <line x1="168" y1="58" x2="206" y2="58" stroke="{t.accent}" stroke-width="1.6" />')
        parts.append(f'  <path d="M200 53l6 5-6 5" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="212" y="28" width="76" height="60" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(250, 55, "Argon2", t.text_primary, size=12, weight=600, font=FONT_MONO, anchor="middle"))
        parts.append(text_el(250, 72, "MV3 Fill", t.text_muted, size=10, anchor="middle"))
        parts.append(text_el(250, 116, "Derived", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <circle cx="336" cy="58" r="24" fill="{t.accent}" />')
        parts.append(f'  <path d="M326 58l7 7 14-14" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />')
        parts.append(text_el(336, 116, "Unlocked", t.text_muted, size=11, anchor="middle"))

    cta = proj.get("liveLabel", "Open live site")
    arrow_x = 18 + round(len(cta) * 6.8) + 8
    parts.append(text_el(18, 154, cta, t.text_primary, size=12, weight=600))
    parts.append(
        f'  <path d="M{arrow_x} 150h10m-3.5-3.5L{arrow_x + 10} 150l-3.5 3.5" stroke="{t.accent}" '
        f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />'
    )

    return svg_wrap(w, h, "\n".join(parts), f"{proj['name']} visual")


def render_stack_block(t: Theme, group: dict) -> str:
    w, h = COL_W, 92
    parts = [
        text_el(0, 20, group["title"], t.text_primary, size=15, weight=600),
        text_el(0, 42, group["subtitle"], t.text_secondary, size=13, weight=400),
    ]
    icon_kind = {"frontend": "box", "backend": "code", "security": "shield", "delivery": "diamond"}.get(
        group["id"], "dot"
    )
    cx = 0.0
    for item in group["items"]:
        parts.append(mini_icon(icon_kind, cx, 58, t.accent_text))
        parts.append(text_el(cx + 18, 70, item, t.text_primary, size=12, weight=500))
        cx += 18 + round(len(item) * 6.8) + 16

    return svg_wrap(w, h, "\n".join(parts), group["title"])


def render_now_left(t: Theme, p: dict) -> str:
    w, h = COL_W, 88
    parts = [
        text_el(0, 20, p["education"], t.text_primary, size=15, weight=600),
        text_el(0, 42, p["availability"], t.accent_text, size=13, weight=500),
        text_el(0, 64, "Building MERN, TypeScript & defensive security tools.", t.text_secondary, size=13),
    ]
    return svg_wrap(w, h, "\n".join(parts), p["education"])


def render_now_right(t: Theme, p: dict) -> str:
    w, h = COL_W, 88
    parts = [
        text_el(0, 20, "Problem solving & security labs", t.text_primary, size=15, weight=600),
        text_el(0, 42, p["dsaSummary"], t.text_secondary, size=13),
        text_el(0, 64, p["securitySummary"], t.text_secondary, size=13),
    ]
    return svg_wrap(w, h, "\n".join(parts), "Problem solving and security labs")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.svg"):
        old.unlink()

    profile = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    seen_links: dict[str, dict] = {}
    for lk in profile["topLinks"] + profile["footerLinks"]:
        seen_links[lk["id"]] = lk

    for t in THEMES:
        (OUT_DIR / f"hero-{t.name}.svg").write_text(render_hero(t, profile), encoding="utf-8")

        for lk in seen_links.values():
            (OUT_DIR / f"link-{lk['id']}-{t.name}.svg").write_text(
                render_link_pill(t, lk), encoding="utf-8"
            )

        for proj in profile["projects"]:
            (OUT_DIR / f"project-{proj['id']}-{t.name}.svg").write_text(
                render_project_card(t, proj), encoding="utf-8"
            )
            (OUT_DIR / f"art-{proj['id']}-{t.name}.svg").write_text(
                render_project_art(t, proj), encoding="utf-8"
            )

        for grp in profile["stackGroups"]:
            (OUT_DIR / f"stack-{grp['id']}-{t.name}.svg").write_text(
                render_stack_block(t, grp), encoding="utf-8"
            )

        (OUT_DIR / f"now-left-{t.name}.svg").write_text(render_now_left(t, profile), encoding="utf-8")
        (OUT_DIR / f"now-right-{t.name}.svg").write_text(render_now_right(t, profile), encoding="utf-8")

    print(f"Rendered distinct section SVGs to {OUT_DIR}")


if __name__ == "__main__":
    main()
