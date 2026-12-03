#!/usr/bin/env python3
"""Draw THE DAILY GLOBE for 3 December 2026 — one 1024x1024 PNG.

Reads stories.json (same dir, or $STORIES_JSON), writes entry.png next to it
(or $OUT_PNG). Pure stdlib + Pillow, no network, deterministic: same input
bytes -> same output bytes. Layout: masthead, numbers strip, 3 heroes,
world map + UTC timeline, 24-story grid (4x6), DATE CHECK footer.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (176, 42, 30)
GREY = (110, 105, 95)
LIGHT = (232, 226, 214)
LAND = (203, 196, 178)
SEA = (233, 236, 230)
RULE = (180, 172, 158)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 62)
F_DATE = font("DejaVuSans.ttf", 17)
F_NUM = font("DejaVuSans-Bold.ttf", 24)
F_NUMLAB = font("DejaVuSans.ttf", 10)
F_HERO_H = font("DejaVuSerif-Bold.ttf", 17)
F_HERO_D = font("DejaVuSans.ttf", 12)
F_TAG = font("DejaVuSans-Bold.ttf", 9)
F_HEAD = font("DejaVuSerif-Bold.ttf", 13)
F_DECK = font("DejaVuSans.ttf", 10)
F_MAP_LAB = font("DejaVuSans-Bold.ttf", 10)
F_TL_TIME = font("DejaVuSans-Bold.ttf", 11)
F_TL_TXT = font("DejaVuSans.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 11)
F_SEC = font("DejaVuSans-Bold.ttf", 12)


def wrap(text, fnt, width):
    """Greedy wrap on word boundaries using real font metrics."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered(dr, cx, y, text, fnt, fill=INK):
    dr.text((cx - fnt.getlength(text) / 2, y), text, font=fnt, fill=fill)


def line_h(fnt):
    return int(fnt.size * 1.22)


# ---------------------------------------------------------------- map data
# Rough continent outlines in (lon, lat). Stylised, not surveyed.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-92, 15),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-68, 76), (-60, 70)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-73, -20),
     (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -30), (12, -18), (8, -2), (9, 4), (-8, 5), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (28, 65), (25, 70), (18, 69),
     (12, 65), (5, 60), (-5, 58), (-10, 54), (-10, 43)],
    [(30, 60), (40, 68), (60, 70), (80, 73), (100, 76), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (160, 55), (150, 45),
     (140, 40), (130, 35), (122, 30), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (55, 26),
     (50, 29), (48, 30), (43, 35), (40, 38), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19), (142, -11),
     (136, -12), (132, -12), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (140, 36), (141, 38),
     (142, 40), (141, 44), (140, 42)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (174, -36), (172, -41),
     (168, -44)],
]


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170) / 360.0 * (x1 - x0)
    y = y0 + (75 - lat) / 130.0 * (y1 - y0)
    return x, y


# ---------------------------------------------------------------- hero art
def art_ballot(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    bx, by, bw, bh = x + w * 0.30, y + h * 0.42, w * 0.40, h * 0.42
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(52, 72, 110))
    dr.rectangle([bx - 8, by - 10, bx + bw + 8, by + 2], fill=(36, 50, 78))
    dr.rectangle([bx + bw * 0.32, by - 9, bx + bw * 0.68, by - 4], fill=PAPER)
    px, py = x + w * 0.42, y + h * 0.10
    dr.rectangle([px, py, px + w * 0.20, py + h * 0.30], fill=(255, 255, 255),
                 outline=INK, width=2)
    dr.line([px + 4, py + h * 0.16, px + w * 0.07, py + h * 0.24,
             px + w * 0.17, py + h * 0.05], fill=RED, width=3)


def art_flag(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 230, 238))
    px = x + w * 0.22
    dr.line([px, y + h * 0.12, px, y + h * 0.88], fill=INK, width=3)
    dr.polygon([(px, y + h * 0.12), (px + w * 0.55, y + h * 0.22),
                (px, y + h * 0.34)], fill=RED)
    dr.polygon([(px, y + h * 0.34), (px + w * 0.55, y + h * 0.44),
                (px, y + h * 0.56)], fill=(255, 255, 255))
    dr.ellipse([x + w * 0.70, y + h * 0.55, x + w * 0.78, y + h * 0.63],
               fill=(240, 200, 60))
    for i, cx in enumerate([0.62, 0.72, 0.82]):
        dr.rectangle([x + w * cx, y + h * (0.72 - i * 0.03), x + w * (cx + 0.06),
                      y + h * 0.86], fill=(70, 70, 70))


