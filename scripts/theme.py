"""Editorial open-canvas visual tokens and SVG helpers for nikhilxagr profile."""

from __future__ import annotations

import html
from dataclasses import dataclass

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


@dataclass(frozen=True)
class Theme:
    name: str
    surface: str
    surface_subtle: str
    border: str
    border_strong: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent: str
    accent_soft: str
    accent_track: str


DARK = Theme(
    name="dark",
    surface="#161b22",
    surface_subtle="#21262d",
    border="#30363d",
    border_strong="#484f58",
    text_primary="#f0f6fc",
    text_secondary="#9da7b3",
    text_muted="#7d8590",
    accent="#10b981",
    accent_soft="#10b98126",
    accent_track="#21262d",
)

LIGHT = Theme(
    name="light",
    surface="#f6f8fa",
    surface_subtle="#eaeef2",
    border="#d0d7de",
    border_strong="#afb8c1",
    text_primary="#1f2328",
    text_secondary="#59636e",
    text_muted="#656d76",
    accent="#059669",
    accent_soft="#0596691c",
    accent_track="#e5e9ee",
)

THEMES = (DARK, LIGHT)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_wrap(width: int, height: int, body: str, label: str = "") -> str:
    aria = f' role="img" aria-label="{esc(label)}"' if label else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none"{aria}>\n'
        f"{body}\n"
        f"</svg>\n"
    )


def text_el(
    x: float,
    y: float,
    content: str,
    fill: str,
    size: int = 14,
    weight: int = 400,
    font: str = FONT_SANS,
    anchor: str = "start",
    letter_spacing: str | None = None,
) -> str:
    ls = f' letter-spacing="{letter_spacing}"' if letter_spacing else ""
    return (
        f'  <text x="{x}" y="{y}" fill="{fill}" font-family="{font}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{ls}>'
        f"{esc(content)}</text>"
    )


def wrap_lines(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines
