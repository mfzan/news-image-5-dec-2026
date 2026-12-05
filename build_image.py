#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024, deterministic).

Pure Pillow, no network, no clock, no randomness: the same input always
produces the same bytes. Run:  python3 build_image.py
Writes entry.png next to this file.

Design: a broadsheet front page. Masthead, then a red "FOUR SHOCKS IN ONE
DAY" strip -- four small drawn scenes for the day's four hardest stories --
then a world atlas strip with a red pin per story, then six continent
columns of six dated stories each (36 total), then a footer.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

W, H = 1024, 1024
PAPER = (251, 246, 233)      # warm newsprint
INK = (16, 16, 16)
RED = (165, 22, 22)
NAVY = (22, 42, 82)
GREY = (101, 95, 86)
LAND = (214, 201, 176)
LAND_EDGE = (118, 106, 86)
RULE = (58, 53, 46)
SHOCK_BG = (246, 228, 222)

# ---------------------------------------------------------------- stories
# 36 real stories reported on Saturday 5 December 2026 (or carried in that
# day's papers), six per continent. Sources: BBC, Reuters, AP, AFP, WSJ,
# Al Jazeera, The Hindu, Cricbuzz.
STORIES = {
    "AFRICA": [
        "224 feared dead as migrant boat capsizes off Mauritania",
        "Senegal opens Youth Olympics, a first for Africa",
        "South Africa seal Test series, 176-run win at Newlands",
        "UN seeks $2.8bn to fight hunger in Horn of Africa",
        "Proteas win ODI series, 123-run win in Gqeberha",
        "Cape Town Sevens kick off at DHL Stadium",
    ],
    "ASIA": [
        "Kim ends first state visit to China",
        "India passes women's quota and delimitation bills",
        "Three more tankers hit mines in the Strait of Hormuz",
        "Rain floods Gaza displacement camps",
        "Hong Kong court jails Abby Choi killers for life",
        "Gukesh draws Game 9, Sindarov keeps chess lead",
    ],
    "EUROPE": [
        "Russian missiles hit Kyiv for a fourth evening",
        "Germany summons Russian envoy over embassy damage",
        "Five killed in blast at Russia's Sarov nuclear centre",
        "Norway ousts Nobel Peace chief, a first in 125 years",
        "Spain's right wins, PP and Vox take 186 seats",
        "Estonia shuts border with Russia for six months",
    ],
    "N. AMERICA": [
        "Fort Hood shooter faces firing squad today, first since 1961",
        "Supreme Court clears Fort Hood execution",
        "Haiti forces retake ground from gangs in Port-au-Prince",
        "US sheds 6,000 jobs; Bolton gets six months",
        "Nvidia chief grilled: AI chips 'smuggled into China'",
        "Trump lights National Christmas Tree",
    ],
    "S. AMERICA": [
        "Gonzalez returns to Venezuela after two years in exile",
        "Mercosur leaders gather in Montevideo amid tensions",
        "Argentina's Falklands oil bid rejected 18-3 by tribunal",
        "Paraguay ex-first lady charged in bank scandal",
        "Hostages seized in Cartagena supermarket robbery",
        "Pope Leo returns to 'second home' Chiclayo, Peru",
    ],
    "OCEANIA": [
        "Pallister completes golden treble in Beijing",
        "Teen sprinter breaks 60-year-old Australian 200m mark",
        "Hawks steamroll Sydney Kings by 13 in NBL",
        "Flames crush Perth Lynx by 24 in WNBL",
        "Leishman hunts Niemann at Australian Open",
        "Kyrgios set for comeback after drugs ban",
    ],
}
ORDER = ["AFRICA", "ASIA", "EUROPE", "N. AMERICA", "S. AMERICA", "OCEANIA"]

# The four shocks: (pictogram key, headline, deck line)
SHOCKS = [
    ("squad", "FIRING SQUAD AT FORT HOOD",
     "First US military execution since 1961, today at 1 pm"),
    ("missile", "MISSILES OVER KYIV",
     "Ballistic strikes hit the capital for a fourth evening"),
    ("mine", "MINES IN THE STRAIT OF HORMUZ",
     "Three more tankers hit; the strait stays shut"),
    ("coin", "BITCOIN UNDER $50,000",
     "Two-year low as encryption fears rattle crypto"),
]

