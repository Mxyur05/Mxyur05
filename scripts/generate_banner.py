"""Generate a monochrome specimen telemetry SVG for Mxyur05's GitHub README."""

from datetime import date, datetime, timedelta, timezone
import html
import json
import math
import os
from pathlib import Path
import urllib.request

# --- Profile Header Config ---
LOGIN = os.environ.get("GITHUB_USER", "Mxyur05")
DISPLAY_NAME = "MAYUR MISHRA"
META_RIGHT = "B.E. COMPUTER ENG ('27) \u00b7 SSJCET \u00b7 MUMBAI"
ROLE_LINE = "SOFTWARE & APPLIED AI / FULL-STACK"

OUTPUT = Path("mxyur05-terminal.svg")
IST = timezone(timedelta(hours=5, minutes=30))
TOKEN = os.environ.get("STATS_TOKEN") or os.environ.get("GITHUB_TOKEN", "")

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_github_data(login: str, token: str) -> dict:
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN / STATS_TOKEN environment variable.")
    payload = json.dumps({"query": QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mxyur05-specimen-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]["user"]


def smooth_open_path(pts: list[tuple[float, float]], y_min: float, y_max: float) -> str:
    if len(pts) < 2:
        return ""
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = max(y_min, min(y_max, p1[1] + (p2[1] - p0[1]) / 6.0))
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = max(y_min, min(y_max, p2[1] - (p3[1] - p1[1]) / 6.0))
        d.append(f"C {cp1x:.2f} {cp1y:.2f}, {cp2x:.2f} {cp2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(d)


def smooth_closed_path(pts: list[tuple[float, float]]) -> str:
    n = len(pts)
    if n < 3:
        return ""
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C {cp1x:.2f} {cp1y:.2f}, {cp2x:.2f} {cp2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    d.append("Z")
    return " ".join(d)


def build_svg(user: dict) -> str:
    today_ist = datetime.now(IST).date()
    synced_str = today_ist.strftime("%Y-%m-%d")
    days_in_year = 366 if (today_ist.year % 4 == 0 and (today_ist.year % 100 != 0 or today_ist.year % 400 == 0)) else 365

    # --- Repositories & Language Entropy ---
    repos_info = user["repositories"]
    repo_count = repos_info["totalCount"]
    repo_nodes = repos_info["nodes"]
    total_stars = sum(r["stargazerCount"] for r in repo_nodes)
    followers = user["followers"]["totalCount"]

    lang_bytes: dict[str, int] = {}
    for repo in repo_nodes:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + int(edge["size"])

    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
    total_bytes = sum(v for _, v in sorted_langs)

    entropy = 0.0
    if total_bytes > 0:
        for _, size in sorted_langs:
            p = size / total_bytes
            if p > 0:
                entropy -= p * math.log2(p)

    # Top 4 + Other (or up to 5 directly)
    if len(sorted_langs) > 5:
        top_langs = sorted_langs[:4]
        other_size = sum(v for _, v in sorted_langs[4:])
        if other_size > 0:
            top_langs.append(("Other", other_size))
    else:
        top_langs = sorted_langs

    # --- Contribution Days & Streaks ---
    cal = user["contributionsCollection"]["contributionCalendar"]
    all_days = []
    week_totals = []
    for w in cal["weeks"]:
        w_sum = 0
        for d in w["contributionDays"]:
            dt = date.fromisoformat(d["date"])
            cnt = int(d["contributionCount"])
            if dt <= today_ist:
                all_days.append({"date": dt, "count": cnt})
                w_sum += cnt
        if any(date.fromisoformat(d["date"]) <= today_ist for d in w["contributionDays"]):
            week_totals.append(w_sum)

    all_days.sort(key=lambda x: x["date"])
    last_365 = all_days[-365:]
    total_365 = sum(d["count"] for d in last_365)
    active_days = sum(1 for d in last_365 if d["count"] > 0)
    max_day_entry = max(last_365, key=lambda x: x["count"], default={"date": today_ist, "count": 0})
    max_day = max_day_entry["count"]
    mean_day = total_365 / 365.0

    # Current streak (don't zero out at 1 AM IST if today has 0 commits yet)
    curr_streak = 0
    idx = len(all_days) - 1
    if idx >= 0 and all_days[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and all_days[idx]["count"] > 0:
        curr_streak += 1
        idx -= 1

    # Longest streak within 365-day window
    max_streak = 0
    run = 0
    for d in last_365:
        if d["count"] > 0:
            run += 1
            if run > max_streak:
                max_streak = run
        else:
            run = 0

    # 52-week terrain
    weeks_52 = week_totals[-52:]
    if len(weeks_52) < 52:
        weeks_52 = [0] * (52 - len(weeks_52)) + weeks_52
    terrain_total = sum(weeks_52)
    peak_wk = max(weeks_52) if weeks_52 else 0
    peak_wk_idx = weeks_52.index(peak_wk) if peak_wk > 0 else len(weeks_52) - 1

    tx0, tx1 = 36.0, 492.0
    ty_top, ty_base = 264.0, 362.0
    tw = tx1 - tx0
    th = ty_base - ty_top
    step_x = tw / (len(weeks_52) - 1)
    wk_scale = max(1, peak_wk)

    terrain_pts = []
    terrain_stems = []
    for i, val in enumerate(weeks_52):
        x = tx0 + i * step_x
        y = ty_base - (val / wk_scale) * th
        terrain_pts.append((x, y))
        if val > 0:
            terrain_stems.append(
                f'<line x1="{x:.2f}" y1="{ty_base:.2f}" x2="{x:.2f}" y2="{y:.2f}" '
                f'stroke="#30363d" stroke-width="2" />'
            )

    line_d = smooth_open_path(terrain_pts, ty_top, ty_base)
    area_d = f"{line_d} L {tx1:.2f} {ty_base:.2f} L {tx0:.2f} {ty_base:.2f} Z"
    pk_x, pk_y = terrain_pts[peak_wk_idx]
    if pk_x > 430:
        pk_anchor, pk_lx = "end", pk_x - 8
    elif pk_x < 90:
        pk_anchor, pk_lx = "start", pk_x + 8
    else:
        pk_anchor, pk_lx = "middle", pk_x
    pk_ly = max(254.0, pk_y - 10.0)

    # --- Codebase Spectrum ---
    bar_colors = ["#f0f6fc", "#b1bac4", "#6e7681", "#484f58", "#30363d"]
    bx0, by0, bw, bh, gap = 36.0, 430.0, 456.0, 10.0, 2.5
    spectrum_rects = []
    legend_items = []
    if total_bytes > 0 and top_langs:
        usable_w = bw - gap * max(0, len(top_langs) - 1)
        cur_x = bx0
        for i, (name, size) in enumerate(top_langs):
            frac = size / total_bytes
            seg_w = max(2.0, frac * usable_w)
            if cur_x + seg_w > bx0 + bw:
                seg_w = max(0.0, bx0 + bw - cur_x)
            col = bar_colors[i % len(bar_colors)]
            spectrum_rects.append(
                f'<rect x="{cur_x:.2f}" y="{by0:.2f}" width="{seg_w:.2f}" height="{bh:.2f}" fill="{col}" />'
            )
            cur_x += seg_w + gap

            col_idx = i % 2
            row_idx = i // 2
            lx = 36.0 if col_idx == 0 else 276.0
            rx = 248.0 if col_idx == 0 else 492.0
            ly = 462.0 + row_idx * 20.0
            esc_name = html.escape(name)
            legend_items.append(
                f'<rect x="{lx:.1f}" y="{ly - 7.5:.1f}" width="7" height="7" fill="{col}" />'
                f'<text x="{lx + 13:.1f}" y="{ly:.1f}" class="mono" font-size="10.5" fill="#c9d1d9">{esc_name}</text>'
                f'<text x="{rx:.1f}" y="{ly:.1f}" class="mono" font-size="10.5" fill="#8b949e" text-anchor="end">{frac * 100:.1f}%</text>'
            )
    else:
        spectrum_rects.append(
            f'<rect x="{bx0:.2f}" y="{by0:.2f}" width="{bw:.2f}" height="{bh:.2f}" fill="#21262d" />'
        )
        legend_items.append(
            f'<text x="{bx0:.1f}" y="464" class="mono" font-size="10.5" fill="#8b949e">No public language data</text>'
        )

    # --- 365-Day Polar Chronograph ---
    cx, cy = 726.0, 338.0
    r_base = 82.0
    r_outer = 132.0
    year_counts = [0] * days_in_year
    for d in last_365:
        slot = min(days_in_year - 1, d["date"].timetuple().tm_yday - 1)
        year_counts[slot] = max(year_counts[slot], d["count"])

    polar_spikes = []
    max_day_safe = max(1, max_day)
    for d in last_365:
        cnt = d["count"]
        if cnt <= 0:
            continue
        yday = d["date"].timetuple().tm_yday - 1
        ang = -math.pi / 2.0 + (yday / days_in_year) * 2.0 * math.pi
        norm = (cnt / max_day_safe) ** 0.65
        r2 = r_base + 3.0 + norm * 43.0
        x1 = cx + r_base * math.cos(ang)
        y1 = cy + r_base * math.sin(ang)
        x2 = cx + r2 * math.cos(ang)
        y2 = cy + r2 * math.sin(ang)
        if norm > 0.65:
            scol = "#f0f6fc"
        elif norm > 0.30:
            scol = "#b1bac4"
        else:
            scol = "#6e7681"
        polar_spikes.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{scol}" stroke-width="1.25" stroke-linecap="round" />'
        )

    # Smoothed closed rolling-density contour inside the spikes
    n_samples = 48
    sigma = 14.0
    smooth_vals = []
    for k in range(n_samples):
        center = (k / n_samples) * days_in_year
        num = 0.0
        den = 0.0
        for s_idx, val in enumerate(year_counts):
            diff = abs(s_idx - center)
            diff = min(diff, days_in_year - diff)
            if diff <= sigma * 3.0:
                w = math.exp(-0.5 * (diff / sigma) ** 2)
                num += val * w
                den += w
        smooth_vals.append(num / den if den > 0 else 0.0)

    max_smooth = max(smooth_vals) if smooth_vals else 0.0
    contour_pts = []
    for k, val in enumerate(smooth_vals):
        ang = -math.pi / 2.0 + (k / n_samples) * 2.0 * math.pi
        rad = 46.0 + ((val / max_smooth) * 31.0 if max_smooth > 0 else 2.0)
        contour_pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    contour_d = smooth_closed_path(contour_pts)

    # Peak day indicator line + dot
    peak_marker = ""
    if max_day > 0:
        pyday = max_day_entry["date"].timetuple().tm_yday - 1
        pang = -math.pi / 2.0 + (pyday / days_in_year) * 2.0 * math.pi
        px1 = cx + 48.0 * math.cos(pang)
        py1 = cy + 48.0 * math.sin(pang)
        px2 = cx + r_outer * math.cos(pang)
        py2 = cy + r_outer * math.sin(pang)
        peak_marker = (
            f'<line x1="{px1:.2f}" y1="{py1:.2f}" x2="{px2:.2f}" y2="{py2:.2f}" '
            f'stroke="#6e7681" stroke-width="0.8" stroke-dasharray="2,3" />'
            f'<circle cx="{px2:.2f}" cy="{py2:.2f}" r="2.8" fill="#f0f6fc" stroke="#0d1117" stroke-width="1" />'
        )

    # Month labels + tick marks around outer ring
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    month_svg = []
    for m_idx, m_label in enumerate(months):
        d_start = date(today_ist.year, m_idx + 1, 1).timetuple().tm_yday - 1
        d_next = (
            days_in_year
            if m_idx == 11
            else date(today_ist.year, m_idx + 2, 1).timetuple().tm_yday - 1
        )
        ang_tick = -math.pi / 2.0 + (d_start / days_in_year) * 2.0 * math.pi
        tx_a = cx + (r_outer - 2.0) * math.cos(ang_tick)
        ty_a = cy + (r_outer - 2.0) * math.sin(ang_tick)
        tx_b = cx + (r_outer + 3.0) * math.cos(ang_tick)
        ty_b = cy + (r_outer + 3.0) * math.sin(ang_tick)
        month_svg.append(
            f'<line x1="{tx_a:.2f}" y1="{ty_a:.2f}" x2="{tx_b:.2f}" y2="{ty_b:.2f}" stroke="#484f58" stroke-width="0.9" />'
        )
        ang_mid = -math.pi / 2.0 + (((d_start + d_next) / 2.0) / days_in_year) * 2.0 * math.pi
        mx = cx + (r_outer + 16.0) * math.cos(ang_mid)
        my = cy + (r_outer + 16.0) * math.sin(ang_mid) + 3.0
        month_svg.append(
            f'<text x="{mx:.2f}" y="{my:.2f}" class="mono" font-size="8.5" fill="#6e7681" text-anchor="middle">{m_label}</text>'
        )

    esc_login = html.escape(LOGIN.upper())
    esc_name = html.escape(DISPLAY_NAME)
    esc_meta_r = html.escape(META_RIGHT)
    esc_role = html.escape(ROLE_LINE)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" role="img" aria-label="{esc_name} GitHub Telemetry Specimen">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }}
      .sans {{ font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
    </style>
    <linearGradient id="terrainGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f0f6fc" stop-opacity="0.14" />
      <stop offset="100%" stop-color="#f0f6fc" stop-opacity="0.0" />
    </linearGradient>
  </defs>

  <!-- Canvas -->
  <rect width="960" height="540" fill="#0d1117" />

  <!-- Corner registration ticks -->
  <path d="M 10 24 L 10 10 L 24 10" fill="none" stroke="#484f58" stroke-width="1" />
  <path d="M 936 10 L 950 10 L 950 24" fill="none" stroke="#484f58" stroke-width="1" />
  <path d="M 10 516 L 10 530 L 24 530" fill="none" stroke="#484f58" stroke-width="1" />
  <path d="M 936 530 L 950 530 L 950 516" fill="none" stroke="#484f58" stroke-width="1" />

  <!-- Header -->
  <text x="36" y="40" class="mono" font-size="10.5" letter-spacing="2" fill="#8b949e">SPECIMEN // {esc_login}</text>
  <text x="924" y="40" class="mono" font-size="10.5" letter-spacing="1.6" fill="#8b949e" text-anchor="end">{esc_meta_r}</text>
  <text x="36" y="92" class="sans" font-size="46" font-weight="800" letter-spacing="2.5" fill="#f0f6fc">{esc_name}</text>
  <circle cx="42" cy="115" r="5.5" fill="none" stroke="#30363d" stroke-width="1" />
  <circle cx="42" cy="115" r="3" fill="#f0f6fc" />
  <text x="55" y="119" class="mono" font-size="10.5" letter-spacing="2" fill="#c9d1d9">{esc_role}</text>

  <line x1="36" y1="142" x2="924" y2="142" stroke="#21262d" stroke-width="1" />

  <!-- KPI Row -->
  <text x="36" y="170" class="mono" font-size="9.5" letter-spacing="1.3" fill="#8b949e">REPOS</text>
  <text x="36" y="198" class="sans" font-size="22" font-weight="700" fill="#f0f6fc">{repo_count}</text>

  <text x="148" y="170" class="mono" font-size="9.5" letter-spacing="1.3" fill="#8b949e">CONTRIBS \u00b7 1Y</text>
  <text x="148" y="198" class="sans" font-size="22" font-weight="700" fill="#f0f6fc">{total_365}</text>

  <text x="272" y="170" class="mono" font-size="9.5" letter-spacing="1.3" fill="#8b949e">STREAK / MAX</text>
  <text x="272" y="198" class="sans" font-size="22" font-weight="700" fill="#f0f6fc">{curr_streak}d / {max_streak}d</text>

  <text x="404" y="170" class="mono" font-size="9.5" letter-spacing="1.3" fill="#8b949e">STARS / FLW</text>
  <text x="404" y="198" class="sans" font-size="22" font-weight="700" fill="#f0f6fc">{total_stars} / {followers}</text>

  <line x1="36" y1="216" x2="492" y2="216" stroke="#21262d" stroke-width="1" />

  <!-- 01 // 52-Week Commit Terrain -->
  <text x="36" y="238" class="mono" font-size="9.5" letter-spacing="1.4" fill="#c9d1d9">01 // 52-WEEK COMMIT TERRAIN</text>
  <text x="492" y="238" class="mono" font-size="9" letter-spacing="1" fill="#8b949e" text-anchor="end">PEAK {peak_wk}/WK \u00b7 {terrain_total} TOTAL</text>

  <line x1="36" y1="264" x2="492" y2="264" stroke="#161b22" stroke-width="1" />
  <line x1="36" y1="313" x2="492" y2="313" stroke="#161b22" stroke-width="1" />
  {''.join(terrain_stems)}
  <path d="{area_d}" fill="url(#terrainGrad)" />
  <path d="{line_d}" fill="none" stroke="#f0f6fc" stroke-width="1.6" />
  <line x1="36" y1="362" x2="492" y2="362" stroke="#30363d" stroke-width="1" />
  <circle cx="{pk_x:.2f}" cy="{pk_y:.2f}" r="6" fill="#0d1117" stroke="#6e7681" stroke-width="0.9" />
  <circle cx="{pk_x:.2f}" cy="{pk_y:.2f}" r="2.8" fill="#f0f6fc" />
  <text x="{pk_lx:.2f}" y="{pk_ly:.2f}" class="mono" font-size="9" fill="#c9d1d9" text-anchor="{pk_anchor}">PK {peak_wk}</text>

  <text x="36" y="378" class="mono" font-size="8.5" fill="#6e7681">-52W</text>
  <text x="150" y="378" class="mono" font-size="8.5" fill="#6e7681" text-anchor="middle">-39W</text>
  <text x="264" y="378" class="mono" font-size="8.5" fill="#6e7681" text-anchor="middle">-26W</text>
  <text x="378" y="378" class="mono" font-size="8.5" fill="#6e7681" text-anchor="middle">-13W</text>
  <text x="492" y="378" class="mono" font-size="8.5" fill="#8b949e" text-anchor="end">NOW</text>

  <line x1="36" y1="396" x2="492" y2="396" stroke="#21262d" stroke-width="1" />

  <!-- 02 // Codebase Spectrum -->
  <text x="36" y="418" class="mono" font-size="9.5" letter-spacing="1.4" fill="#c9d1d9">02 // CODEBASE SPECTRUM</text>
  <text x="492" y="418" class="mono" font-size="9" letter-spacing="1" fill="#8b949e" text-anchor="end">H = {entropy:.2f} BITS</text>
  {''.join(spectrum_rects)}
  {''.join(legend_items)}

  <!-- 03 // 365-Day Polar Chronograph -->
  <text x="528" y="170" class="mono" font-size="9.5" letter-spacing="1.4" fill="#c9d1d9">03 // 365-DAY POLAR CHRONOGRAPH</text>
  <text x="924" y="170" class="mono" font-size="9" letter-spacing="1" fill="#8b949e" text-anchor="end">{active_days}/365 ACTIVE DAYS</text>

  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer:.1f}" fill="none" stroke="#21262d" stroke-width="1" />
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_base:.1f}" fill="none" stroke="#21262d" stroke-width="0.9" />
  <polygon points="{cx - 3:.1f},{cy - r_outer - 5:.1f} {cx + 3:.1f},{cy - r_outer - 5:.1f} {cx:.1f},{cy - r_outer:.1f}" fill="#8b949e" />
  {''.join(month_svg)}
  {peak_marker}
  {''.join(polar_spikes)}
  <path d="{contour_d}" fill="#f0f6fc" fill-opacity="0.045" stroke="#e6edf3" stroke-width="1.4" />

  <text x="{cx:.1f}" y="{cy - 2:.1f}" class="sans" font-size="28" font-weight="700" fill="#f0f6fc" text-anchor="middle">{total_365}</text>
  <text x="{cx:.1f}" y="{cy + 13:.1f}" class="mono" font-size="8" letter-spacing="1.2" fill="#8b949e" text-anchor="middle">SIGNALS \u00b7 1Y</text>
  <text x="{cx:.1f}" y="{cy + 25:.1f}" class="mono" font-size="7.5" letter-spacing="1" fill="#6e7681" text-anchor="middle">PEAK {max_day}/D</text>

  <text x="528" y="502" class="mono" font-size="9" letter-spacing="0.8" fill="#6e7681">MEAN {mean_day:.2f}/DAY \u00b7 MAX {max_day}/DAY</text>
  <text x="924" y="502" class="mono" font-size="9" letter-spacing="0.8" fill="#6e7681" text-anchor="end">SYNCED {synced_str}</text>
</svg>
'''


def main() -> None:
    user = fetch_github_data(LOGIN, TOKEN)
    svg = build_svg(user)
    OUTPUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
