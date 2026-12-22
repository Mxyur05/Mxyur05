#!/usr/bin/env python3
"""Generate animated retro terminal SVG banner (no external packages needed)."""

import html
import random
import xml.etree.ElementTree as ET

OUTPUT_FILE = "mxyur05-terminal.svg"

# ---- Edit your banner text here ----
HERO_TEXT = ">_ @Mxyur05"
TOP_BADGE = "GITHUB"
FULL_NAME = "MAYUR BIPIN MISHRA"
ROLE_TEXT = "[ SOFTWARE & APPLIED AI ENGINEER ]"
BOTTOM_BADGES = [
    ("2X NVIDIA DLI", "#34d399"),
    ("mishramayur4212@yahoo.com", "#f8fafc"),
    ("B.E. '27 Â· MUMBAI", "#38bdf8"),
]

# 7-row pixel font for hero text ('y' uses 8 rows for descender)
HERO_FONT = {
    ">": ["11000", "01100", "00110", "00011", "00110", "01100", "11000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "11111", "11111"],
    " ": ["00", "00", "00", "00", "00", "00", "00"],
    "@": ["0111110", "1100011", "1101111", "1101011", "1101111", "1100000", "0111110"],
    "M": ["1100011", "1110111", "1111111", "1101011", "1100011", "1100011", "1100011"],
    "x": ["000000", "000000", "110011", "011110", "001100", "011110", "110011"],
    "y": ["000000", "000000", "110011", "110011", "110011", "011111", "000011", "011110"],
    "u": ["000000", "000000", "110011", "110011", "110011", "110011", "011111"],
    "r": ["00000", "00000", "11011", "11100", "11000", "11000", "11000"],
    "0": ["011110", "110011", "110111", "110111", "111011", "110011", "011110"],
    "5": ["111111", "110000", "111110", "000011", "000011", "110011", "011110"],
}

# 5x7 crisp bitmap font for short headers
SMALL_FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "&": ["01100", "10010", "01100", "10101", "10010", "10010", "01101"],
    "[": ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    "]": ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "Â·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def render_bitmap_path(text, font, cx, cy, px=3.0, gap=1.0):
    total_w = sum(len(font[ch][0]) for ch in text) + gap * (len(text) - 1)
    h_rows = max(len(font[ch]) for ch in text)
    x0 = cx - (total_w * px) / 2.0
    y0 = cy - (h_rows * px) / 2.0
    cmds = []
    cur_x = 0.0
    for ch in text:
        g = font[ch]
        for r_i, row in enumerate(g):
            c_i = 0
            while c_i < len(row):
                if row[c_i] == "1":
                    start = c_i
                    while c_i < len(row) and row[c_i] == "1":
                        c_i += 1
                    rw = round((c_i - start) * px, 1)
                    rx = round(x0 + (cur_x + start) * px, 1)
                    ry = round(y0 + r_i * px, 1)
                    cmds.append(f"M{rx},{ry}h{rw}v{round(px, 1)}h-{rw}z")
                else:
                    c_i += 1
        cur_x += len(g[0]) + gap
    return "".join(cmds), total_w * px


def glyph_path(ch, ox, oy, cell, inset=0.3):
    g = HERO_FONT[ch]
    cmds = []
    sz = round(cell - inset, 1)
    for r_i, row in enumerate(g):
        c_i = 0
        while c_i < len(row):
            if row[c_i] == "1":
                start = c_i
                while c_i < len(row) and row[c_i] == "1":
                    c_i += 1
                rw = round((c_i - start) * cell - inset, 1)
                rx = round(ox + start * cell, 1)
                ry = round(oy + r_i * cell, 1)
                cmds.append(f"M{rx},{ry}h{rw}v{sz}h-{rw}z")
            else:
                c_i += 1
    return "".join(cmds)


def build_svg():
    W, H = 840, 396
    rng = random.Random(42)

    # Stronger background binary rain: brighter edges + subtle center columns
    rain_paths = []
    edge_xs = [8, 18, 28, 804, 814, 824]
    mid_xs = list(range(54, W - 48, 48))
    for idx, x in enumerate(edge_xs + mid_xs):
        is_edge = x in edge_xs
        dur = round(rng.uniform(4.2, 8.2), 2)
        delay = round(rng.uniform(-8.5, 0.0), 2)
        col = "#38bdf8" if idx % 2 == 0 else "#34d399"
        op = "0.52" if is_edge else "0.14"
        d = []
        for k in range(56):
            bit = rng.choice(["0", "1", "1", "0", " "])
            yy = -180 + k * 14
            if bit == "1":
                d.append(f"M{x+2},{yy}h2v8h-2zM{x+1},{yy+1}h1v2h-1z")
            elif bit == "0":
                d.append(
                    f"M{x},{yy}h5v2h-5zM{x},{yy+6}h5v2h-5z"
                    f"M{x},{yy+2}h1.5v4h-1.5zM{x+3.5},{yy+2}h1.5v4h-1.5z"
                )
        rain_paths.append(
            f'    <path d="{"".join(d)}" fill="{col}" opacity="{op}" class="rain" '
            f'style="animation-duration:{dur}s;animation-delay:{delay}s"/>'
        )
    rain_block = "\n".join(rain_paths)

    # Subtle background terminal grid lines
    grid_lines = []
    for gx in range(48, W - 40, 28):
        grid_lines.append(
            f'    <line x1="{gx}" y1="24" x2="{gx}" y2="{H - 24}" stroke="#1e293b" stroke-width="0.6" opacity="0.45"/>'
        )
    for gy in range(36, H - 24, 28):
        grid_lines.append(
            f'    <line x1="36" y1="{gy}" x2="{W - 36}" y2="{gy}" stroke="#1e293b" stroke-width="0.6" opacity="0.35"/>'
        )
    grid_block = "\n".join(grid_lines)

    px_h, gap_h = 7.6, 1.0
    total_cells = (
        sum(len(HERO_FONT[ch][0]) for ch in HERO_TEXT)
        + gap_h * (len(HERO_TEXT) - 1)
    )
    x0 = (W - total_cells * px_h) / 2.0
    y0 = 122.0

    d_gt_sh, d_gt_fg = [], []
    d_cur_sh, d_cur_fg = [], []
    d_txt_sh, d_txt_fg = [], []
    cx_cells = 0.0
    for ch in HERO_TEXT:
        ox = x0 + cx_cells * px_h
        if ch == ">":
            d_gt_sh.append(glyph_path(ch, ox + 2.0, y0 + 2.0, px_h))
            d_gt_fg.append(glyph_path(ch, ox, y0, px_h))
        elif ch == "_":
            d_cur_sh.append(glyph_path(ch, ox + 1.8, y0 + 1.8, px_h))
            d_cur_fg.append(glyph_path(ch, ox, y0, px_h))
        elif ch != " ":
            d_txt_sh.append(glyph_path(ch, ox + 2.0, y0 + 2.0, px_h))
            d_txt_fg.append(glyph_path(ch, ox, y0, px_h))
        cx_cells += len(HERO_FONT[ch][0]) + gap_h

    gt_sh, gt_fg = "".join(d_gt_sh), "".join(d_gt_fg)
    cur_sh, cur_fg = "".join(d_cur_sh), "".join(d_cur_fg)
    txt_sh, txt_fg = "".join(d_txt_sh), "".join(d_txt_fg)

    p_gh, w_gh = render_bitmap_path(TOP_BADGE, SMALL_FONT, 420, 70, px=2.3, gap=1.1)
    p_name, _ = render_bitmap_path(FULL_NAME, SMALL_FONT, 420, 224, px=3.6, gap=1.4)
    p_role, _ = render_bitmap_path(ROLE_TEXT, SMALL_FONT, 420, 262, px=2.2, gap=1.0)

    gh_bw = round(max(132.0, w_gh + 48.0), 1)
    gh_bx = round(420.0 - gh_bw / 2.0, 1)

    widths = [180.0, 344.0, 180.0]
    gap = 8.0
    x_cur = 60.0
    badge_elems = []
    for (lbl, color), bw in zip(BOTTOM_BADGES, widths):
        bx_r = round(x_cur, 1)
        bcx = round(bx_r + bw / 2.0, 1)
        safe_lbl = html.escape(lbl)
        badge_elems.append(
            f'    <rect x="{bx_r}" y="304" width="{bw}" height="42" rx="4" '
            f'fill="#09111b" fill-opacity="0.96" stroke="#334155" stroke-width="1.2"/>\n'
            f'    <text x="{bcx}" y="330" text-anchor="middle" fill="{color}" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="13.5" font-weight="600" letter-spacing="0.4">{safe_lbl}</text>'
        )
        x_cur += bw + gap
    badges_block = "\n".join(badge_elems)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Mxyur05 â€” Mayur Bipin Mishra">
  <defs>
    <clipPath id="cardClip"><rect x="0" y="0" width="{W}" height="{H}" rx="12"/></clipPath>
    <clipPath id="innerClip"><rect x="36" y="24" width="{W - 72}" height="{H - 48}" rx="6"/></clipPath>
  </defs>
  <style>
    .rain {{ animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }}
    @keyframes fall {{ 0% {{ transform: translateY(-100px); }} 100% {{ transform: translateY(100px); }} }}
    .cursor {{ animation: blink 0.85s steps(1, end) infinite; }}
    @keyframes blink {{ 0%, 50% {{ opacity: 1; }} 50.01%, 100% {{ opacity: 0; }} }}
    .crt-flicker {{ animation: crtFlicker 0.24s steps(2, end) infinite; }}
    @keyframes crtFlicker {{ 0% {{ opacity: 0.94; }} 50% {{ opacity: 1; }} 100% {{ opacity: 0.96; }} }}
    .bg-pulse {{ animation: bgPulse 3.2s ease-in-out infinite; }}
    @keyframes bgPulse {{ 0%, 100% {{ opacity: 0.72; }} 50% {{ opacity: 1; }} }}
    .scanline {{ animation: scan 4.2s linear infinite; }}
    @keyframes scan {{ 0% {{ transform: translateY(-10px); opacity: 0; }} 12% {{ opacity: 0.34; }} 88% {{ opacity: 0.34; }} 100% {{ transform: translateY(390px); opacity: 0; }} }}
  </style>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="{W}" height="{H}" fill="#050a0e"/>
    <g class="bg-pulse">
{grid_block}
{rain_block}
    </g>
    <g class="crt-flicker">
      <rect x="34" y="22" width="{W - 68}" height="{H - 44}" rx="8" fill="#060b12" fill-opacity="0.86"/>
      <rect x="36" y="24" width="{W - 72}" height="{H - 48}" rx="6" fill="none" stroke="#334155" stroke-width="1.3"/>
    </g>
    <rect x="{gh_bx}" y="54" width="{gh_bw}" height="32" rx="4" fill="#09111b" stroke="#475569" stroke-width="1.2"/>
    <path d="{p_gh}" fill="#e2e8f0"/>
    <line x1="60" y1="102" x2="780" y2="102" stroke="#334155" stroke-width="1"/>
    <path d="{gt_sh}" fill="#0c4a6e"/>
    <path d="{gt_fg}" fill="#38bdf8"/>
    <path d="{txt_sh}" fill="#0f172a"/>
    <path d="{txt_fg}" fill="#ffffff"/>
    <g class="cursor">
      <path d="{cur_sh}" fill="#064e3b"/>
      <path d="{cur_fg}" fill="#34d399"/>
    </g>
    <line x1="60" y1="200" x2="780" y2="200" stroke="#334155" stroke-width="1"/>
    <path d="{p_name}" fill="#ffffff"/>
    <path d="{p_role}" fill="#34d399"/>
{badges_block}
    <g clip-path="url(#innerClip)">
      <rect x="36" y="-8" width="{W - 72}" height="3" fill="#38bdf8" opacity="0.32" class="scanline"/>
    </g>
  </g>
</svg>"""
    ET.fromstring(svg)
    return svg


if __name__ == "__main__":
    svg_output = build_svg()
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg_output)
    size_kb = len(svg_output.encode("utf-8")) / 1024
    print(f"Generated {OUTPUT_FILE} ({size_kb:.1f} KB)")
