"""Minimal open-canvas visual tokens and SVG helpers for nikhilxagr profile."""

from __future__ import annotations

import html
from dataclasses import dataclass

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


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
    accent_text: str
    cyan: str
    amber: str
    violet: str
    heat_0: str
    heat_1: str
    heat_2: str
    heat_3: str
    heat_4: str


DARK = Theme(
    name="dark",
    surface="#161b22",
    surface_subtle="#1f2630",
    border="#2a323d",
    border_strong="#3b4554",
    text_primary="#f0f6fc",
    text_secondary="#9da7b3",
    text_muted="#6e7781",
    accent="#10b981",
    accent_soft="#10b98122",
    accent_text="#34d399",
    cyan="#38bdf8",
    amber="#f59e0b",
    violet="#a78bfa",
    heat_0="#161b22",
    heat_1="#0e4429",
    heat_2="#006d32",
    heat_3="#26a641",
    heat_4="#39d353",
)

LIGHT = Theme(
    name="light",
    surface="#f6f8fa",
    surface_subtle="#eaeef2",
    border="#d8dee4",
    border_strong="#afb8c1",
    text_primary="#1f2328",
    text_secondary="#59636e",
    text_muted="#6e7781",
    accent="#059669",
    accent_soft="#ecfdf5",
    accent_text="#047857",
    cyan="#0284c7",
    amber="#d97706",
    violet="#7c3aed",
    heat_0="#ebedf0",
    heat_1="#9be9a8",
    heat_2="#40c463",
    heat_3="#30a14e",
    heat_4="#216e39",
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
    size: int = 13,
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
