#!/usr/bin/env python3
"""Generate animated retro terminal SVG banner (no external packages needed)."""

import random
import xml.etree.ElementTree as ET

OUTPUT_FILE = "mxyur05-terminal.svg"

# ---- Edit your banner text here ----
HERO_TEXT = ">_ @Mxyur05"
TOP_BADGE = "GITHUB"
FULL_NAME = "MAYUR BIPIN MISHRA"
ROLE_TEXT = "[ SOFTWARE & APPLIED AI ENGINEER ]"
BOTTOM_BADGES = [
    "2X NVIDIA DLI",
    "GOOGLE CLOUD WINNER",
    "B.E. '27 · MUMBAI",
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

# 5x7 crisp bitmap font (renders identically on every OS and browser)
SMALL_FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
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
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def bitmap_width(text, font, px, gap):
    return (sum(len(font[ch][0]) for ch in text) + gap * (len(text) - 1)) * px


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


def corner_plus_path(bx, by, bw, bh, arm=4.5):
    pts = [(bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)]
    return "".join(
        f"M{round(px - arm, 1)},{round(py, 1)}h{arm * 2}"
        f"M{round(px, 1)},{round(py - arm, 1)}v{arm * 2}"
        for px, py in pts
    )


def build_svg():
    W, H = 840, 396
    rng = random.Random(42)

    rain_paths = []
    edge_xs = [8, 19, 813, 824]
    top_bot_xs = list(range(46, W - 40, 38))
    for idx, x in enumerate(edge_xs + top_bot_xs):
        is_edge = x in edge_xs
        dur = round(rng.uniform(4.5, 8.8), 2)
        delay = round(rng.uniform(-8.5, 0.0), 2)
        col = "#4ade80" if idx % 2 == 0 else "#22c55e"
        op = "0.78" if is_edge else "0.24"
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
        d_str = "".join(d)
        rain_paths.append(
            f'    <path d="{d_str}" fill="{col}" opacity="{op}" class="rain" '
            f'style="animation-duration:{dur}s;animation-delay:{delay}s"/>'
        )
    rain_block = "\n".join(rain_paths)

    px_h, gap_h = 8.0, 1.0
    total_cells = (
        sum(len(HERO_FONT[ch][0]) for ch in HERO_TEXT)
        + gap_h * (len(HERO_TEXT) - 1)
    )
    x0 = (W - total_cells * px_h) / 2.0
    y0 = 124.0

    d_gt_sh, d_gt_fg = [], []
    d_cur_sh, d_cur_fg = [], []
    d_txt_sh, d_txt_fg = [], []
    cx_cells = 0.0
    for ch in HERO_TEXT:
        ox = x0 + cx_cells * px_h
        if ch == ">":
            d_gt_sh.append(glyph_path(ch, ox + 2.5, y0 + 2.5, px_h))
            d_gt_fg.append(glyph_path(ch, ox, y0, px_h))
        elif ch == "_":
            d_cur_sh.append(glyph_path(ch, ox + 2.0, y0 + 2.0, px_h))
            d_cur_fg.append(glyph_path(ch, ox, y0, px_h))
        elif ch != " ":
            d_txt_sh.append(glyph_path(ch, ox + 2.5, y0 + 2.5, px_h))
            d_txt_fg.append(glyph_path(ch, ox, y0, px_h))
        cx_cells += len(HERO_FONT[ch][0]) + gap_h

    gt_sh, gt_fg = "".join(d_gt_sh), "".join(d_gt_fg)
    cur_sh, cur_fg = "".join(d_cur_sh), "".join(d_cur_fg)
    txt_sh, txt_fg = "".join(d_txt_sh), "".join(d_txt_fg)

    p_gh, w_gh = render_bitmap_path(TOP_BADGE, SMALL_FONT, 420, 72, px=2.5, gap=1.2)
    p_name, _ = render_bitmap_path(FULL_NAME, SMALL_FONT, 420, 228, px=4.0, gap=1.5)
    p_role, _ = render_bitmap_path(ROLE_TEXT, SMALL_FONT, 420, 266, px=2.4, gap=1.0)

    gh_bw = round(w_gh + 52, 1)
    gh_bx = round(420 - gh_bw / 2.0, 1)
    gh_plus = corner_plus_path(gh_bx, 55, gh_bw, 34)

    b_px, b_gap, pad_x, badge_gap = 2.0, 1.0, 16.0, 24.0
    bws = [
        round(bitmap_width(lbl, SMALL_FONT, b_px, b_gap) + pad_x * 2, 1)
        for lbl in BOTTOM_BADGES
    ]
    total_row_w = sum(bws) + badge_gap * (len(BOTTOM_BADGES) - 1)
    bx_cur = (W - total_row_w) / 2.0
    badge_elems = []
    for lbl, bw in zip(BOTTOM_BADGES, bws):
        bcx = bx_cur + bw / 2.0
        p_lbl, _ = render_bitmap_path(lbl, SMALL_FONT, bcx, 322, px=b_px, gap=b_gap)
        bx_r = round(bx_cur, 1)
        plus_d = corner_plus_path(bx_r, 304, bw, 36)
        badge_elems.append(
            f'    <rect x="{bx_r}" y="304" width="{bw}" height="36" rx="2" '
            f'fill="#030712" stroke="#22d3ee" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
            f'    <path d="{plus_d}" stroke="#22d3ee" stroke-width="1.8" fill="none"/>\n'
            f'    <path d="{p_lbl}" fill="#e2e8f0"/>'
        )
        bx_cur += bw + badge_gap
    badges_block = "\n".join(badge_elems)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Mxyur05 — Mayur Bipin Mishra">
  <defs>
    <clipPath id="cardClip"><rect x="0" y="0" width="{W}" height="{H}" rx="12"/></clipPath>
    <clipPath id="innerClip"><rect x="36" y="24" width="{W - 72}" height="{H - 48}" rx="6"/></clipPath>
    <filter id="glowCyan" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glowGreen" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .rain {{ animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }}
    @keyframes fall {{ 0% {{ transform: translateY(-100px); }} 100% {{ transform: translateY(100px); }} }}
    .cursor {{ animation: blink 1.05s steps(1, end) infinite; }}
    @keyframes blink {{ 0%, 52% {{ opacity: 1; }} 52.01%, 100% {{ opacity: 0; }} }}
    .scanline {{ animation: scan 6.5s linear infinite; }}
    @keyframes scan {{ 0% {{ transform: translateY(-10px); opacity: 0; }} 8% {{ opacity: 0.22; }} 92% {{ opacity: 0.22; }} 100% {{ transform: translateY(390px); opacity: 0; }} }}
  </style>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="{W}" height="{H}" fill="#050a0e"/>
{rain_block}
    <rect x="34" y="22" width="{W - 68}" height="{H - 44}" rx="8" fill="#03070b" fill-opacity="0.93"/>
    <rect x="28" y="16" width="{W - 56}" height="{H - 32}" rx="8" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="10 6"/>
    <rect x="36" y="24" width="{W - 72}" height="{H - 48}" rx="6" fill="none" stroke="#22d3ee" stroke-width="1.2" stroke-dasharray="8 6" stroke-opacity="0.82"/>
    <rect x="{gh_bx}" y="55" width="{gh_bw}" height="34" rx="2" fill="#030712" stroke="#22d3ee" stroke-width="1.5" stroke-dasharray="6 4"/>
    <path d="{gh_plus}" stroke="#22d3ee" stroke-width="1.8" fill="none"/>
    <path d="{p_gh}" fill="#e2e8f0"/>
    <path d="{gt_sh}" fill="#0c4a6e"/>
    <path d="{gt_fg}" fill="#22d3ee" filter="url(#glowCyan)"/>
    <path d="{txt_sh}" fill="#0891b2"/>
    <path d="{txt_fg}" fill="#f0f6fc" filter="url(#glowCyan)"/>
    <g class="cursor" filter="url(#glowGreen)">
      <path d="{cur_sh}" fill="#064e3b"/>
      <path d="{cur_fg}" fill="#4ade80"/>
    </g>
    <path d="{p_name}" fill="#f0f6fc"/>
    <path d="{p_role}" fill="#4ade80"/>
{badges_block}
    <g clip-path="url(#innerClip)">
      <rect x="36" y="-8" width="{W - 72}" height="3" fill="#22d3ee" opacity="0.22" class="scanline"/>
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
