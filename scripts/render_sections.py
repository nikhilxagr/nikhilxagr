"""Render minimal, open-canvas SVG sections and product visuals for nikhilxagr."""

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


def mini_icon(kind: str, x: float, y: float, color: str) -> str:
    """Clean 14x14 1.4px stroke glyph positioned at (x, y)."""
    paths = {
        "coffee": (
            '<path d="M2.5 5h7v4a3 3 0 0 1-3 3h-1a3 3 0 0 1-3-3V5z" />'
            '<path d="M9.5 6h1.3a1.5 1.5 0 0 1 0 3H9.5" />'
            '<path d="M4.5 2.5v1M7 2v1.5" />'
        ),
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


def render_name(t: Theme, p: dict) -> str:
    w, h = COL_W, 98
    parts = [
        text_el(0, 38, p["name"], t.text_primary, size=32, weight=600, letter_spacing="-0.025em"),
        f'  <circle cx="5" cy="64" r="3.5" fill="{t.accent}" />',
        text_el(16, 68, f"{p['location']}  ·  {p['availability']}", t.text_secondary, size=12, weight=500),
    ]
    return svg_wrap(w, h, "\n".join(parts), p["name"])


def render_intro(t: Theme, p: dict) -> str:
    w, h = COL_W, 98
    parts = [
        text_el(0, 22, p["role"], t.accent_text, size=14, weight=600),
    ]
    lines = wrap_lines(p["tagline"], 52)
    for i, line in enumerate(lines):
        parts.append(text_el(0, 46 + i * 20, line, t.text_secondary, size=13, weight=400))
    return svg_wrap(w, h, "\n".join(parts), p["role"])


def render_link(t: Theme, link: dict) -> str:
    label = link["label"]
    accent = bool(link.get("accent"))
    h = 28
    char_w = 7.1
    if accent:
        text_w = round(len(label) * char_w)
        w = 20 + text_w + 18
        parts = [
            mini_icon("coffee", 0, 5, t.amber),
            text_el(19, 17, label, t.text_primary, size=13, weight=600),
            f'  <line x1="0" y1="24" x2="{w - 14}" y2="24" stroke="{t.amber}" stroke-width="1.6" />',
        ]
    else:
        text_w = round(len(label) * char_w)
        w = text_w + 18
        parts = [
            text_el(0, 17, label, t.text_primary, size=13, weight=600),
            f'  <line x1="0" y1="24" x2="{text_w}" y2="24" stroke="{t.border_strong}" stroke-width="1.4" />',
        ]
    return svg_wrap(w, h, "\n".join(parts), label)


def render_project_card(t: Theme, proj: dict) -> str:
    w, h = COL_W, 166
    parts = [
        text_el(0, 26, proj["name"], t.text_primary, size=22, weight=600, letter_spacing="-0.015em"),
    ]
    desc_lines = wrap_lines(proj["description"], 52)
    for i, line in enumerate(desc_lines):
        parts.append(text_el(0, 52 + i * 19, line, t.text_secondary, size=13, weight=400))

    stack_y = 52 + len(desc_lines) * 19 + 8
    parts.append(text_el(0, stack_y, proj["stack"], t.text_muted, size=12, weight=400))

    cta = "Read the source"
    cta_w = round(len(cta) * 7.0)
    parts.append(text_el(0, 148, cta, t.text_primary, size=13, weight=600))
    parts.append(f'  <line x1="0" y1="155" x2="{cta_w}" y2="155" stroke="{t.accent}" stroke-width="1.6" />')

    return svg_wrap(w, h, "\n".join(parts), proj["name"])


def render_project_art(t: Theme, proj: dict) -> str:
    """Minimal, expressive product illustration on open canvas (390x166)."""
    w, h = COL_W, 166
    pid = proj["id"]
    parts: list[str] = []

    if pid == "vistagram":
        tiles = [
            (18, "Feed"),
            (104, "Reels"),
            (190, "Stories"),
            (276, "Chat"),
        ]
        for idx, (tx, lbl) in enumerate(tiles):
            parts.append(f'  <rect x="{tx}" y="14" width="74" height="86" rx="8" fill="{t.surface}" stroke="{t.border}" />')
            if idx == 0:
                parts.append(f'  <circle cx="{tx + 53}" cy="34" r="7" fill="{t.accent}" />')
                parts.append(f'  <path d="M{tx + 11} 80 L{tx + 33} 54 L{tx + 49} 70 L{tx + 59} 60 L{tx + 66} 80 Z" fill="{t.accent_soft}" stroke="{t.accent}" stroke-width="1.3" />')
            elif idx == 1:
                parts.append(f'  <circle cx="{tx + 37}" cy="57" r="16" fill="{t.surface_subtle}" stroke="{t.border_strong}" />')
                parts.append(f'  <path d="M{tx + 33} 50 L{tx + 45} 57 L{tx + 33} 64 Z" fill="{t.accent}" />')
            elif idx == 2:
                heights = [14, 28, 20, 34, 24, 16, 26]
                for bi, bh in enumerate(heights):
                    bx = tx + 14 + bi * 7
                    by = 57 - bh / 2
                    col = t.accent if bi in (2, 3, 4) else t.border_strong
                    parts.append(f'  <rect x="{bx}" y="{by:.1f}" width="4" height="{bh}" rx="2" fill="{col}" />')
            else:
                parts.append(f'  <rect x="{tx + 13}" y="36" width="38" height="10" rx="5" fill="{t.border}" />')
                parts.append(f'  <rect x="{tx + 23}" y="54" width="38" height="10" rx="5" fill="{t.accent}" />')
                parts.append(f'  <rect x="{tx + 13}" y="72" width="28" height="10" rx="5" fill="{t.border}" />')
            parts.append(text_el(tx + 37, 118, lbl, t.text_muted, size=11, weight=500, anchor="middle"))

    elif pid == "whatsapp":
        parts.append(f'  <circle cx="52" cy="56" r="24" stroke="{t.accent}" stroke-width="2.2" stroke-dasharray="48 6 48 6" />')
        parts.append(f'  <circle cx="52" cy="56" r="17" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(52, 60, "24h", t.accent_text, size=11, weight=600, font=FONT_MONO, anchor="middle"))
        parts.append(text_el(52, 102, "Status", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <rect x="114" y="18" width="164" height="28" rx="10" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="128" y="29" width="94" height="6" rx="3" fill="{t.border_strong}" />')

        parts.append(f'  <rect x="168" y="56" width="186" height="28" rx="10" fill="{t.accent_soft}" stroke="{t.accent}" stroke-opacity="0.45" />')
        parts.append(f'  <rect x="182" y="67" width="110" height="6" rx="3" fill="{t.accent}" />')
        parts.append(f'  <path d="M326 71l3 3 6-6M332 71l3 3 6-6" stroke="{t.accent_text}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="114" y="96" width="64" height="22" rx="11" fill="{t.surface}" stroke="{t.border}" />')
        for di, dx in enumerate([134, 146, 158]):
            parts.append(f'  <circle cx="{dx}" cy="107" r="2.8" fill="{t.accent if di == 2 else t.text_muted}" />')
        parts.append(text_el(192, 111, "Socket.IO live", t.text_muted, size=11, font=FONT_MONO))

    elif pid == "vaultguard":
        parts.append(f'  <rect x="18" y="18" width="138" height="84" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="32" y="34" width="52" height="6" rx="3" fill="{t.border_strong}" />')
        for di in range(8):
            parts.append(f'  <circle cx="{36 + di * 12}" cy="58" r="3.5" fill="{t.accent}" />')
        parts.append(text_el(32, 86, "AES-256-GCM", t.text_muted, size=10, font=FONT_MONO))
        parts.append(text_el(87, 120, "Encrypted", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <line x1="168" y1="60" x2="206" y2="60" stroke="{t.accent}" stroke-width="1.6" />')
        parts.append(f'  <path d="M200 55l6 5-6 5" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="212" y="30" width="76" height="60" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(text_el(250, 57, "Argon2", t.text_primary, size=12, weight=600, font=FONT_MONO, anchor="middle"))
        parts.append(text_el(250, 74, "MV3 Fill", t.text_muted, size=10, anchor="middle"))
        parts.append(text_el(250, 120, "Derived", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <circle cx="336" cy="60" r="24" fill="{t.accent}" />')
        parts.append(f'  <path d="M326 60l7 7 14-14" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />')
        parts.append(text_el(336, 120, "Unlocked", t.text_muted, size=11, anchor="middle"))

    else:  # skilltwin
        rows = [
            ("TypeScript", 0.90, t.accent),
            ("Node / API", 0.82, t.accent),
            ("Security", 0.74, t.cyan),
            ("System", 0.62, t.amber),
        ]
        parts.append(f'  <rect x="18" y="16" width="206" height="90" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        for i, (lbl, pct, col) in enumerate(rows):
            ry = 36 + i * 19
            parts.append(text_el(30, ry, lbl, t.text_secondary, size=11, font=FONT_MONO))
            parts.append(f'  <rect x="108" y="{ry - 7}" width="102" height="5" rx="2.5" fill="{t.surface_subtle}" />')
            parts.append(f'  <rect x="108" y="{ry - 7}" width="{round(102 * pct)}" height="5" rx="2.5" fill="{col}" />')
        parts.append(text_el(121, 122, "GitHub match", t.text_muted, size=11, anchor="middle"))

        parts.append(f'  <path d="M230 61h24" stroke="{t.accent}" stroke-width="1.6" />')
        parts.append(f'  <path d="M248 56l6 5-6 5" stroke="{t.accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />')

        parts.append(f'  <rect x="264" y="16" width="96" height="90" rx="8" fill="{t.surface}" stroke="{t.border}" />')
        parts.append(f'  <rect x="278" y="30" width="44" height="6" rx="3" fill="{t.accent}" />')
        parts.append(f'  <rect x="278" y="46" width="68" height="4" rx="2" fill="{t.border_strong}" />')
        parts.append(f'  <rect x="278" y="57" width="56" height="4" rx="2" fill="{t.border_strong}" />')
        parts.append(f'  <rect x="278" y="68" width="62" height="4" rx="2" fill="{t.border_strong}" />')
        parts.append(text_el(278, 92, "LaTeX PDF", t.accent_text, size=10, weight=600, font=FONT_MONO))
        parts.append(text_el(312, 122, "ATS Resume", t.text_muted, size=11, anchor="middle"))

    cta = proj.get("liveLabel", "Open the live site")
    cta_w = round(len(cta) * 6.9)
    parts.append(text_el(18, 148, cta, t.text_primary, size=13, weight=600))
    parts.append(f'  <line x1="18" y1="155" x2="{18 + cta_w}" y2="155" stroke="{t.accent}" stroke-width="1.6" />')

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

    print(f"Rendered minimal section SVGs to {OUT_DIR}")


if __name__ == "__main__":
    main()
