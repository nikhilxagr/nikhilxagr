"""Fetch GitHub activity & repo metrics and render telemetry SVGs (stdlib only)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

from theme import (
    FONT_MONO,
    FONT_SANS,
    THEMES,
    Theme,
    card_shell,
    svg_wrap,
    text_el,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile.json"
OUT_DIR = ROOT / "assets" / "generated"


def http_get(url: str, token: str | None = None) -> str:
    headers = {"User-Agent": "nikhilxagr-profile-builder"}
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
        headers["Accept"] = "application/vnd.github+json"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_contributions(html_text: str) -> list[tuple[str, int, int]]:
    cells = re.findall(
        r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"[^>]*data-level="(\d+)"',
        html_text,
    )
    tips = dict(re.findall(r'for="([^"]+)"[^>]*>([^<]+)<', html_text))
    days: list[tuple[str, int, int]] = []
    for date_str, cid, lvl in cells:
        tip = tips.get(cid, "")
        m = re.match(r"(\d+)\s+contribution", tip)
        cnt = int(m.group(1)) if m else 0
        days.append((date_str, cnt, int(lvl)))
    days.sort(key=lambda item: item[0])
    return days


def compute_stats(days: list[tuple[str, int, int]]) -> dict:
    total = sum(c for _, c, _ in days)
    active_days = sum(1 for _, c, _ in days if c > 0)
    best_date, best_count, _ = max(days, key=lambda x: x[1]) if days else ("", 0, 0)

    longest = 0
    run = 0
    for _, c, _ in days:
        if c > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    rev = list(reversed(days))
    current = 0
    start_idx = 0 if (rev and rev[0][1] > 0) else 1
    for _, c, _ in rev[start_idx:]:
        if c > 0:
            current += 1
        else:
            break

    monthly: dict[str, int] = defaultdict(int)
    for d, c, _ in days:
        monthly[d[:7]] += c
    month_items = sorted(monthly.items())[-12:]

    avg = total / len(days) if days else 0.0
    return {
        "days": days,
        "total": total,
        "activeDays": active_days,
        "avgPerDay": round(avg, 1),
        "bestDate": best_date,
        "bestCount": best_count,
        "longestStreak": longest,
        "currentStreak": current,
        "monthly": month_items,
        "startDate": days[0][0] if days else "",
        "endDate": days[-1][0] if days else "",
    }


def fetch_all_data(profile: dict, cache_dir: Path | None = None) -> dict:
    username = profile["username"]
    excluded = set(profile.get("excludedReposFromLangs", []))
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    if cache_dir and (cache_dir / "nikhil_contributions.html").exists():
        contrib_html = (cache_dir / "nikhil_contributions.html").read_text(encoding="utf-8")
    else:
        contrib_html = http_get(f"https://github.com/users/{username}/contributions", token)

    stats = compute_stats(parse_contributions(contrib_html))

    if cache_dir and (cache_dir / "telemetry_cache.json").exists():
        repo_meta = json.loads((cache_dir / "telemetry_cache.json").read_text(encoding="utf-8"))
        return {**stats, **repo_meta}

    user_json = json.loads(http_get(f"https://api.github.com/users/{username}", token))
    repos_json = json.loads(
        http_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated", token)
    )

    own_repos = [r for r in repos_json if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos_json)

    lang_bytes: dict[str, int] = defaultdict(int)
    for r in own_repos:
        if r["name"] in excluded:
            continue
        try:
            langs = json.loads(http_get(r["languages_url"], token))
            for k, v in langs.items():
                lang_bytes[k] += int(v)
        except Exception:
            continue

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = [
        {
            "name": k,
            "bytes": v,
            "pct": round((v / total_bytes) * 100, 1),
        }
        for k, v in sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    ]

    try:
        pr_json = json.loads(
            http_get(f"https://api.github.com/search/issues?q=author:{username}+type:pr", token)
        )
        total_prs = int(pr_json.get("total_count", 0))
    except Exception:
        total_prs = 0

    return {
        **stats,
        "publicRepos": int(user_json.get("public_repos", len(repos_json))),
        "ownRepos": len(own_repos),
        "totalStars": total_stars,
        "totalPrs": total_prs,
        "languages": top_langs,
    }


def fmt_date_range(start: str, end: str) -> str:
    if not start or not end:
        return "Past 12 months"
    s = dt.date.fromisoformat(start)
    e = dt.date.fromisoformat(end)
    return f"{s.strftime('%b %Y')} - {e.strftime('%b %Y')}"


def render_telemetry_card(t: Theme, data: dict) -> str:
    w, h = 400, 188
    parts = [card_shell(t, w, h, 12)]

    parts.append(text_el(20, 28, "Contribution cadence", t.text_primary, size=14, weight=600))
    parts.append(
        text_el(
            w - 20,
            28,
            fmt_date_range(data["startDate"], data["endDate"]),
            t.text_muted,
            size=11,
            weight=500,
            font=FONT_MONO,
            anchor="end",
        )
    )

    kpis = [
        (f"{data['total']:,}", "Contributions"),
        (f"{data['longestStreak']}d", "Longest streak"),
        (f"{data['avgPerDay']} / d", f"Peak {data['bestCount']}"),
    ]
    for i, (val, lbl) in enumerate(kpis):
        kx = 20 + i * 124
        parts.append(
            f'  <rect x="{kx}" y="42" width="112" height="52" rx="8" fill="{t.surface}" stroke="{t.border}" />'
        )
        parts.append(
            text_el(
                kx + 12,
                66,
                val,
                t.accent_text if i == 1 else t.text_primary,
                size=17,
                weight=600,
                font=FONT_MONO,
            )
        )
        parts.append(text_el(kx + 12, 83, lbl, t.text_muted, size=11, weight=400))

    # Monthly output column chart
    parts.append(text_el(20, 114, "Monthly output", t.text_muted, size=11, weight=500))
    monthly = data["monthly"]
    max_m = max((v for _, v in monthly), default=1) or 1
    bar_base_y = 158
    max_bar_h = 34
    for i, (ym, cnt) in enumerate(monthly):
        bx = 24 + i * 30
        bh = max(3, round((cnt / max_m) * max_bar_h))
        by = bar_base_y - bh
        is_peak = cnt == max_m
        fill = t.accent if is_peak else (t.accent_bright if i == len(monthly) - 1 else t.border_strong)
        parts.append(f'  <rect x="{bx}" y="{by}" width="18" height="{bh}" rx="3" fill="{fill}" />')
        m_label = dt.date.fromisoformat(f"{ym}-01").strftime("%b")[0]
        parts.append(
            text_el(bx + 9, 173, m_label, t.text_muted, size=10, weight=500, font=FONT_MONO, anchor="middle")
        )

    return svg_wrap(w, h, "\n".join(parts), "GitHub contribution cadence")


def render_languages_card(t: Theme, data: dict) -> str:
    w, h = 400, 188
    parts = [card_shell(t, w, h, 12)]

    parts.append(text_el(20, 28, "Repository footprint", t.text_primary, size=14, weight=600))
    parts.append(
        text_el(
            w - 20,
            28,
            f"{data['ownRepos']} authored · {data['publicRepos']} public",
            t.text_muted,
            size=11,
            weight=500,
            font=FONT_MONO,
            anchor="end",
        )
    )

    palette = [t.accent, t.cyan, t.amber, t.violet, t.text_muted]
    langs = data["languages"]
    total_pct = sum(l["pct"] for l in langs) or 100.0

    # Multi-segment stacked bar
    bar_w = 360
    parts.append(f'  <rect x="20" y="42" width="{bar_w}" height="8" rx="4" fill="{t.surface_alt}" />')
    cx = 20.0
    for i, lang in enumerate(langs):
        seg_w = max(4.0, (lang["pct"] / max(total_pct, 100.0)) * bar_w)
        if cx + seg_w > 20 + bar_w:
            seg_w = 20 + bar_w - cx
        parts.append(
            f'  <rect x="{cx:.1f}" y="42" width="{seg_w:.1f}" height="8" rx="2" fill="{palette[i % len(palette)]}" />'
        )
        cx += seg_w + 1.5

    # Language rows
    for i, lang in enumerate(langs[:4]):
        ry = 72 + i * 21
        col = palette[i % len(palette)]
        parts.append(f'  <circle cx="25" cy="{ry - 4}" r="3.5" fill="{col}" />')
        parts.append(text_el(36, ry, lang["name"], t.text_primary, size=12, weight=500))
        track_w = 132
        fill_w = max(4, round((lang["pct"] / 100.0) * track_w))
        parts.append(f'  <rect x="176" y="{ry - 7}" width="{track_w}" height="5" rx="2.5" fill="{t.surface_alt}" />')
        parts.append(f'  <rect x="176" y="{ry - 7}" width="{fill_w}" height="5" rx="2.5" fill="{col}" />')
        parts.append(
            text_el(
                w - 20,
                ry,
                f"{lang['pct']:.1f}%",
                t.text_secondary,
                size=11,
                weight=600,
                font=FONT_MONO,
                anchor="end",
            )
        )

    parts.append(f'  <line x1="20" y1="150" x2="{w - 20}" y2="150" stroke="{t.border}" />')
    footer_items = [
        f"{data['totalStars']} stars",
        f"{data['totalPrs']} pull requests",
        f"{data['activeDays']} active days",
    ]
    parts.append(
        text_el(
            20,
            170,
            "   ·   ".join(footer_items),
            t.text_secondary,
            size=11,
            weight=500,
            font=FONT_MONO,
        )
    )

    return svg_wrap(w, h, "\n".join(parts), "Repository footprint and language share")


def render_heatmap(t: Theme, data: dict) -> str:
    w, h = 804, 144
    parts = [card_shell(t, w, h, 12)]

    parts.append(text_el(20, 26, "52-week contribution matrix", t.text_primary, size=13, weight=600))
    parts.append(
        text_el(
            584,
            26,
            f"Current streak {data['currentStreak']}d",
            t.accent_text,
            size=11,
            weight=600,
            font=FONT_MONO,
            anchor="end",
        )
    )

    # Legend
    heat_cols = [t.heat_0, t.heat_1, t.heat_2, t.heat_3, t.heat_4]
    parts.append(text_el(676, 26, "Less", t.text_muted, size=10, anchor="end"))
    for idx, hc in enumerate(heat_cols):
        parts.append(f'  <rect x="{684 + idx * 14}" y="17" width="10" height="10" rx="2.5" fill="{hc}" />')
    parts.append(text_el(758, 26, "More", t.text_muted, size=10))

    # Build grid aligned by Sunday..Saturday rows (GitHub convention: Sunday=0 .. Saturday=6)
    days = data["days"]
    if days:
        first_dt = dt.date.fromisoformat(days[0][0])
        pad_start = (first_dt.weekday() + 1) % 7  # Sunday=0
        grid_cells: list[tuple[str, int, int] | None] = [None] * pad_start + list(days)
        weeks: list[list[tuple[str, int, int] | None]] = [
            grid_cells[i : i + 7] for i in range(0, len(grid_cells), 7)
        ]
        weeks = weeks[-53:]

        start_x = 54
        start_y = 48
        step = 13.7
        cell = 10.5

        for row_idx, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
            parts.append(
                text_el(
                    44,
                    start_y + row_idx * step + 8.5,
                    lbl,
                    t.text_muted,
                    size=10,
                    font=FONT_MONO,
                    anchor="end",
                )
            )

        last_month = ""
        for col_idx, week in enumerate(weeks):
            x = start_x + col_idx * step
            # Month label on first non-empty day of week when month changes
            first_valid = next((d for d in week if d is not None), None)
            if first_valid:
                m_str = dt.date.fromisoformat(first_valid[0]).strftime("%b")
                if m_str != last_month and col_idx < len(weeks) - 1:
                    parts.append(text_el(x, 42, m_str, t.text_muted, size=10, font=FONT_MONO))
                    last_month = m_str

            for row_idx in range(7):
                item = week[row_idx] if row_idx < len(week) else None
                if item is None:
                    continue
                _, _, lvl = item
                y = start_y + row_idx * step
                fill = heat_cols[min(max(lvl, 0), 4)]
                parts.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}" />')

    return svg_wrap(w, h, "\n".join(parts), "52-week GitHub contribution heatmap")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-dir", type=Path, default=None)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    profile = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    data = fetch_all_data(profile, args.cache_dir)

    for t in THEMES:
        (OUT_DIR / f"telemetry-{t.name}.svg").write_text(render_telemetry_card(t, data), encoding="utf-8")
        (OUT_DIR / f"languages-{t.name}.svg").write_text(render_languages_card(t, data), encoding="utf-8")
        (OUT_DIR / f"heatmap-{t.name}.svg").write_text(render_heatmap(t, data), encoding="utf-8")

    print(
        f"Generated telemetry SVGs: {data['total']} contributions, "
        f"{data['longestStreak']}d longest streak, {data['ownRepos']} own repos"
    )


if __name__ == "__main__":
    main()