# ---------------------------------------------------------------- fonts
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- map
# Rough continent outlines in (lon, lat); projected equirectangular into
# the map box. Schematic on purpose: a newspaper atlas, not a survey map.
CONTINENTS = {
    "N. AMERICA": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 80),
                    (-85, 70), (-75, 62), (-60, 47), (-70, 42), (-75, 35),
                    (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
                    (-125, 40), (-140, 60), (-165, 60)],
    "S. AMERICA": [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-35, -8),
                    (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -55),
                    (-73, -40), (-73, -20), (-80, -5)],
    "EUROPE": [(-10, 36), (-5, 44), (0, 50), (5, 58), (10, 57), (18, 56),
               (20, 60), (28, 71), (40, 68), (45, 60), (30, 55), (25, 45),
               (20, 40), (12, 44), (3, 43), (-2, 37), (-9, 38)],
    "AFRICA": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31),
               (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
               (32, -29), (25, -34), (18, -35), (15, -27), (12, -18),
               (9, -1), (9, 4), (-8, 5), (-15, 11)],
    "ASIA": [(40, 68), (55, 72), (70, 72), (90, 75), (110, 77), (130, 72),
             (160, 70), (178, 66), (170, 60), (160, 55), (142, 50),
             (140, 40), (130, 33), (122, 30), (110, 20), (105, 8),
             (100, 8), (95, 15), (90, 22), (80, 15), (77, 8), (72, 20),
             (65, 25), (58, 26), (52, 28), (48, 30), (43, 35), (40, 40)],
    "OCEANIA": [(113, -22), (114, -30), (115, -35), (124, -33), (129, -32),
                (132, -32), (137, -35), (140, -38), (145, -38), (150, -37),
                (153, -32), (153, -27), (146, -19), (142, -11), (137, -12),
                (132, -12), (126, -14), (122, -17), (114, -20)],
}
LABELS = {
    "N. AMERICA": (-100, 52),
    "S. AMERICA": (-60, -18),
    "EUROPE": (10, 66),
    "AFRICA": (20, 2),
    "ASIA": (100, 54),
    "OCEANIA": (135, -26),
}
# one red marker dot per story, at its approximate (lon, lat)
MARKERS = {
    "AFRICA": [(-17, 20), (32, 15), (18, -34), (40, 9), (26, -34), (18, -34)],
    "ASIA": [(127, 40), (77, 21), (57, 26), (34, 31), (114, 22), (104, 1)],
    "EUROPE": [(30, 50), (13, 52), (43, 55), (11, 60), (-4, 40), (24, 59)],
    "N. AMERICA": [(-98, 31), (-77, 39), (-72, 19), (-77, 39), (-122, 37), (-77, 39)],
    "S. AMERICA": [(-67, 10), (-56, -35), (-59, -52), (-57, -25), (-75, 10), (-77, -7)],
    "OCEANIA": [(151, -34), (151, -34), (151, -34), (151, -34), (145, -38), (145, -38)],
}


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170) / 360.0 * (x1 - x0)
    y = y0 + (78 - lat) / 135.0 * (y1 - y0)
    return (x, y)