def art_car(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    dr.line([x + 8, y + h * 0.78, x + w - 8, y + h * 0.78], fill=INK, width=3)
    bx, by = x + w * 0.10, y + h * 0.48
    dr.polygon([(bx, by + h * 0.22), (bx + w * 0.18, by + h * 0.10),
                (bx + w * 0.55, by), (bx + w * 0.78, by + h * 0.06),
                (bx + w * 0.86, by + h * 0.22)], fill=RED)
    dr.polygon([(bx + w * 0.40, by), (bx + w * 0.52, by - h * 0.16),
                (bx + w * 0.62, by - h * 0.16), (bx + w * 0.66, by)],
               fill=(30, 30, 30))
    dr.rectangle([bx + w * 0.82, by - h * 0.20, bx + w * 0.88, by + h * 0.10],
                 fill=(30, 30, 30))
    for cx in (0.24, 0.70):
        cxp = x + w * cx
        dr.ellipse([cxp - 13, by + h * 0.12, cxp + 13, by + h * 0.12 + 26],
                   fill=INK)
        dr.ellipse([cxp - 6, by + h * 0.12 + 7, cxp + 6, by + h * 0.12 + 19],
                   fill=(200, 200, 200))


def art_globe(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 230, 238))
    cx, cy, r = x + w / 2, y + h * 0.48, h * 0.36
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 170, 200),
               outline=INK, width=2)
    dr.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r], outline=INK)
    dr.line([cx - r, cy, cx + r, cy], fill=INK, width=1)
    dr.line([cx, cy - r, cx, cy + r], fill=INK, width=1)
    dr.ellipse([cx - r * 0.55, cy - r * 0.55, cx - r * 0.05, cy - r * 0.1],
               fill=(90, 160, 90))
    dr.ellipse([cx + r * 0.1, cy + r * 0.15, cx + r * 0.6, cy + r * 0.6],
               fill=(90, 160, 90))
    dr.line([cx - r * 0.5, y + h * 0.88, cx + r * 0.5, y + h * 0.88],
            fill=INK, width=3)
    dr.line([cx, cy + r, cx, y + h * 0.88], fill=INK, width=2)


def art_rocket(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(24, 30, 52))
    for sx, sy in [(0.15, 0.15), (0.8, 0.2), (0.3, 0.08), (0.65, 0.1),
                   (0.9, 0.5), (0.1, 0.45)]:
        dr.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                   fill=(255, 255, 255))
    cx = x + w * 0.5
    dr.polygon([(cx, y + h * 0.10), (cx - w * 0.09, y + h * 0.38),
                (cx + w * 0.09, y + h * 0.38)], fill=RED)
    dr.rectangle([cx - w * 0.09, y + h * 0.38, cx + w * 0.09, y + h * 0.62],
                 fill=(240, 240, 240))
    dr.ellipse([cx - w * 0.035, y + h * 0.44, cx + w * 0.035, y + h * 0.54],
               fill=(120, 170, 200), outline=INK)
    dr.polygon([(cx - w * 0.09, y + h * 0.55), (cx - w * 0.18, y + h * 0.72),
                (cx - w * 0.09, y + h * 0.62)], fill=RED)
    dr.polygon([(cx + w * 0.09, y + h * 0.55), (cx + w * 0.18, y + h * 0.72),
                (cx + w * 0.09, y + h * 0.62)], fill=RED)
    dr.polygon([(cx - w * 0.05, y + h * 0.62), (cx + w * 0.05, y + h * 0.62),
                (cx + w * 0.02, y + h * 0.85), (cx - w * 0.02, y + h * 0.85)],
               fill=(240, 180, 60))


