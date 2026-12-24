"""Fetch GitHub activity & repo metrics and render minimal telemetry + contribution graph SVGs."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

from theme import FONT_MONO, THEMES, Theme, svg_wrap, text_el

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile.json"
LANG_CACHE_PATH = ROOT / "data" / "languages_cache.json"
OUT_DIR = ROOT / "assets" / "generated"

FULL_W = 784
STREAK_W = 488
PACE_W = 292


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


def fmt_short_date(iso_date: str) -> str:
    if not iso_date:
        return ""
    return dt.date.fromisoformat(iso_date).strftime("%d %b %Y").lstrip("0")


def fmt_month_year(iso_date: str) -> str:
    if not iso_date:
        return ""
    return dt.date.fromisoformat(iso_date).strftime("%b %Y")


def compute_stats(days: list[tuple[str, int, int]]) -> dict:
    total = sum(c for _, c, _ in days)
    active_days = sum(1 for _, c, _ in days if c > 0)
    best_date, best_count, _ = max(days, key=lambda x: x[1]) if days else ("", 0, 0)

    longest = 0
    longest_start = ""
    longest_end = ""
    cur_run = 0
    cur_start = ""
    for d, c, _ in days:
        if c > 0:
            if cur_run == 0:
                cur_start = d
            cur_run += 1
            if cur_run >= longest:
                longest = cur_run
                longest_start = cur_start
                longest_end = d
        else:
            cur_run = 0

    rev = list(reversed(days))
    current = 0
    current_start = ""
    start_idx = 0 if (rev and rev[0][1] > 0) else 1
    for d, c, _ in rev[start_idx:]:
        if c > 0:
            current += 1
            current_start = d
        else:
            break

    weeks: list[tuple[str, int]] = []
    if days:
        for i in range(0, len(days), 7):
            chunk = days[i : i + 7]
            if len(chunk) >= 4 or len(weeks) == 0:
                weeks.append((chunk[0][0], sum(c for _, c, _ in chunk)))

    if current < 100:
        next_milestone = 100
    elif current < 365:
        next_milestone = 365
    elif current < 400:
        next_milestone = 400
    elif current < 500:
        next_milestone = 500
    else:
        next_milestone = ((current // 100) + 1) * 100
    days_to_milestone = max(0, next_milestone - current)

    avg = total / len(days) if days else 0.0
    return {
        "days": days,
        "weeks": weeks[-52:],
        "total": total,
        "activeDays": active_days,
        "avgPerDay": round(avg, 1),
        "bestDate": best_date,
        "bestCount": best_count,
        "longestStreak": longest,
        "longestStart": longest_start,
        "longestEnd": longest_end,
        "currentStreak": current,
        "currentStart": current_start,
        "nextMilestone": next_milestone,
        "daysToMilestone": days_to_milestone,
        "startDate": days[0][0] if days else "",
        "endDate": days[-1][0] if days else "",
    }


def fetch_languages(own_repos: list[dict], excluded: set[str], token: str | None) -> list[dict]:
    targets = [r for r in own_repos if r["name"] not in excluded]
    lang_bytes: dict[str, int] = defaultdict(int)
    succeeded = 0
    for r in targets:
        try:
            langs = json.loads(http_get(r["languages_url"], token))
            for k, v in langs.items():
                lang_bytes[k] += int(v)
            succeeded += 1
        except Exception:
            break

    if succeeded == len(targets) and lang_bytes:
        LANG_CACHE_PATH.write_text(json.dumps(dict(lang_bytes), indent=2), encoding="utf-8")
    elif LANG_CACHE_PATH.exists():
        lang_bytes = defaultdict(int, json.loads(LANG_CACHE_PATH.read_text(encoding="utf-8")))
    else:
        for r in targets:
            if r.get("language"):
                lang_bytes[r["language"]] += max(1, int(r.get("size", 1)))

    total_bytes = sum(lang_bytes.values()) or 1
    return [
        {"name": k, "bytes": v, "pct": round((v / total_bytes) * 100, 1)}
        for k, v in sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    ]


def fetch_all_contributions(username: str, start_year: int, token: str | None) -> list[tuple[str, int, int]]:
    """Fetch full multi-year daily contribution history from start_year through current year."""
    today_iso = dt.date.today().isoformat()
    end_year = dt.date.today().year
    by_date: dict[str, tuple[str, int, int]] = {}
    for yr in range(start_year, end_year + 1):
        html_text = http_get(
            f"https://github.com/users/{username}/contributions?from={yr}-01-01&to={yr}-12-31",
            token,
        )
        for d, c, lvl in parse_contributions(html_text):
            if d <= today_iso:
                by_date[d] = (d, c, lvl)

    ordered = [by_date[k] for k in sorted(by_date)]
    first_active = next((d for d, c, _ in ordered if c > 0), "")
    if first_active:
        ordered = [item for item in ordered if item[0] >= first_active]
    return ordered


def fetch_all_data(profile: dict, cache_dir: Path | None = None) -> dict:
    username = profile["username"]
    excluded = set(profile.get("excludedReposFromLangs", []))
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    start_year = int(profile.get("joinedYear", 2024))
    try:
        user_json = json.loads(http_get(f"https://api.github.com/users/{username}", token))
        if user_json.get("created_at"):
            start_year = int(str(user_json["created_at"])[:4])
        repos_json = json.loads(
            http_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated", token)
        )
        own_repos = [r for r in repos_json if not r.get("fork")]
        total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos_json)
        top_langs = fetch_languages(own_repos, excluded, token)
        public_repos = int(user_json.get("public_repos", len(repos_json)))
        own_count = len(own_repos)
    except Exception:
        # Safe fallback if unauthenticated GitHub REST rate limit is hit locally
        cached_langs = (
            json.loads(LANG_CACHE_PATH.read_text(encoding="utf-8"))
            if LANG_CACHE_PATH.exists()
            else {"JavaScript": 53, "TypeScript": 36, "Python": 7}
        )
        total_bytes = sum(cached_langs.values()) or 1
        top_langs = [
            {"name": k, "bytes": v, "pct": round((v / total_bytes) * 100, 1)}
            for k, v in sorted(cached_langs.items(), key=lambda x: x[1], reverse=True)[:5]
        ]
        public_repos = 40
        own_count = 33
        total_stars = 46

    if cache_dir and (cache_dir / "nikhil_contributions.html").exists():
        contrib_days = parse_contributions(
            (cache_dir / "nikhil_contributions.html").read_text(encoding="utf-8")
        )
    else:
        contrib_days = fetch_all_contributions(username, start_year, token)

    stats = compute_stats(contrib_days)

    return {
        **stats,
        "publicRepos": public_repos,
        "ownRepos": own_count,
        "totalStars": total_stars,
        "languages": top_langs,
    }


def arc_path(cx: float, cy: float, r: float, start_deg: float, end_deg: float) -> str:
    """SVG elliptical arc path from start_deg to end_deg (0 deg = 12 o'clock, clockwise)."""
    sweep = max(1.0, min(359.5, end_deg - start_deg))
    a1 = math.radians(start_deg - 90.0)
    a2 = math.radians(start_deg + sweep - 90.0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    large = 1 if sweep > 180.0 else 0
    return f"M {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}"


def render_streak(t: Theme, data: dict) -> str:
    """Render 3-column streak (with progress ring + flame) alongside pace stats (784x152)."""
    w, h = FULL_W, 152
    parts: list[str] = []

    # Col 1: Contributions
    c1x = 76
    parts.append(
        text_el(c1x, 66, f"{data['total']:,}", t.text_primary, size=28, weight=600, font=FONT_MONO, anchor="middle")
    )
    parts.append(text_el(c1x, 114, "Contributions", t.text_primary, size=13, weight=600, anchor="middle"))
    parts.append(
        text_el(c1x, 134, f"Since {fmt_month_year(data['startDate'])}", t.text_muted, size=11, anchor="middle")
    )

    # Divider 1
    parts.append(f'  <line x1="158" y1="24" x2="158" y2="136" stroke="{t.border}" />')

    # Col 2: Current streak ring + flame
    cx, cy, r = 248.0, 56.0, 36.0
    cur = data["currentStreak"]
    nxt = data["nextMilestone"]
    pct = min(1.0, cur / nxt) if nxt else 1.0

    # Gap at 12 o'clock (-18deg .. +18deg) for crisp flame placement
    track_d = arc_path(cx, cy, r, 18.0, 342.0)
    parts.append(
        f'  <path d="{track_d}" stroke="{t.surface_subtle}" stroke-width="5" stroke-linecap="round" fill="none" />'
    )
    # Progress sweeps clockwise from +18deg up to +342deg (324deg span)
    sweep_end = 18.0 + max(8.0, 324.0 * pct)
    prog_d = arc_path(cx, cy, r, 18.0, sweep_end)
    parts.append(
        f'  <path d="{prog_d}" stroke="{t.accent}" stroke-width="5" stroke-linecap="round" fill="none" />'
    )

    # Crisp vector flame centered at top of ring (cx=248, y=8..24)
    parts.append(
        f'  <path d="M248.5 7.5 C248.5 7.5 254.5 13 254.5 18 C254.5 21.4 251.8 24 248 24 '
        f'C244.2 24 241.5 21.4 241.5 18 C241.5 15.8 242.7 13.8 244.2 12.4 '
        f'C244.2 14.2 245.4 15.2 246.3 15.2 C246.3 12.2 248.5 7.5 248.5 7.5 Z" '
        f'fill="{t.accent}" />'
    )

    parts.append(
        text_el(
            cx,
            66,
            f"{cur}",
            t.text_primary,
            size=28,
            weight=600,
            font=FONT_MONO,
            anchor="middle",
            letter_spacing="-0.02em",
        )
    )
    parts.append(text_el(cx, 114, "Current streak", t.accent_text, size=13, weight=600, anchor="middle"))
    since_lbl = f"Since {fmt_short_date(data['currentStart'])}" if data["currentStart"] else "Active"
    parts.append(text_el(cx, 134, since_lbl, t.text_muted, size=11, anchor="middle"))

    # Divider 2
    parts.append(f'  <line x1="338" y1="24" x2="338" y2="136" stroke="{t.border}" />')

    # Col 3: Longest streak
    c3x = 420
    parts.append(
        text_el(
            c3x,
            66,
            f"{data['longestStreak']}",
            t.text_primary,
            size=28,
            weight=600,
            font=FONT_MONO,
            anchor="middle",
        )
    )
    parts.append(text_el(c3x, 114, "Longest streak", t.text_primary, size=13, weight=600, anchor="middle"))
    if data["longestEnd"] == data["endDate"]:
        long_range = f"{fmt_short_date(data['longestStart'])} to now"
    else:
        long_range = f"{fmt_month_year(data['longestStart'])} - {fmt_month_year(data['longestEnd'])}"
    parts.append(text_el(c3x, 134, long_range, t.text_muted, size=11, anchor="middle"))

    # Right Pace Column
    pace_rows = [
        (f"{data['daysToMilestone']}", f"days to go until {nxt}"),
        (f"{data['avgPerDay']}", "contributions a day, on average"),
        (f"{data['bestCount']}", f"on the best day, {fmt_short_date(data['bestDate'])}"),
    ]
    for i, (num, desc) in enumerate(pace_rows):
        ry = 48 + i * 34
        parts.append(
            text_el(548, ry, num, t.text_primary, size=16, weight=600, font=FONT_MONO, anchor="end")
        )
        parts.append(text_el(562, ry, desc, t.text_secondary, size=12, weight=400))

    return svg_wrap(w, h, "\n".join(parts), "GitHub contributions, current streak, longest streak, and pace")


def catmull_rom_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 2:
        return ""
    d = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else points[i + 1]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(d)


def render_activity_graph(t: Theme, data: dict) -> str:
    """Render a smooth 52-week emerald area-line contribution graph (784x148)."""
    w, h = FULL_W, 148
    weeks = data["weeks"]
    parts: list[str] = []

    peak_week_val = max((v for _, v in weeks), default=0)
    parts.append(text_el(0, 14, "Contribution graph", t.text_primary, size=13, weight=600))
    parts.append(
        text_el(
            w,
            14,
            f"Weekly output · peak {peak_week_val}/wk",
            t.text_muted,
            size=11,
            font=FONT_MONO,
            anchor="end",
        )
    )

    chart_l = 32.0
    chart_r = float(w - 6)
    chart_t = 34.0
    chart_b = 114.0
    chart_w = chart_r - chart_l
    chart_h = chart_b - chart_t

    max_y = max(peak_week_val, 10)
    y_top = ((max_y + 9) // 10) * 10
    y_mid = y_top // 2

    for val, y in [(y_top, chart_t), (y_mid, chart_t + chart_h / 2), (0, chart_b)]:
        dash = ' stroke-dasharray="3 4"' if val > 0 else ""
        parts.append(
            f'  <line x1="{chart_l}" y1="{y:.1f}" x2="{chart_r}" y2="{y:.1f}" '
            f'stroke="{t.border}" stroke-width="1"{dash} />'
        )
        parts.append(text_el(24, y + 3.5, str(val), t.text_muted, size=10, font=FONT_MONO, anchor="end"))

    if len(weeks) >= 2:
        parts.append(
            "  <defs>\n"
            '    <linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">\n'
            f'      <stop offset="0%" stop-color="{t.accent}" stop-opacity="0.28" />\n'
            f'      <stop offset="100%" stop-color="{t.accent}" stop-opacity="0.01" />\n'
            "    </linearGradient>\n"
            "  </defs>"
        )

        pts: list[tuple[float, float]] = []
        for i, (_, cnt) in enumerate(weeks):
            px = chart_l + (i / (len(weeks) - 1)) * chart_w
            py = chart_b - (cnt / y_top) * chart_h
            py = max(chart_t, min(chart_b, py))
            pts.append((px, py))

        line_d = catmull_rom_path(pts)
        area_d = f"{line_d} L {pts[-1][0]:.1f} {chart_b:.1f} L {pts[0][0]:.1f} {chart_b:.1f} Z"
        parts.append(f'  <path d="{area_d}" fill="url(#areaFill)" />')
        parts.append(
            f'  <path d="{line_d}" stroke="{t.accent}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none" />'
        )

        peak_idx = max(range(len(weeks)), key=lambda idx: weeks[idx][1])
        pkx, pky = pts[peak_idx]
        ring_fill = "#0d1117" if t.name == "dark" else "#ffffff"
        parts.append(
            f'  <circle cx="{pkx:.1f}" cy="{pky:.1f}" r="4.5" fill="{t.accent}" stroke="{ring_fill}" stroke-width="2" />'
        )

        # Quarter labels spaced cleanly with minimum pixel separation to avoid overlap
        last_month = ""
        last_label_x = -999.0
        for i, (wk_date, _) in enumerate(weeks):
            d_obj = dt.date.fromisoformat(wk_date)
            m_key = d_obj.strftime("%Y-%m")
            if m_key != last_month and i < len(weeks) - 2:
                if d_obj.month in (1, 4, 7, 10):
                    px = pts[i][0]
                    if px - last_label_x >= 64.0:
                        lbl = d_obj.strftime("%b %Y") if d_obj.month == 1 else d_obj.strftime("%b")
                        parts.append(text_el(px, 134, lbl, t.text_muted, size=11, font=FONT_MONO))
                        last_label_x = px
                last_month = m_key

    return svg_wrap(w, h, "\n".join(parts), "52-week GitHub contribution area graph")


def render_languages(t: Theme, data: dict) -> str:
    w, h = FULL_W, 52
    parts: list[str] = []
    palette = [t.accent, t.cyan, t.amber, t.violet, t.text_muted]
    langs = data["languages"]
    total_pct = sum(l["pct"] for l in langs) or 100.0

    parts.append(f'  <rect x="0" y="6" width="{w}" height="8" rx="4" fill="{t.surface_subtle}" />')
    cx = 0.0
    for i, lang in enumerate(langs):
        seg_w = max(6.0, (lang["pct"] / total_pct) * w)
        if i == len(langs) - 1 or cx + seg_w > w:
            seg_w = max(4.0, w - cx)
        parts.append(
            f'  <rect x="{cx:.1f}" y="6" width="{seg_w:.1f}" height="8" rx="2" fill="{palette[i % len(palette)]}" />'
        )
        cx += seg_w + 2.0

    lx = 0.0
    for i, lang in enumerate(langs):
        col = palette[i % len(palette)]
        parts.append(f'  <circle cx="{lx + 4}" cy="35" r="3.5" fill="{col}" />')
        label = f"{lang['name']}  {lang['pct']:.1f}%"
        parts.append(text_el(lx + 14, 39, label, t.text_secondary, size=12, weight=500))
        lx += 14 + round(len(label) * 6.8) + 22

    return svg_wrap(w, h, "\n".join(parts), "Authored repository language breakdown")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-dir", type=Path, default=None)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.svg"):
        old.unlink()

    profile = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    data = fetch_all_data(profile, args.cache_dir)

    for t in THEMES:
        (OUT_DIR / f"streak-{t.name}.svg").write_text(render_streak(t, data), encoding="utf-8")
        (OUT_DIR / f"activity-{t.name}.svg").write_text(render_activity_graph(t, data), encoding="utf-8")
        (OUT_DIR / f"languages-{t.name}.svg").write_text(render_languages(t, data), encoding="utf-8")

    print(
        f"Generated telemetry SVGs: {data['total']} contributions, "
        f"{data['currentStreak']}d current streak, {data['longestStreak']}d longest"
    )


if __name__ == "__main__":
    main()
