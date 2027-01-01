"""Render editorial open-canvas SVG sections and product visuals for nikhilxagr."""

from __future__ import annotations

import json
from pathlib import Path

from theme import (
    FONT_SANS,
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


def tech_icon(kind: str, x: float, y: float, color: str) -> str:
    """Crisp 15x15 monochrome tech/link icons positioned at (x, y)."""
    svgs = {
        "coffee": (
            f'<path d="M2.5 5.5h7.5v4a3.2 3.2 0 0 1-3.2 3.2H5.7a3.2 3.2 0 0 1-3.2-3.2v-4z" stroke="{color}" stroke-width="1.4" />'
            f'<path d="M10 6.5h1.4a1.6 1.6 0 0 1 0 3.2H10" stroke="{color}" stroke-width="1.4" />'
            f'<path d="M4.8 2.5v1.3M7.5 2v1.8" stroke="{color}" stroke-width="1.4" stroke-linecap="round" />'
        ),
        "react": (
            f'<circle cx="7.5" cy="7.5" r="1.4" fill="{color}" />'
            f'<ellipse cx="7.5" cy="7.5" rx="6" ry="2.4" stroke="{color}" stroke-width="1.2" />'
            f'<ellipse cx="7.5" cy="7.5" rx="6" ry="2.4" stroke="{color}" stroke-width="1.2" transform="rotate(60 7.5 7.5)" />'
            f'<ellipse cx="7.5" cy="7.5" rx="6" ry="2.4" stroke="{color}" stroke-width="1.2" transform="rotate(120 7.5 7.5)" />'
        ),
        "nextjs": (
            f'<circle cx="7.5" cy="7.5" r="6" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M5.2 10.2V4.8l5 6.4M9.8 4.8v3.6" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />'
        ),
        "ts": (
            f'<rect x="1.5" y="1.5" width="12" height="12" rx="2" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M4 6h4M6 6v5M9.2 8.2c0-.8.6-1.2 1.4-1.2.6 0 1.1.2 1.4.6M9.2 10.2c.3.4.8.6 1.4.6.8 0 1.4-.4 1.4-1.1 0-1.4-2.8-.6-2.8-1.5" stroke="{color}" stroke-width="1.1" stroke-linecap="round" />'
        ),
        "tailwind": (
            f'<path d="M2.5 6.5c.8-1.6 2.1-2.2 3.8-1.8 1.3.3 1.9 1.3 2.9 1.6 1 .3 2-.1 2.8-1.3-.8 1.6-2.1 2.2-3.8 1.8-1.3-.3-1.9-1.3-2.9-1.6-1-.3-2 .1-2.8 1.3z" fill="{color}" />'
            f'<path d="M1.5 10c.8-1.6 2.1-2.2 3.8-1.8 1.3.3 1.9 1.3 2.9 1.6 1 .3 2-.1 2.8-1.3-.8 1.6-2.1 2.2-3.8 1.8-1.3-.3-1.9-1.3-2.9-1.6-1-.3-2 .1-2.8 1.3z" fill="{color}" />'
        ),
        "node": (
            f'<path d="M7.5 1.8l5 2.8v5.8l-5 2.8-5-2.8V4.6l5-2.8z" stroke="{color}" stroke-width="1.3" stroke-linejoin="round" />'
            f'<path d="M5.5 9.2V5.8l4 3.4V5.8" stroke="{color}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" />'
        ),
        "express": (
            f'<path d="M2.5 5.5h4M2.5 7.5h3.2M2.5 9.5h4M8.5 5.5l4 4M12.5 5.5l-4 4" stroke="{color}" stroke-width="1.3" stroke-linecap="round" />'
        ),
        "mongo": (
            f'<path d="M7.5 2C5.2 4.6 4.5 6.8 4.5 8.8c0 1.9 1.2 3.2 3 3.8 1.8-.6 3-1.9 3-3.8C10.5 6.8 9.8 4.6 7.5 2z" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M7.5 5v8.2" stroke="{color}" stroke-width="1.2" stroke-linecap="round" />'
        ),
        "socket": (
            f'<circle cx="7.5" cy="7.5" r="5.8" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M8.5 4.2L5.5 7.8h3.2l-1.8 3.2 3.6-4H7.2l1.3-2.8z" fill="{color}" />'
        ),
        "shield": (
            f'<path d="M7.5 1.8l4.8 2v3.6c0 3-2 5-4.8 5.9-2.8-.9-4.8-2.9-4.8-5.9V3.8l4.8-2z" stroke="{color}" stroke-width="1.3" stroke-linejoin="round" />'
            f'<path d="M5.5 7.5l1.4 1.4 2.8-2.8" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />'
        ),
        "lock": (
            f'<rect x="3" y="6.8" width="9" height="6" rx="1.5" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M5 6.8V5a2.5 2.5 0 0 1 5 0v1.8" stroke="{color}" stroke-width="1.3" stroke-linecap="round" />'
        ),
        "radar": (
            f'<circle cx="7.5" cy="7.5" r="5.8" stroke="{color}" stroke-width="1.3" />'
            f'<circle cx="7.5" cy="7.5" r="2.6" stroke="{color}" stroke-width="1.2" />'
            f'<path d="M7.5 7.5l3.8-3.8" stroke="{color}" stroke-width="1.3" stroke-linecap="round" />'
        ),
        "terminal": (
            f'<rect x="1.8" y="2.5" width="11.4" height="10" rx="1.8" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M4.2 5.8L6.5 7.6 4.2 9.4M7.5 9.4h3" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />'
        ),
        "python": (
            f'<path d="M7.5 2.2c-2.2 0-2.4 1-2.4 2v1.3h4.2v.6H4.2c-1.2 0-2 .8-2 2.4s.8 2.4 2 2.4h1V9.5c0-1 .8-1.8 1.8-1.8h2.6c.9 0 1.6-.7 1.6-1.6V4.2c0-1-.7-2-2.4-2z" stroke="{color}" stroke-width="1.2" />'
            f'<circle cx="6.3" cy="3.8" r="0.6" fill="{color}" />'
        ),
        "docker": (
            f'<path d="M2 8.2h9.8c0 2.5-1.8 4.3-5.2 4.3-2.9 0-4.6-1.5-4.6-4.3z" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M4 5.8h1.8v2.2H4zM6.4 5.8h1.8v2.2H6.4zM6.4 3.5h1.8v2H6.4zM8.8 5.8h1.8v2.2H8.8z" stroke="{color}" stroke-width="1.1" />'
        ),
        "vercel": (
            f'<path d="M7.5 2.6L13 12H2L7.5 2.6z" fill="{color}" />'
        ),
        "git": (
            f'<circle cx="4.5" cy="3.8" r="1.4" stroke="{color}" stroke-width="1.3" />'
            f'<circle cx="4.5" cy="11.2" r="1.4" stroke="{color}" stroke-width="1.3" />'
            f'<circle cx="10.5" cy="6.2" r="1.4" stroke="{color}" stroke-width="1.3" />'
            f'<path d="M4.5 5.2v4.6M4.5 8.5c2 0 6-.2 6-1" stroke="{color}" stroke-width="1.3" stroke-linecap="round" />'
        ),
    }
    body = svgs.get(kind, svgs["git"])
    return f'  <g transform="translate({x}, {y})">{body}</g>'


def render_name(t: Theme, p: dict) -> str:
    w, h = COL_W, 92
    parts = [
        text_el(0, 38, p["name"], t.text_primary, size=32, weight=700, letter_spacing="-0.025em"),
        text_el(0, 64, "Lucknow, India  ·  Open for SWE Internships", t.text_muted, size=13, weight=400),
    ]
    return svg_wrap(w, h, "\n".join(parts), p["name"])


def render_intro(t: Theme, p: dict) -> str:
    w, h = COL_W, 92
    parts = [
        text_el(0, 22, p["role"], t.text_primary, size=15, weight=600),
    ]
    lines = wrap_lines(p["tagline"], 52)
    for i, line in enumerate(lines[:3]):
        parts.append(text_el(0, 44 + i * 20, line, t.text_secondary, size=14, weight=400))
    return svg_wrap(w, h, "\n".join(parts), p["role"])


def render_link(t: Theme, link: dict) -> str:
    """Clean editorial underlined link (no pill box), with subtle coffee icon when flagged."""
    label = link["label"]
    is_coffee = bool(link.get("coffee"))
    h = 28
    text_w = round(len(label) * 7.4)
    if is_coffee:
        w = 20 + text_w + 18
        parts = [
            tech_icon("coffee", 0, 3, t.accent),
            text_el(20, 16, label, t.text_primary, size=14, weight=600),
            f'  <line x1="0" y1="24" x2="26" y2="24" stroke="{t.accent}" stroke-width="2" />',
        ]
    else:
        w = text_w + 18
        parts = [
            text_el(0, 16, label, t.text_primary, size=14, weight=600),
            f'  <line x1="0" y1="24" x2="26" y2="24" stroke="{t.accent}" stroke-width="2" />',
        ]
    return svg_wrap(w, h, "\n".join(parts), label)


def render_project_card(t: Theme, proj: dict) -> str:
    """Clean human editorial project card (390x154)."""
    w, h = COL_W, 154
    parts = [
        text_el(0, 24, proj["name"], t.text_primary, size=22, weight=700, letter_spacing="-0.02em"),
    ]
    desc_lines = wrap_lines(proj["description"], 54)
    for i, line in enumerate(desc_lines[:3]):
        parts.append(text_el(0, 50 + i * 20, line, t.text_secondary, size=14, weight=400))

    stack_y = 50 + len(desc_lines[:3]) * 20 + 6
    parts.append(text_el(0, stack_y, proj["stack"], t.text_muted, size=12, weight=400))

    cta = "Read the source"
    cta_w = round(len(cta) * 7.2)
    parts.append(text_el(0, 138, cta, t.text_primary, size=13.5, weight=600))
    parts.append(f'  <line x1="0" y1="145" x2="{cta_w}" y2="145" stroke="{t.accent}" stroke-width="1.8" />')

    return svg_wrap(w, h, "\n".join(parts), proj["name"])


def render_project_art(t: Theme, proj: dict) -> str:
    """Quiet architectural visual using only surface neutrals + one accent (390x154)."""
    w, h = COL_W, 154
    pid = proj["id"]
    parts: list[str] = []

    if pid == "vistagram":
        tiles = [(16, "Feed"), (102, "Reels"), (188, "Stories"), (274, "Chat")]
        for idx, (tx, lbl) in enumerate(tiles):
            parts.append(f'  <rect x="{tx}" y="8" width="74" height="84" rx="8" fill="{t.surface}" stroke="{t.border}" />')
            if idx == 0:
                parts.append(f'  <circle cx="{tx + 53}" cy="28" r="6.5" fill="{t.accent}" />')
                parts.append(f'  <path d="M{tx + 12} 74 L{tx + 34} 48 L{tx + 50} 64 L{tx + 59} 54 L{tx + 66} 74 Z" fill="{t.accent_soft}" stroke="{t.accent}" stroke-width="1.4" />')
            elif idx == 1:
                parts.append(f'  <circle cx="{tx + 37}" cy="50" r="15" fill="{t.surface_subtle}" stroke="{t.border_strong}" />')
                parts.append(f'  <path d="M{tx + 33} 43 L{tx + 45} 50 L{tx + 33} 57 Z" fill="{t.accent}" />')
            elif idx == 2:
                heights = [14, 26, 18, 32, 22, 16, 24]
                for bi, bh in enumerate(heights):
                    bx = tx + 14 + bi * 7
                    by = 50 - bh / 2
                    col = t.accent if bi in (2, 3, 4) else t.border_strong
                    parts.append(f'  <rect x="{bx}" y="{by:.1f}" width="4" height="{bh}" rx="2" fill="{col}" />')
            else:
                parts.append(f'  <rect x="{tx + 13}" y="30" width="38" height="9" rx="4.5" fill="{t.border}" />')
                parts.append(f'  <rect x="{tx + 23}" y="47" width="38" height="9" rx="4.5" fill="{t.accent}" />')
                parts.append(f'  <rect x="{tx + 13}" y="64" width="28" height="9" rx="4.5" fill="{t.border}" />')
            parts.append(text_el(tx + 37, 110, lbl, t.text_muted, size=12, weight=400, anchor="middle"))

    elif pid == "whatsapp":
        parts.append(f'  <circle cx="54" cy="48" r="24" stroke="{t.accent}" stroke-width="2.4" stroke-dasharray="48 6 48 6" />')
        parts.append(f'  <circle cx="54" cy="48" r="17" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(54, 52, "24h", t.text_primary, size=12, weight=600, anchor="middle"))
        parts.append(text_el(54, 92, "Status", t.text_muted, size=12, anchor="middle"))

        parts.append(f'  <rect x="116" y="12" width="160" height="26" rx="10" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="130" y="22" width="90" height="6" rx="3" fill="{t.border_strong}" />')

        parts.append(f'  <rect x="166" y="48" width="186" height="26" rx="10" fill="{t.accent_soft}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(f'  <rect x="180" y="58" width="110" height="6" rx="3" fill="{t.accent}" />')
        parts.append(f'  <path d="M324 62l3 3 6-6M330 62l3 3 6-6" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="116" y="84" width="60" height="22" rx="11" fill="{t.surface}" stroke="{t.border}" />')
        for di, dx in enumerate([134, 146, 158]):
            parts.append(f'  <circle cx="{dx}" cy="95" r="2.6" fill="{t.accent if di == 2 else t.text_muted}" />')
        parts.append(text_el(190, 99, "Live sockets", t.text_muted, size=12))

    elif pid == "uber":
        parts.append(f'  <rect x="16" y="10" width="162" height="88" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <path d="M38 78 C68 78, 70 32, 154 32" stroke="{t.accent}" stroke-width="2" stroke-dasharray="4 4" fill="none" />')
        parts.append(f'  <circle cx="38" cy="78" r="5" fill="{t.accent}" />')
        parts.append(f'  <circle cx="154" cy="32" r="5" fill="{t.text_primary}" stroke="{t.accent}" stroke-width="2" />')
        parts.append(text_el(38, 62, "Pickup", t.text_muted, size=11))
        parts.append(text_el(154, 50, "Drop", t.text_muted, size=11, anchor="end"))

        parts.append(f'  <rect x="194" y="10" width="164" height="39" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(206, 28, "Rider & driver auth", t.text_primary, size=12, weight=600))
        parts.append(text_el(206, 42, "Validated registration", t.text_muted, size=11))

        parts.append(f'  <rect x="194" y="59" width="164" height="39" rx="8" fill="{t.surface}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(text_el(206, 77, "JWT session layer", t.accent, size=12, weight=600))
        parts.append(text_el(206, 91, "bcrypt + Mongoose", t.text_muted, size=11))

    elif pid == "snapurl":
        parts.append(f'  <rect x="16" y="12" width="210" height="32" rx="7" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(28, 32, "https://long-url.example/...", t.text_muted, size=12))

        parts.append(f'  <path d="M121 48v14m-4-4l4 4 4-4" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="16" y="66" width="210" height="32" rx="7" fill="{t.accent_soft}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(text_el(28, 86, "snapurl.app/x9k2m", t.text_primary, size=12.5, weight=600))

        parts.append(f'  <rect x="242" y="12" width="116" height="86" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(254, 30, "Clicks", t.text_muted, size=11.5))
        bars = [18, 30, 24, 42, 34]
        for bi, bh in enumerate(bars):
            bx = 258 + bi * 18
            by = 86 - bh
            col = t.accent if bi == 3 else t.border_strong
            parts.append(f'  <rect x="{bx}" y="{by}" width="10" height="{bh}" rx="2" fill="{col}" />')

    else:  # vaultguard
        parts.append(f'  <rect x="16" y="12" width="136" height="80" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="30" y="28" width="52" height="6" rx="3" fill="{t.border_strong}" />')
        for di in range(8):
            parts.append(f'  <circle cx="{34 + di * 12}" cy="52" r="3.5" fill="{t.accent}" />')
        parts.append(text_el(30, 78, "AES-256-GCM", t.text_muted, size=11))
        parts.append(text_el(84, 110, "Encrypted", t.text_muted, size=12, anchor="middle"))

        parts.append(f'  <line x1="164" y1="52" x2="202" y2="52" stroke="{t.accent}" stroke-width="1.6" />')
        parts.append(f'  <path d="M196 47l6 5-6 5" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="208" y="22" width="76" height="60" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(246, 50, "Argon2", t.text_primary, size=13, weight=600, anchor="middle"))
        parts.append(text_el(246, 68, "MV3 Fill", t.text_muted, size=11, anchor="middle"))
        parts.append(text_el(246, 110, "Derived", t.text_muted, size=12, anchor="middle"))

        parts.append(f'  <circle cx="332" cy="52" r="23" fill="{t.accent}" />')
        parts.append(f'  <path d="M322 52l7 7 13-13" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />')
        parts.append(text_el(332, 110, "Unlocked", t.text_muted, size=12, anchor="middle"))

    cta = proj.get("liveLabel", "Open the live site")
    cta_w = round(len(cta) * 7.1)
    parts.append(text_el(16, 138, cta, t.text_primary, size=13.5, weight=600))
    parts.append(f'  <line x1="16" y1="145" x2="{16 + cta_w}" y2="145" stroke="{t.accent}" stroke-width="1.8" />')

    return svg_wrap(w, h, "\n".join(parts), f"{proj['name']} visual")


def render_stack_block(t: Theme, group: dict) -> str:
    """Clean capability group with distinct monochrome tech icons (390x92)."""
    w, h = COL_W, 92
    parts = [
        text_el(0, 20, group["title"], t.text_primary, size=15.5, weight=600),
        text_el(0, 42, group["subtitle"], t.text_secondary, size=13.5, weight=400),
    ]
    cx = 0.0
    for item in group["items"]:
        parts.append(tech_icon(item["icon"], cx, 57, t.text_secondary))
        parts.append(text_el(cx + 20, 69, item["name"], t.text_primary, size=13, weight=500))
        cx += 20 + round(len(item["name"]) * 7.1) + 18

    return svg_wrap(w, h, "\n".join(parts), group["title"])


def render_now_left(t: Theme, p: dict) -> str:
    w, h = COL_W, 108
    parts = [
        text_el(0, 20, p["role"], t.text_primary, size=15.5, weight=600),
        text_el(0, 42, p["availability"], t.text_secondary, size=13.5, weight=400),
        text_el(0, 68, "Full-stack MERN & Next.js delivery", t.text_muted, size=13.5),
        text_el(0, 90, "OWASP Top 10 & defensive security", t.text_muted, size=13.5),
    ]
    return svg_wrap(w, h, "\n".join(parts), p["role"])


def render_now_right(t: Theme, p: dict) -> str:
    w, h = COL_W, 108
    parts = [
        text_el(0, 20, p["educationTitle"], t.text_primary, size=15.5, weight=600),
        text_el(0, 42, p["educationPlace"], t.text_secondary, size=13.5, weight=400),
        text_el(0, 68, p["dsaSummary"], t.text_muted, size=13.5),
        text_el(0, 90, p["securitySummary"], t.text_muted, size=13.5),
    ]
    return svg_wrap(w, h, "\n".join(parts), p["educationTitle"])


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.svg"):
        old.unlink()

    profile = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    seen_links: dict[str, dict] = {}
    for lk in profile["topLinks"] + profile["footerLinks"]:
        seen_links[lk["id"]] = lk

    for t in THEMES:
        (OUT_DIR / f"name-{t.name}.svg").write_text(render_name(t, profile), encoding="utf-8")
        (OUT_DIR / f"intro-{t.name}.svg").write_text(render_intro(t, profile), encoding="utf-8")

        for lk in seen_links.values():
            (OUT_DIR / f"link-{lk['id']}-{t.name}.svg").write_text(
                render_link(t, lk), encoding="utf-8"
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

    print(f"Rendered editorial section SVGs to {OUT_DIR}")


if __name__ == "__main__":
    main()