def art_storm(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(196, 208, 220))
    cx, cy = x + w * 0.5, y + h * 0.38
    dr.ellipse([cx - w * 0.30, cy - h * 0.12, cx - w * 0.02, cy + h * 0.14],
               fill=(90, 100, 115))
    dr.ellipse([cx - w * 0.12, cy - h * 0.22, cx + w * 0.18, cy + h * 0.12],
               fill=(70, 80, 95))
    dr.ellipse([cx + w * 0.05, cy - h * 0.10, cx + w * 0.32, cy + h * 0.14],
               fill=(90, 100, 115))
    dr.polygon([(cx + w * 0.05, cy + h * 0.12), (cx - w * 0.05, cy + h * 0.38),
                (cx + w * 0.02, cy + h * 0.38), (cx - w * 0.08, cy + h * 0.62),
                (cx + w * 0.14, cy + h * 0.30), (cx + w * 0.07, cy + h * 0.30),
                (cx + w * 0.16, cy + h * 0.12)], fill=(240, 200, 60))
    for rx in (0.25, 0.45, 0.65, 0.85):
        dr.line([x + w * rx, y + h * 0.68, x + w * (rx - 0.03), y + h * 0.82],
                fill=(60, 90, 140), width=3)


def art_court(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    dr.polygon([(x + w * 0.15, y + h * 0.30), (x + w * 0.5, y + h * 0.10),
                (x + w * 0.85, y + h * 0.30)], fill=(90, 80, 70))
    for i in range(5):
        cx = x + w * (0.20 + i * 0.15)
        dr.rectangle([cx - 6, y + h * 0.32, cx + 6, y + h * 0.78],
                     fill=(240, 236, 226), outline=INK)
    dr.rectangle([x + w * 0.12, y + h * 0.78, x + w * 0.88, y + h * 0.86],
                 fill=(90, 80, 70))
    dr.rectangle([x + w * 0.42, y + h * 0.55, x + w * 0.58, y + h * 0.78],
                 fill=(60, 50, 40))


def art_ship(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 230, 238))
    dr.polygon([(x + w * 0.15, y + h * 0.55), (x + w * 0.85, y + h * 0.55),
                (x + w * 0.75, y + h * 0.75), (x + w * 0.25, y + h * 0.75)],
               fill=(70, 60, 50))
    dr.line([x + w * 0.5, y + h * 0.15, x + w * 0.5, y + h * 0.55], fill=INK,
            width=3)
    dr.polygon([(x + w * 0.5, y + h * 0.15), (x + w * 0.78, y + h * 0.32),
                (x + w * 0.5, y + h * 0.32)], fill=(255, 255, 255))
    for i, wy in enumerate((0.80, 0.86, 0.92)):
        dr.arc([x + w * 0.05, y + h * wy, x + w * 0.95, y + h * (wy + 0.10)],
               0, 180, fill=(60, 90, 140), width=2)


def art_parliament(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    dr.rectangle([x + w * 0.15, y + h * 0.45, x + w * 0.85, y + h * 0.85],
                 fill=(200, 190, 170), outline=INK)
    dr.pieslice([x + w * 0.38, y + h * 0.12, x + w * 0.62, y + h * 0.48],
                180, 360, fill=(120, 90, 70))
    dr.rectangle([x + w * 0.47, y + h * 0.05, x + w * 0.53, y + h * 0.16],
                 fill=(120, 90, 70))
    for i in range(4):
        cx = x + w * (0.25 + i * 0.17)
        dr.rectangle([cx - 5, y + h * 0.52, cx + 5, y + h * 0.85],
                     fill=(240, 236, 226), outline=INK)
    dr.ellipse([x + w * 0.72, y + h * 0.14, x + w * 0.82, y + h * 0.24],
               fill=(240, 200, 60))


def art_mountain(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 230, 238))
    dr.ellipse([x + w * 0.68, y + h * 0.10, x + w * 0.84, y + h * 0.26],
               fill=(240, 200, 60))
    dr.polygon([(x + w * 0.05, y + h * 0.85), (x + w * 0.35, y + h * 0.20),
                (x + w * 0.62, y + h * 0.85)], fill=(90, 100, 110))
    dr.polygon([(x + w * 0.28, y + h * 0.32), (x + w * 0.35, y + h * 0.20),
                (x + w * 0.42, y + h * 0.32)], fill=(255, 255, 255))
    dr.polygon([(x + w * 0.40, y + h * 0.85), (x + w * 0.68, y + h * 0.30),
                (x + w * 0.95, y + h * 0.85)], fill=(70, 80, 90))
    dr.polygon([(x + w * 0.62, y + h * 0.40), (x + w * 0.68, y + h * 0.30),
                (x + w * 0.74, y + h * 0.40)], fill=(255, 255, 255))


