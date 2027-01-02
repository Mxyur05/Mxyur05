"""Generate an animated monochrome specimen telemetry SVG for Mxyur05's GitHub README."""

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

    max_streak = 0
    run = 0
    for d in last_365:
        if d["count"] > 0:
            run += 1
            if run > max_streak:
                max_streak = run
        else:
            run = 0

    # --- 52-Week Commit Terrain ---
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
            is_peak = (i == peak_wk_idx)
            s_col = "#f0f6fc" if is_peak else "#f0f6fc"
            s_op = "0.75" if is_peak else "0.26"
            s_dash = ' stroke-dasharray="2,2"' if is_peak else ""
            s_w = "1.5" if is_peak else "1.35"
            terrain_stems.append(
                f'<line x1="{x:.2f}" y1="{ty_base:.2f}" x2="{x:.2f}" y2="{y:.2f}" '
                f'stroke="{s_col}" stroke-opacity="{s_op}" stroke-width="{s_w}" stroke-linecap="round"{s_dash} />'
            )

    line_d = smooth_open_path(terrain_pts, ty_top, ty_base)
    area_d = f"{line_d} L {tx1:.2f} {ty_base:.2f} L {tx0:.2f} {ty_base:.2f} Z"
    pk_x, pk_y = terrain_pts[peak_wk_idx]
    if pk_x > 430:
        pk_anchor, pk_lx = "end", pk_x - 10
    elif pk_x < 90:
        pk_anchor, pk_lx = "start", pk_x + 10
    else:
        pk_anchor, pk_lx = "middle", pk_x
    pk_ly = max(254.0, pk_y - 10.0)

    # --- Codebase Spectrum ---
    bar_colors = ["#f0f6fc", "#b4b4be", "#7a7a86", "#52525b", "#323238"]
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
                f'<rect x="{cur_x:.2f}" y="{by0:.2f}" width="{seg_w:.2f}" height="{bh:.2f}" rx="1.5" fill="{col}" />'
            )
            cur_x += seg_w + gap

            col_idx = i % 2
            row_idx = i // 2
            lx = 36.0 if col_idx == 0 else 276.0
            rx = 248.0 if col_idx == 0 else 492.0
            ly = 462.0 + row_idx * 20.0
            esc_name = html.escape(name)
            legend_items.append(
                f'<rect x="{lx:.1f}" y="{ly - 7.5:.1f}" width="7.5" height="7.5" rx="1.2" fill="{col}" />'
                f'<text x="{lx + 13.5:.1f}" y="{ly:.1f}" class="mono" font-size="10.2" fill="#d4d4d8">{esc_name}</text>'
                f'<text x="{rx:.1f}" y="{ly:.1f}" class="mono" font-size="10.2" fill="#9ca3af" text-anchor="end">{frac * 100:.1f}%</text>'
            )
    else:
        spectrum_rects.append(
            f'<rect x="{bx0:.2f}" y="{by0:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="1.5" fill="#21262d" />'
        )
        legend_items.append(
            f'<text x="{bx0:.1f}" y="464" class="mono" font-size="10.2" fill="#9ca3af">No public language data</text>'
        )

    # --- 365-Day Polar Chronograph ---
    cx, cy = 726.0, 336.0
    r_inner = 44.0
    r_base = 82.0
    r_outer = 130.0
    year_counts = [0] * days_in_year
    for d in last_365:
        slot = min(days_in_year - 1, d["date"].timetuple().tm_yday - 1)
        year_counts[slot] = max(year_counts[slot], d["count"])

    # Outer 72 chronograph clock ticks
    clock_ticks = []
    for t_deg in range(0, 360, 5):
        ang_t = -math.pi / 2.0 + math.radians(t_deg)
        is_major = (t_deg % 30 == 0)
        t_len = 5.0 if is_major else 2.2
        t_op = 0.45 if is_major else 0.20
        tx1 = cx + (r_outer - t_len) * math.cos(ang_t)
        ty1 = cy + (r_outer - t_len) * math.sin(ang_t)
        tx2 = cx + r_outer * math.cos(ang_t)
        ty2 = cy + r_outer * math.sin(ang_t)
        clock_ticks.append(
            f'<line x1="{tx1:.2f}" y1="{ty1:.2f}" x2="{tx2:.2f}" y2="{ty2:.2f}" '
            f'stroke="#f0f6fc" stroke-opacity="{t_op}" stroke-width="0.85" />'
        )

    # Subtle baseline ticks around r_base
    inner_ticks = []
    for t_deg in range(0, 360, 4):
        ang_t = -math.pi / 2.0 + math.radians(t_deg)
        tx1 = cx + (r_base - 2.6) * math.cos(ang_t)
        ty1 = cy + (r_base - 2.6) * math.sin(ang_t)
        tx2 = cx + r_base * math.cos(ang_t)
        ty2 = cy + r_base * math.sin(ang_t)
        inner_ticks.append(
            f'<line x1="{tx1:.2f}" y1="{ty1:.2f}" x2="{tx2:.2f}" y2="{ty2:.2f}" '
            f'stroke="#71717a" stroke-opacity="0.32" stroke-width="0.8" />'
        )

    # Contribution spikes
    polar_spikes = []
    max_day_safe = max(1, max_day)
    for d in last_365:
        cnt = d["count"]
        if cnt <= 0:
            continue
        yday = d["date"].timetuple().tm_yday - 1
        ang = -math.pi / 2.0 + (yday / days_in_year) * 2.0 * math.pi
        norm = (cnt / max_day_safe) ** 0.65
        r2 = r_base + 3.0 + norm * 41.0
        x1 = cx + r_base * math.cos(ang)
        y1 = cy + r_base * math.sin(ang)
        x2 = cx + r2 * math.cos(ang)
        y2 = cy + r2 * math.sin(ang)
        if norm > 0.65:
            scol = "#f0f6fc"
        elif norm > 0.30:
            scol = "#b4b4be"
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
        rad = r_inner + 3.0 + ((val / max_smooth) * 30.0 if max_smooth > 0 else 2.0)
        contour_pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    contour_d = smooth_closed_path(contour_pts)

    # Rotating chronograph radar sweep arm + trailing fade lines
    sweep_lines = []
    for offset_deg, op in ((0, 0.30), (3, 0.14), (6, 0.08), (9, 0.04)):
        a = -math.pi / 2.0 - math.radians(offset_deg)
        sx1 = cx + (r_inner + 1.0) * math.cos(a)
        sy1 = cy + (r_inner + 1.0) * math.sin(a)
        sx2 = cx + r_outer * math.cos(a)
        sy2 = cy + r_outer * math.sin(a)
        sw = 1.1 if offset_deg == 0 else 0.9
        sweep_lines.append(
            f'<line x1="{sx1:.2f}" y1="{sy1:.2f}" x2="{sx2:.2f}" y2="{sy2:.2f}" '
            f'stroke="#f0f6fc" stroke-opacity="{op}" stroke-width="{sw}" />'
        )
    sweep_group = (
        '<g>'
        f'{"".join(sweep_lines)}'
        f'<circle cx="{cx:.1f}" cy="{cy - r_outer:.1f}" r="2.0" fill="#f0f6fc" fill-opacity="0.85" />'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx:.1f} {cy:.1f}" '
        f'to="360 {cx:.1f} {cy:.1f}" dur="24s" repeatCount="indefinite" />'
        '</g>'
    )

    # Peak day indicator line + pulsing dot
    peak_marker = ""
    if max_day > 0:
        pyday = max_day_entry["date"].timetuple().tm_yday - 1
        pang = -math.pi / 2.0 + (pyday / days_in_year) * 2.0 * math.pi
        px1 = cx + (r_inner + 2.0) * math.cos(pang)
        py1 = cy + (r_inner + 2.0) * math.sin(pang)
        px2 = cx + r_outer * math.cos(pang)
        py2 = cy + r_outer * math.sin(pang)
        peak_marker = (
            f'<line x1="{px1:.2f}" y1="{py1:.2f}" x2="{px2:.2f}" y2="{py2:.2f}" '
            f'stroke="#6e7681" stroke-width="0.8" stroke-dasharray="2,3" />'
            f'<circle cx="{px2:.2f}" cy="{py2:.2f}" r="2.8" fill="#f0f6fc" stroke="#0d1117" stroke-width="1" />'
            f'<circle cx="{px2:.2f}" cy="{py2:.2f}" r="2.8" fill="none" stroke="#f0f6fc" stroke-width="0.9">'
            f'<animate attributeName="r" values="2.8;8.5" dur="3.0s" repeatCount="indefinite" />'
            f'<animate attributeName="opacity" values="0.65;0" dur="3.0s" repeatCount="indefinite" />'
            f'</circle>'
        )

    # Month labels around outer ring
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    month_svg = []
    for m_idx, m_label in enumerate(months):
        d_start = date(today_ist.year, m_idx + 1, 1).timetuple().tm_yday - 1
        d_next = (
            days_in_year
            if m_idx == 11
            else date(today_ist.year, m_idx + 2, 1).timetuple().tm_yday - 1
        )
        ang_mid = -math.pi / 2.0 + (((d_start + d_next) / 2.0) / days_in_year) * 2.0 * math.pi
        mx = cx + (r_outer + 15.0) * math.cos(ang_mid)
        my = cy + (r_outer + 15.0) * math.sin(ang_mid) + 3.0
        month_svg.append(
            f'<text x="{mx:.2f}" y="{my:.2f}" class="mono" font-size="8.5" fill="#71717a" text-anchor="middle">{m_label}</text>'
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
      <stop offset="0%" stop-color="#f0f6fc" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#f0f6fc" stop-opacity="0.0" />
    </linearGradient>
  </defs>

  <!-- Canvas -->
  <rect width="960" height="540" fill="#0d1117" />

  <!-- Corner registration ticks -->
  <path d="M 10 24 L 10 10 L 24 10" fill="none" stroke="#71717a" stroke-opacity="0.5" stroke-width="1" />
  <path d="M 936 10 L 950 10 L 950 24" fill="none" stroke="#71717a" stroke-opacity="0.5" stroke-width="1" />
  <path d="M 10 516 L 10 530 L 24 530" fill="none" stroke="#71717a" stroke-opacity="0.5" stroke-width="1" />
  <path d="M 936 530 L 950 530 L 950 516" fill="none" stroke="#71717a" stroke-opacity="0.5" stroke-width="1" />

  <!-- Header -->
  <text x="36" y="40" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.8" fill="#9ca3af">SPECIMEN // {esc_login}</text>
  <text x="924" y="40" class="mono" font-size="10.5" letter-spacing="1.5" fill="#9ca3af" text-anchor="end">{esc_meta_r}</text>
  <text x="36" y="92" class="sans" font-size="46" font-weight="800" letter-spacing="2.5" fill="#f0f6fc">{esc_name}</text>

  <!-- Pulsing live status beacon -->
  <circle cx="42" cy="115" r="3" fill="#f0f6fc" />
  <circle cx="42" cy="115" r="3" fill="none" stroke="#f0f6fc" stroke-width="1">
    <animate attributeName="r" values="3;9.5" dur="2.4s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="0.75;0" dur="2.4s" repeatCount="indefinite" />
  </circle>
  <text x="56" y="119" class="mono" font-size="10.5" letter-spacing="1.8" fill="#d4d4d8">{esc_role}</text>

  <!-- Main horizontal & column dividers -->
  <line x1="36" y1="142" x2="924" y2="142" stroke="#21262d" stroke-width="1" />
  <line x1="510" y1="156" x2="510" y2="508" stroke="#21262d" stroke-width="1" />

  <!-- KPI Row -->
  <text x="36" y="170" class="mono" font-size="9" letter-spacing="1.3" fill="#9ca3af">REPOS</text>
  <text x="36" y="198" class="sans" font-size="21" font-weight="700" fill="#f0f6fc">{repo_count}</text>
  <line x1="128" y1="158" x2="128" y2="202" stroke="#21262d" stroke-width="1" />

  <text x="144" y="170" class="mono" font-size="9" letter-spacing="1.3" fill="#9ca3af">CONTRIBS \u00b7 1Y</text>
  <text x="144" y="198" class="sans" font-size="21" font-weight="700" fill="#f0f6fc">{total_365}</text>
  <line x1="256" y1="158" x2="256" y2="202" stroke="#21262d" stroke-width="1" />

  <text x="272" y="170" class="mono" font-size="9" letter-spacing="1.3" fill="#9ca3af">STREAK / MAX</text>
  <text x="272" y="198" class="sans" font-size="20" font-weight="700" fill="#f0f6fc">{curr_streak}d / {max_streak}d</text>
  <line x1="394" y1="158" x2="394" y2="202" stroke="#21262d" stroke-width="1" />

  <text x="410" y="170" class="mono" font-size="9" letter-spacing="1.3" fill="#9ca3af">STARS / FLW</text>
  <text x="410" y="198" class="sans" font-size="21" font-weight="700" fill="#f0f6fc">{total_stars} / {followers}</text>

  <line x1="36" y1="216" x2="492" y2="216" stroke="#21262d" stroke-width="1" />

  <!-- 01 // 52-Week Commit Terrain -->
  <text x="36" y="238" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="#9ca3af">01 // 52-WEEK COMMIT TERRAIN</text>
  <text x="492" y="238" class="mono" font-size="9" letter-spacing="1" fill="#9ca3af" text-anchor="end">PEAK {peak_wk}/WK \u00b7 {terrain_total} TOTAL</text>

  <line x1="36" y1="264" x2="492" y2="264" stroke="#21262d" stroke-width="1" stroke-dasharray="2,4" />
  <line x1="36" y1="296.7" x2="492" y2="296.7" stroke="#21262d" stroke-width="1" stroke-dasharray="2,4" />
  <line x1="36" y1="329.3" x2="492" y2="329.3" stroke="#21262d" stroke-width="1" stroke-dasharray="2,4" />
  {''.join(terrain_stems)}
  <path d="{area_d}" fill="url(#terrainGrad)" />
  <path d="{line_d}" fill="none" stroke="#f0f6fc" stroke-width="1.65" stroke-linejoin="round" />
  <line x1="36" y1="362" x2="492" y2="362" stroke="#30363d" stroke-width="1" />

  <!-- Animated PK beacon -->
  <circle cx="{pk_x:.2f}" cy="{pk_y:.2f}" r="2.8" fill="#f0f6fc" />
  <circle cx="{pk_x:.2f}" cy="{pk_y:.2f}" r="2.8" fill="none" stroke="#f0f6fc" stroke-width="0.9">
    <animate attributeName="r" values="2.8;9.5" dur="2.8s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="0.7;0" dur="2.8s" repeatCount="indefinite" />
  </circle>
  <text x="{pk_lx:.2f}" y="{pk_ly:.2f}" class="mono" font-size="8.8" font-weight="600" fill="#d4d4d8" text-anchor="{pk_anchor}">PK {peak_wk}</text>

  <text x="36" y="378" class="mono" font-size="8.5" fill="#71717a">-52W</text>
  <text x="150" y="378" class="mono" font-size="8.5" fill="#71717a" text-anchor="middle">-39W</text>
  <text x="264" y="378" class="mono" font-size="8.5" fill="#71717a" text-anchor="middle">-26W</text>
  <text x="378" y="378" class="mono" font-size="8.5" fill="#71717a" text-anchor="middle">-13W</text>
  <text x="492" y="378" class="mono" font-size="8.5" fill="#9ca3af" text-anchor="end">NOW</text>

  <line x1="36" y1="396" x2="492" y2="396" stroke="#21262d" stroke-width="1" />

  <!-- 02 // Codebase Spectrum -->
  <text x="36" y="418" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="#9ca3af">02 // CODEBASE SPECTRUM</text>
  <text x="492" y="418" class="mono" font-size="9" letter-spacing="1" fill="#9ca3af" text-anchor="end">H = {entropy:.2f} BITS</text>
  {''.join(spectrum_rects)}
  {''.join(legend_items)}

  <!-- 03 // 365-Day Polar Chronograph -->
  <text x="528" y="170" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="#9ca3af">03 // 365-DAY POLAR CHRONOGRAPH</text>
  <text x="924" y="170" class="mono" font-size="9" letter-spacing="1" fill="#9ca3af" text-anchor="end">{active_days}/365 ACTIVE DAYS</text>

  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_inner:.1f}" fill="none" stroke="#71717a" stroke-opacity="0.25" stroke-width="0.8" />
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_base:.1f}" fill="none" stroke="#71717a" stroke-opacity="0.22" stroke-width="0.8" />
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer:.1f}" fill="none" stroke="#71717a" stroke-opacity="0.22" stroke-width="0.8" />
  <line x1="{cx:.1f}" y1="{cy - r_inner:.1f}" x2="{cx:.1f}" y2="{cy - r_outer:.1f}" stroke="#21262d" stroke-width="0.8" stroke-dasharray="2,3" />
  <line x1="{cx + r_inner:.1f}" y1="{cy:.1f}" x2="{cx + r_outer:.1f}" y2="{cy:.1f}" stroke="#21262d" stroke-width="0.8" stroke-dasharray="2,3" />
  <line x1="{cx:.1f}" y1="{cy + r_inner:.1f}" x2="{cx:.1f}" y2="{cy + r_outer:.1f}" stroke="#21262d" stroke-width="0.8" stroke-dasharray="2,3" />
  <line x1="{cx - r_inner:.1f}" y1="{cy:.1f}" x2="{cx - r_outer:.1f}" y2="{cy:.1f}" stroke="#21262d" stroke-width="0.8" stroke-dasharray="2,3" />
  <polygon points="{cx - 3:.1f},{cy - r_outer - 5:.1f} {cx + 3:.1f},{cy - r_outer - 5:.1f} {cx:.1f},{cy - r_outer:.1f}" fill="#9ca3af" />
  {''.join(clock_ticks)}
  {''.join(inner_ticks)}
  {''.join(month_svg)}
  {''.join(polar_spikes)}
  <path d="{contour_d}" fill="#f0f6fc" fill-opacity="0.045" stroke="#e6edf3" stroke-width="1.4" />
  {peak_marker}
  {sweep_group}

  <text x="{cx:.1f}" y="{cy - 2:.1f}" class="sans" font-size="28" font-weight="700" fill="#f0f6fc" text-anchor="middle">{total_365}</text>
  <text x="{cx:.1f}" y="{cy + 13:.1f}" class="mono" font-size="8" letter-spacing="1.2" fill="#9ca3af" text-anchor="middle">SIGNALS \u00b7 1Y</text>
  <text x="{cx:.1f}" y="{cy + 25:.1f}" class="mono" font-size="7.5" letter-spacing="1" fill="#71717a" text-anchor="middle">PEAK {max_day}/D</text>

  <text x="528" y="502" class="mono" font-size="9" letter-spacing="0.8" fill="#71717a">MEAN {mean_day:.2f}/DAY \u00b7 MAX {max_day}/DAY</text>
  <text x="924" y="502" class="mono" font-size="9" letter-spacing="0.8" fill="#71717a" text-anchor="end">SYNCED {synced_str}</text>
</svg>
'''


def main() -> None:
    user = fetch_github_data(LOGIN, TOKEN)
    svg = build_svg(user)
    OUTPUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