# ---------------------------------------------------------------- shocks
def draw_shock(d, box, key):
    """Tiny drawn scene for one shock, inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    if key == "squad":
        # three rifle barrels aimed at a post, dawn sky
        d.rectangle([x0, y0, x1, y1], fill=(232, 214, 196))
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=RED, width=3)
        d.line([(cx - 26, cy), (cx + 26, cy)], fill=RED, width=2)
        d.line([(cx, cy - 26), (cx, cy + 26)], fill=RED, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
        d.line([(x0 + 8, y1 - 8), (cx - 30, cy + 14)], fill=INK, width=3)
        d.line([(x1 - 8, y1 - 8), (cx + 30, cy + 14)], fill=INK, width=3)
    elif key == "missile":
        # night sky, missile streaks over a skyline
        d.rectangle([x0, y0, x1, y1], fill=(24, 32, 58))
        for bx, bh in ((x0 + 10, 26), (x0 + 34, 40), (x0 + 62, 22), (x0 + 88, 34)):
            d.rectangle([bx, y1 - bh, bx + 18, y1], fill=(70, 78, 110))
        d.line([(x0 + 8, y0 + 14), (x1 - 30, y0 + 44)], fill=(255, 190, 80), width=3)
        d.ellipse([x1 - 34, y0 + 40, x1 - 26, y0 + 48], fill=(255, 220, 120))
        d.line([(x0 + 40, y0 + 8), (x1 - 10, y0 + 30)], fill=(255, 190, 80), width=2)
        d.ellipse([x0 + 44, y0 + 44, x0 + 52, y0 + 52], fill=(255, 120, 60))
    elif key == "mine":
        # sea, spiked mine, tanker silhouette
        d.rectangle([x0, y0, x1, y1], fill=(30, 64, 96))
        d.line([(x0, y1 - 26), (x1, y1 - 26)], fill=(120, 170, 210), width=2)
        d.rectangle([x0 + 12, y1 - 40, x1 - 12, y1 - 26], fill=(16, 16, 16))
        d.rectangle([x0 + 46, y1 - 52, x0 + 58, y1 - 40], fill=(16, 16, 16))
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=INK)
        for ang in range(0, 360, 45):
            import math
            a = math.radians(ang)
            d.line([(cx + 16 * math.cos(a), cy + 16 * math.sin(a)),
                    (cx + 26 * math.cos(a), cy + 26 * math.sin(a))],
                   fill=INK, width=3)
        d.ellipse([cx - 22, cy - 30, cx - 10, cy - 18], fill=(255, 200, 60))
    else:  # coin
        # plunging chart over a big B coin
        d.rectangle([x0, y0, x1, y1], fill=(250, 238, 210))
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(240, 178, 40),
                  outline=(180, 120, 10), width=2)
        draw_center(d, cx, cy - 22, "B", SANS_B(40), fill=(120, 78, 0))
        pts = [(x0 + 6, y0 + 16), (x0 + 34, y0 + 24), (x0 + 62, y0 + 22),
               (x0 + 90, y0 + 40), (x1 - 6, y0 + 56)]
        d.line(pts, fill=RED, width=3)
        d.ellipse([x1 - 12, y0 + 50, x1, y0 + 62], fill=RED)


# ---------------------------------------------------------------- draw
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26  # side margin
    right = W - mx

    # ---- masthead ------------------------------------------------------
    d.text((mx, 10), "THE WORLD IN ONE DAY", font=SERIF_B(64), fill=INK)
    d.line([(mx, 92), (right, 92)], fill=RULE, width=3)
    d.line([(mx, 96), (right, 96)], fill=RULE, width=1)
    small = SANS_B(14)
    d.text((mx, 102), "SATURDAY 5 DECEMBER 2026", font=small, fill=INK)
    mid = "36 STORIES  \u00b7  6 CONTINENTS  \u00b7  ONE FRONT PAGE"
    draw_center(d, W // 2, 102, mid, small, fill=RED)
    d.text((right - d.textlength("PRICE: ONE DAY", font=small), 102),
           "PRICE: ONE DAY", font=small, fill=INK)

    # ---- four shocks strip --------------------------------------------
    d.line([(mx, 128), (right, 128)], fill=RULE, width=1)
    draw_center(d, W // 2, 134, "FOUR SHOCKS IN ONE DAY",
                SANS_B(17), fill=RED)
    pw = (right - mx - 3 * 10) // 4
    py0, py1 = 158, 232
    for i, (key, head, deck) in enumerate(SHOCKS):
        x0 = mx + i * (pw + 10)
        x1 = x0 + pw
        draw_shock(d, (x0, py0, x1, py1), key)
        d.rectangle([x0, py0, x1, py1], outline=RULE, width=1)
        d.rectangle([x0, py1 + 4, x1, py1 + 4 + 52], fill=SHOCK_BG)
        lines = wrap(d, head, SANS_B(13), x1 - x0 - 8)
        y = py1 + 8
        for line in lines:
            draw_center(d, (x0 + x1) / 2, y, line, SANS_B(13), fill=INK)
            y += 16
        deck_lines = wrap(d, deck, SANS(11), x1 - x0 - 8)
        for line in deck_lines:
            draw_center(d, (x0 + x1) / 2, y, line, SANS(11), fill=GREY)
            y += 13

    # ---- world map -----------------------------------------------------
    map_y0, map_y1 = 330, 470
    d.line([(mx, map_y0 - 12), (right, map_y0 - 12)], fill=RULE, width=1)
    draw_center(d, W // 2, map_y0 - 8,
                "THE WORLD AT A GLANCE \u2014 EVERY STORY MARKED BY CONTINENT",
                SANS_B(12), fill=INK)
    box = (mx, map_y0 + 10, right, map_y1)
    for lon in range(-150, 181, 30):
        x = box[0] + (lon + 170) / 360.0 * (box[2] - box[0])
        d.line([(x, box[1]), (x, box[3])], fill=(230, 222, 204), width=1)
    for lat in (60, 30, 0, -30):
        y = box[1] + (78 - lat) / 135.0 * (box[3] - box[1])
        d.line([(box[0], y), (box[2], y)], fill=(230, 222, 204), width=1)
    for name, poly in CONTINENTS.items():
        pts = [project(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
        if name == "OCEANIA":
            nz = [project(lon, lat, box) for lon, lat in
                  [(167, -35), (174, -37), (178, -38), (175, -41),
                   (168, -46), (167, -45)]]
            d.polygon(nz, fill=LAND, outline=LAND_EDGE)
        for lon, lat in MARKERS[name]:
            x, y = project(lon, lat, box)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED)
        lx, ly = project(*LABELS[name], box)
        label = name
        lw = d.textlength(label, font=SANS_B(12))
        d.text((lx - lw / 2, ly - 18), label, font=SANS_B(12), fill=INK)
        count = "6 STORIES"
        cw = d.textlength(count, font=SANS_B(10))
        d.text((lx - cw / 2, ly - 4), count, font=SANS_B(10), fill=RED)

    # ---- six continent columns ----------------------------------------
    col_y0 = 486
    col_gap = 10
    col_w = (right - mx - 5 * col_gap) // 6
    head_f = SANS_B(14)
    body_f = SANS(13)
    num_f = SANS_B(13)
    for i, name in enumerate(ORDER):
        x0 = mx + i * (col_w + col_gap)
        x1 = x0 + col_w
        d.rectangle([x0, col_y0, x1, col_y0 + 28], fill=NAVY)
        draw_center(d, (x0 + x1) // 2, col_y0 + 7, name, head_f, fill=(255, 255, 255))
        y = col_y0 + 38
        for n, story in enumerate(STORIES[name], 1):
            d.text((x0, y), f"{n}.", font=num_f, fill=RED)
            tx = x0 + 18
            lines = wrap(d, story, body_f, x1 - tx - 2)
            for line in lines:
                d.text((tx, y), line, font=body_f, fill=INK)
                y += 17
            y += 9
        if i < 5:
            d.line([(x1 + col_gap // 2, col_y0), (x1 + col_gap // 2, y)],
                   fill=(200, 190, 170), width=1)

    # ---- footer ---------------------------------------------------------
    fy = 952
    d.line([(mx, fy), (right, fy)], fill=RULE, width=2)
    draw_center(d, W // 2, fy + 8,
                "36 STORIES \u00b7 6 CONTINENTS \u00b7 ONE FRONT PAGE",
                SANS_B(13), fill=INK)
    draw_center(d, W // 2, fy + 27,
                "All 36 stories reported on Saturday 5 December 2026  \u00b7  "
                "Sources: BBC, Reuters, AP, AFP, WSJ",
                SANS(11), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