def art_scales(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    cx = x + w * 0.5
    dr.line([cx, y + h * 0.15, cx, y + h * 0.82], fill=INK, width=3)
    dr.line([cx - w * 0.30, y + h * 0.22, cx + w * 0.30, y + h * 0.22],
            fill=INK, width=3)
    for s in (-1, 1):
        px = cx + s * w * 0.30
        dr.line([px, y + h * 0.22, px, y + h * 0.48], fill=INK, width=2)
        dr.pieslice([px - w * 0.11, y + h * 0.48, px + w * 0.11,
                     y + h * 0.62], 0, 180, fill=(180, 150, 60))
    dr.line([cx - w * 0.18, y + h * 0.82, cx + w * 0.18, y + h * 0.82],
            fill=INK, width=3)
    dr.ellipse([cx - 5, y + h * 0.12, cx + 5, y + h * 0.20], fill=RED)


def art_trophy(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    cx = x + w * 0.5
    dr.polygon([(cx - w * 0.16, y + h * 0.18), (cx + w * 0.16, y + h * 0.18),
                (cx + w * 0.10, y + h * 0.50), (cx - w * 0.10, y + h * 0.50)],
               fill=(220, 180, 60), outline=INK)
    dr.arc([cx - w * 0.26, y + h * 0.20, cx - w * 0.06, y + h * 0.44],
           90, 270, fill=(180, 150, 60), width=4)
    dr.arc([cx + w * 0.06, y + h * 0.20, cx + w * 0.26, y + h * 0.44],
           270, 90, fill=(180, 150, 60), width=4)
    dr.rectangle([cx - w * 0.03, y + h * 0.50, cx + w * 0.03, y + h * 0.68],
                 fill=(180, 150, 60))
    dr.rectangle([cx - w * 0.12, y + h * 0.68, cx + w * 0.12, y + h * 0.74],
                 fill=(180, 150, 60))
    for sx, sy in [(0.15, 0.2), (0.85, 0.15), (0.8, 0.6), (0.12, 0.6)]:
        dr.ellipse([x + w * sx, y + h * sy, x + w * sx + 4, y + h * sy + 4],
                   fill=RED)


def art_mic(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    cx = x + w * 0.5
    dr.rectangle([cx - w * 0.16, y + h * 0.62, cx + w * 0.16, y + h * 0.85],
                 fill=(90, 80, 70))
    dr.line([cx, y + h * 0.38, cx, y + h * 0.62], fill=INK, width=3)
    dr.ellipse([cx - w * 0.09, y + h * 0.14, cx + w * 0.09, y + h * 0.38],
               fill=(60, 60, 60))
    for i in range(3):
        yy = y + h * (0.20 + i * 0.06)
        dr.arc([cx - w * 0.16, yy, cx + w * 0.16, yy + h * 0.10], 180, 360,
               fill=GREY, width=2)


def art_satellite(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(24, 30, 52))
    for sx, sy in [(0.12, 0.12), (0.85, 0.18), (0.25, 0.85), (0.9, 0.75),
                   (0.6, 0.08)]:
        dr.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                   fill=(255, 255, 255))
    cx, cy = x + w * 0.5, y + h * 0.45
    dr.ellipse([cx - w * 0.30, cy - h * 0.28, cx + w * 0.30, cy + h * 0.28],
               outline=(150, 160, 190), width=1)
    dr.rectangle([cx - w * 0.20, cy - h * 0.10, cx - w * 0.05, cy + h * 0.10],
                 fill=(60, 90, 160))
    dr.rectangle([cx + w * 0.05, cy - h * 0.10, cx + w * 0.20, cy + h * 0.10],
                 fill=(60, 90, 160))
    dr.rectangle([cx - w * 0.05, cy - h * 0.07, cx + w * 0.05, cy + h * 0.07],
                 fill=(220, 220, 220))
    dr.line([cx + w * 0.05, cy - h * 0.07, cx + w * 0.14, cy - h * 0.20],
            fill=(220, 220, 220), width=2)


ART = {"ballot": art_ballot, "flag": art_flag, "car": art_car,
       "globe": art_globe, "rocket": art_rocket, "storm": art_storm,
       "court": art_court, "ship": art_ship, "parliament": art_parliament,
       "mountain": art_mountain, "scales": art_scales, "trophy": art_trophy,
       "mic": art_mic, "satellite": art_satellite}


# ---------------------------------------------------------------- build
def build(data, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    M = 28  # margin

    # --- masthead
    draw_centered(dr, W // 2, 14, "THE DAILY GLOBE", F_TITLE)
    dr.line([M, 96, W - M, 96], fill=INK, width=2)
    draw_centered(dr, W // 2, 102, data["date_line"], F_DATE)
    dr.line([M, 128, W - M, 128], fill=INK, width=1)

    # --- numbers strip (6)
    nums = data["numbers"]
    assert len(nums) == 6, "numbers strip must hold exactly 6"
    cell_w = (W - 2 * M) / 6
    y_num, y_lab = 136, 164
    for i, n in enumerate(nums):
        cx = M + cell_w * i + cell_w / 2
        draw_centered(dr, cx, y_num, n["value"], F_NUM, fill=RED)
        for j, ln in enumerate(wrap(n["label"], F_NUMLAB, cell_w - 12)):
            assert j < 2, "number label over 2 lines: %r" % n["label"]
            draw_centered(dr, cx, y_lab + j * 12, ln, F_NUMLAB, fill=GREY)
        if i:
            dr.line([M + cell_w * i, 138, M + cell_w * i, 188], fill=RULE,
                    width=1)
    dr.line([M, 196, W - M, 196], fill=INK, width=2)

    # --- heroes (3)
    heroes = data["heroes"]
    assert len(heroes) == 3, "need exactly 3 heroes"
    hero_y, hero_h = 206, 196
    col_w = (W - 2 * M - 2 * 16) / 3
    art_h = 118
    for i, hv in enumerate(heroes):
        x = M + i * (col_w + 16)
        art = ART.get(hv.get("art", "globe"))
        assert art is not None, "unknown hero art: %r" % hv.get("art")
        art(dr, x, hero_y, col_w, art_h)
        dr.rectangle([x, hero_y, x + col_w, hero_y + art_h], outline=INK,
                     width=1)
        hl = wrap(hv["headline"], F_HERO_H, col_w - 6)
        assert len(hl) <= 2, "hero headline over 2 lines: %r" % hv["headline"]
        yy = hero_y + art_h + 8
        for ln in hl:
            dr.text((x + 3, yy), ln, font=F_HERO_H, fill=INK)
            yy += line_h(F_HERO_H)
        dl = wrap(hv["deck"], F_HERO_D, col_w - 6)
        assert len(dl) <= 3, "hero deck over 3 lines: %r" % hv["deck"]
        for ln in dl:
            dr.text((x + 3, yy), ln, font=F_HERO_D, fill=INK)
            yy += line_h(F_HERO_D)
        assert yy <= hero_y + hero_h, "hero %d overflows" % i
    dr.line([M, 410, W - M, 410], fill=INK, width=2)

    # --- map + timeline
    map_box = (M, 430, 640, 602)
    tl_x = 664
    dr.text((M, 414), "THE WORLD TODAY", font=F_SEC, fill=INK)
    dr.text((tl_x, 414), "THURSDAY IN UTC", font=F_SEC, fill=INK)
    dr.rectangle(map_box, fill=SEA, outline=INK, width=1)
    for lon in range(-150, 181, 30):
        gx, _ = lonlat_to_xy(lon, 75, map_box)
        dr.line([gx, map_box[1], gx, map_box[3]], fill=(220, 224, 218),
                width=1)
    for lat in (60, 30, 0, -30):
        _, gy = lonlat_to_xy(0, lat, map_box)
        dr.line([map_box[0], gy, map_box[2], gy], fill=(220, 224, 218),
                width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, map_box) for lon, lat in poly]
        dr.polygon(pts, fill=LAND, outline=(150, 142, 125))

    # pins: two-pass — labels first, dots only for placed pins
    placed, dropped = [], []
    label_boxes = []
    for pin in data.get("pins", []):
        px, py = lonlat_to_xy(pin["lon"], pin["lat"], map_box)
        lab = pin["label"]
        lw = F_MAP_LAB.getlength(lab) + 8
        lh = 15
        # try below, then above
        cands = [(px - lw / 2, py + 7), (px - lw / 2, py - 7 - lh)]
        box = None
        for bx, by in cands:
            cand = (bx, by, bx + lw, by + lh)
            if (cand[0] < map_box[0] or cand[2] > map_box[2]
                    or cand[1] < map_box[1] or cand[3] > map_box[3]):
                continue
            if any(not (cand[2] < o[0] or cand[0] > o[2] or cand[3] < o[1]
                        or cand[1] > o[3]) for o in label_boxes):
                continue
            box = cand
            break
        if box is None:
            dropped.append(pin["label"])
            continue
        label_boxes.append(box)
        placed.append((pin, px, py, box))
    for pin, px, py, box in placed:
        dr.rectangle(box, fill=(255, 255, 255), outline=INK, width=1)
        dr.text((box[0] + 4, box[1] + 2), pin["label"], font=F_MAP_LAB,
                fill=INK)
        dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=INK,
                   width=1)

    # timeline (timed items only)
    ty = 438
    for item in data["timeline"]:
        t = item["time"]
        assert ":" in t, "timeline item needs a UTC time: %r" % item
        dr.text((tl_x, ty), t, font=F_TL_TIME, fill=RED)
        lines = wrap(item["text"], F_TL_TXT, W - M - tl_x - 44)
        assert len(lines) <= 2, "timeline text over 2 lines: %r" % item
        yy = ty
        for ln in lines:
            dr.text((tl_x + 44, yy), ln, font=F_TL_TXT, fill=INK)
            yy += line_h(F_TL_TXT)
        ty = yy + 6
        assert ty <= 606, "timeline overflows map section"
    dr.line([M, 612, W - M, 612], fill=INK, width=2)

    # --- grid: 24 stories, 4 rows x 6 cols
    grid = data["grid"]
    assert len(grid) == 24, "grid must hold exactly 24 stories, got %d" % len(grid)
    gx0, gy0 = M, 622
    gw = (W - 2 * M - 5 * 10) / 6
    gh = 88
    for idx, st in enumerate(grid):
        r, c = divmod(idx, 6)
        x = gx0 + c * (gw + 10)
        y = gy0 + r * gh
        dr.text((x, y), st["region"].upper(), font=F_TAG, fill=RED)
        hl = wrap(st["headline"], F_HEAD, gw)
        assert len(hl) <= 2, "grid headline over 2 lines: %r" % st["headline"]
        yy = y + 13
        for ln in hl:
            dr.text((x, yy), ln, font=F_HEAD, fill=INK)
            yy += line_h(F_HEAD)
        dl = wrap(st["deck"], F_DECK, gw)
        assert len(dl) <= 3, "grid deck over 3 lines: %r" % st["deck"]
        for ln in dl:
            dr.text((x, yy), ln, font=F_DECK, fill=INK)
            yy += line_h(F_DECK)
        assert yy <= y + gh - 2, "grid cell %d overflows" % idx
        if c < 5:
            dr.line([x + gw + 5, y + 2, x + gw + 5, y + gh - 8], fill=RULE,
                    width=1)
    assert gy0 + 4 * gh <= 978, "grid overflows footer"

    # --- footer
    dr.line([M, 984, W - M, 984], fill=INK, width=2)
    foot = ("DATE CHECK — Every story above happened or was first reported "
            "on Thursday, 3 December 2026. Research cut-off 12:00 UTC / "
            "19:00 WIB, 3 December 2026.")
    for j, ln in enumerate(wrap(foot, F_FOOT, W - 2 * M)):
        dr.text((M, 992 + j * 14), ln, font=F_FOOT, fill=GREY)

    img.save(out_path, format="PNG", optimize=True)
    return placed, dropped


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    stories_path = os.environ.get("STORIES_JSON",
                                   os.path.join(here, "stories.json"))
    out_path = os.environ.get("OUT_PNG", os.path.join(here, "entry.png"))
    with open(stories_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    placed, dropped = build(data, out_path)
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    print("pins placed: %d %s" % (len(placed), [p[0]["label"] for p in placed]))
    print("pins dropped: %d %s" % (len(dropped), dropped))


if __name__ == "__main__":
    main()
