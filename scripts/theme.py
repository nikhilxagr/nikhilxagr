"""Shared visual tokens, typography, and SVG helpers for nikhilxagr profile assets."""

from __future__ import annotations

import html
from dataclasses import dataclass


FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    surface: str
    surface_alt: str
    border: str
    border_strong: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent: str
    accent_bright: str
    accent_soft: str
    accent_border: str
    accent_text: str
    cyan: str
    violet: str
    amber: str
    heat_0: str
    heat_1: str
    heat_2: str
    heat_3: str
    heat_4: str
    dot_grid: str


DARK = Theme(
    name="dark",
    bg="#0d1117",
    surface="#121821",
    surface_alt="#18202c",
    border="#26303d",
    border_strong="#344254",
    text_primary="#f0f6fc",
    text_secondary="#a5b1c2",
    text_muted="#728094",
    accent="#10b981",
    accent_bright="#34d399",
    accent_soft="#10b9811c",
    accent_border="#10b9814d",
    accent_text="#34d399",
    cyan="#38bdf8",
    violet="#a78bfa",
    amber="#f59e0b",
    heat_0="#161d27",
    heat_1="#0e4429",
    heat_2="#006d32",
    heat_3="#26a641",
    heat_4="#39d353",
    dot_grid="#ffffff10",
)

LIGHT = Theme(
    name="light",
    bg="#ffffff",
    surface="#f8fafc",
    surface_alt="#f1f5f9",
    border="#dbe3ec",
    border_strong="#cbd5e1",
    text_primary="#0f172a",
    text_secondary="#475569",
    text_muted="#64748b",
    accent="#059669",
    accent_bright="#10b981",
    accent_soft="#ecfdf5",
    accent_border="#a7f3d0",
    accent_text="#047857",
    cyan="#0284c7",
    violet="#7c3aed",
    amber="#d97706",
    heat_0="#ebedf0",
    heat_1="#9be9a8",
    heat_2="#40c463",
    heat_3="#30a14e",
    heat_4="#216e39",
    dot_grid="#0f172a10",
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


def card_shell(t: Theme, width: int, height: int, radius: int = 12) -> str:
    return (
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" '
        f'rx="{radius}" fill="{t.bg}" stroke="{t.border}" />'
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


def pill(
    t: Theme,
    x: float,
    y: float,
    label: str,
    *,
    height: int = 24,
    pad_x: int = 10,
    font_size: int = 11,
    accent: bool = False,
    mono: bool = False,
    char_width: float = 6.3,
) -> tuple[str, float]:
    w = round(len(label) * char_width + pad_x * 2)
    fill = t.accent_soft if accent else t.surface
    stroke = t.accent_border if accent else t.border
    txt_fill = t.accent_text if accent else t.text_secondary
    ff = FONT_MONO if mono else FONT_SANS
    ty = y + height / 2 + font_size * 0.35
    svg = (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{height}" rx="6" '
        f'fill="{fill}" stroke="{stroke}" />\n'
        f'  <text x="{x + pad_x}" y="{ty:.1f}" fill="{txt_fill}" font-family="{ff}" '
        f'font-size="{font_size}" font-weight="500">{esc(label)}</text>'
    )
    return svg, w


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
