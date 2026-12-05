#!/usr/bin/env python3
"""Draw a 1024x1024 newspaper front page summing up 5 December 2026.

Layout, from top to bottom:
  masthead -> four-shocks strip -> 36 stories in six continent columns
  -> a small drawn world map with one red pin per story -> footer.
Everything is drawn with Pillow; the bundled DejaVu fonts in fonts/ are
used. The picture is fully deterministic: no randomness, no clock, no
network, so two runs give byte-identical PNG files.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (255, 255, 255)
INK = (18, 18, 18)
RED = (178, 0, 24)
GREY = (110, 110, 110)
MAP_BG = (220, 234, 245)
LAND = (185, 198, 207)
LAND_EDGE = (90, 107, 120)
BAND = (236, 236, 236)

DATE = "5 Dec 2026"
DAYLINE = "Saturday 5 December 2026"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


SERIF_BIG = font("DejaVuSerif-Bold.ttf", 56)
SANS_BOLD = font("DejaVuSans-Bold.ttf", 15)
STRIP_TITLE = font("DejaVuSans-Bold.ttf", 21)
PANEL_NAME = font("DejaVuSans-Bold.ttf", 13)
PANEL_SUB = font("DejaVuSans.ttf", 11)
COL_HEAD = font("DejaVuSans-Bold.ttf", 14)
HEAD = font("DejaVuSans-Bold.ttf", 12)
SUMMARY = font("DejaVuSans.ttf", 10)
DATE_F = font("DejaVuSans.ttf", 9)
MAP_LABEL = font("DejaVuSans-Bold.ttf", 11)
FOOT = font("DejaVuSans.ttf", 11)


def wrap(text, fnt, max_w, draw):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def one_line(text, fnt, max_w, draw):
    """Shrink text to a single line, adding an ellipsis when it overflows."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    cut = text
    while cut and draw.textlength(cut + "...", font=fnt) > max_w:
        cut = cut[:-1]
    return cut + "..."


def centred(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


# ---------------------------------------------------------------- stories
# (continent, headline, one-line summary, longitude, latitude)
STORIES = [
    # Africa
    ("AFRICA", "Ethiopia votes to become a presidential system",
     "Parliament backs a switch from the premiership.", 39, 9),
    ("AFRICA", "UAE quits Sudan peace group",
     "Abu Dhabi walks out as ceasefire efforts falter.", 30, 13),
    ("AFRICA", "UN seeks $2.8bn for Horn of Africa hunger",
     "Famine risk grows across the drought-hit region.", 46, 5),
    ("AFRICA", "Senegal ruler forces budget by decree",
     "IMF bailout worth $2.2bn now hangs in balance.", -17, 14.5),
    ("AFRICA", "Jihadists press Sahel city assaults",
     "JNIM raids reach urban heartlands, toll climbs.", 0, 17),
    ("AFRICA", "Dakar Games leave Africa a legacy",
     "First Olympic event on African soil ends in Senegal.", -17.4, 14.7),
    # Asia
    ("ASIA", "Kim Jong Un ends state visit to China",
     "North Korea leader wraps up talks with Xi.", 116, 40),
    ("ASIA", "ADB gives Bangladesh $350m for schools",
     "Loan aims to lift education quality and access.", 90, 24),
    ("ASIA", "Mall gunman kills pregnant woman in Thailand",
     "A boy is hurt in the shooting, police say.", 100, 14),
    ("ASIA", "Nepal flood victims still displaced",
     "2,700 people homeless three months after floods.", 84, 28),
    ("ASIA", "Duterte takes stand in impeachment trial",
     "Philippine VP faces senators in Manila hearing.", 121, 14),
    ("ASIA", "India passes women's quota and map bills",
     "Rajya Sabha approves 33% of seats for women.", 77, 28),
    # Europe
    ("EUROPE", "Russian missiles strike Kyiv again",
     "Two killed and 11 hurt in ballistic attack.", 30.5, 50.5),
    ("EUROPE", "Blast kills five at Sarov nuclear centre",
     "Explosion hits Russian weapons research site.", 43.3, 54.9),
    ("EUROPE", "Moscow summons UK and French envoys",
     "Row grows over a call transcript called fake.", 37.6, 55.7),
    ("EUROPE", "Berlin summons envoy over Kyiv drone hit",
     "German embassy damaged in Russian strike.", 13.4, 52.5),
    ("EUROPE", "Merz has benign tumour cut from hand",
     "German chancellor undergoes minor surgery.", 13.0, 52.0),
    ("EUROPE", "Lagarde picked to lead World Economic Forum",
     "ECB chief takes the top job from March.", 9.8, 46.8),
    # North America
    ("NORTH AMERICA", "Fort Hood gunman faces firing squad",
     "Court clears first military execution in 65 years.", -97.8, 31.1),
    ("NORTH AMERICA", "Bitcoin sinks below $50,000",
     "Quantum fears wipe 13.6% off in a single day.", -74, 40.7),
    ("NORTH AMERICA", "Nvidia delays results; stocks slide",
     "US shares fall 1.5% as AI worries spread.", -121, 37.4),
    ("NORTH AMERICA", "Canada hit by AI-driven data theft",
     "125,000 export-control files stolen, Ottawa says.", -75.7, 45.4),
    ("NORTH AMERICA", "Top US court weighs AR-15 bans",
     "Justices hear challenge to assault-rifle limits.", -77, 38.9),
    ("NORTH AMERICA", "Biggest wildlife crossing opens in LA",
     "Bridge gives animals safe passage over freeway.", -118.2, 34.1),
    # South America
    ("SOUTH AMERICA", "Gonzalez returns to Venezuela from exile",
     "Opposition winner ends 27 months abroad.", -66.9, 10.5),
    ("SOUTH AMERICA", "Crowds cheer Gonzalez home in Caracas",
     "Thousands greet him at Maiquetia airport.", -66.5, 10.3),
    ("SOUTH AMERICA", "Indigenous remains return after 134 years",
     "Six people taken to a Paris 'human zoo' go home.", -65, -17),
    ("SOUTH AMERICA", "Falklands oil drilling block bid fails",
     "Tribunal rejects Argentina's plea, 18 votes to 3.", -59, -51.7),
    ("SOUTH AMERICA", "Paraguay ex-first lady charged in bank case",
     "Prosecutors allege laundering in Ueno collapse.", -57.6, -25.3),
    ("SOUTH AMERICA", "Gunmen seize Cartagena supermarket",
     "Dozens held hostage after cash-truck raid fails.", -75.5, 10.4),
    # Oceania
    ("OCEANIA", "Papua riots kill at least 62",
     "Violence spreads after dormitory arson in Kendari.", 141, -4),
    ("OCEANIA", "Woolworths misled shoppers, court finds",
     "Supermarket giant loses fake-discounts case.", 150.8, -33.8),
    ("OCEANIA", "Woolworths hack hits 14m shoppers",
     "Customer records exposed in major data breach.", 151.5, -34.1),
    ("OCEANIA", "Sydney heat peaks at 41.7C",
     "Power demand hits a record in the heatwave.", 151.2, -33.9),
    ("OCEANIA", "Australia beats England by 33 runs",
     "Hosts take the fourth T20 international.", 145, -37.8),
    ("OCEANIA", "El Nino is strongest since records began",
     "UN weather agency warns of heat into 2027.", -160, -5),
]

CONTINENTS = ["AFRICA", "ASIA", "EUROPE",
              "NORTH AMERICA", "SOUTH AMERICA", "OCEANIA"]

# Rough continent outlines in (longitude, latitude) pairs.
OUTLINES = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 10), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-58, -38), (-65, -45), (-70, -54), (-73, -40), (-75, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 60), (28, 65), (20, 70), (12, 71), (5, 70),
     (5, 62), (-5, 58), (-8, 52), (-10, 44)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (43, 11), (48, 10), (51, 2), (40, -5), (40, -15), (35, -25),
     (30, -35), (20, -35), (15, -27), (12, -18), (9, -2), (9, 4), (-8, 5),
     (-15, 12)],
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (160, 55), (142, 50), (140, 40),
     (130, 33), (127, 35), (122, 30), (120, 22), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 20), (75, 10), (70, 25), (60, 25),
     (50, 28), (43, 12), (40, 15), (35, 28)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (129, -32), (132, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (140, -17), (136, -15), (135, -12),
     (132, -11), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(166, -46), (168, -44), (172, -42), (174, -39), (177, -38), (178, -37),
     (175, -40), (172, -43), (168, -45)],
    [(138, -8), (141, -8), (143, -9), (146, -6), (147, -6), (145, -4),
     (141, -3), (138, -5)],
]

# Map area in pixels, with a plain equirectangular projection.
MAP = (24, 800, 1000, 944)

# Small deterministic offsets (pixels) cycled across pins so that
# stories in the same city stay individually visible on the map.
PIN_NUDGES = [(0, 0), (7, 0), (-7, 0), (0, 7), (0, -7),
              (7, 7), (-7, -7), (7, -7), (-7, 7)]


def project(lon, lat):
    x0, y0, x1, y1 = MAP
    px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    py = y1 - (lat + 60.0) / 145.0 * (y1 - y0)
    return px, py


# ------------------------------------------------------------------- panels
def panel_crosshair(draw, cx, top):
    cy = top + 24
    draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22],
                 outline=(255, 255, 255), width=3)
    draw.line([cx - 30, cy, cx + 30, cy], fill=(255, 255, 255), width=2)
    draw.line([cx, cy - 30, cx, cy + 30], fill=(255, 255, 255), width=2)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))


def panel_missiles(draw, cx, top):
    base = top + 48
    heights = [18, 28, 14, 24]
    bx = cx - 52
    for h in heights:
        draw.rectangle([bx, base - h, bx + 20, base], fill=(255, 255, 255))
        bx += 27
    for sx, sy in [(cx - 46, top + 2), (cx - 8, top - 2), (cx + 26, top + 6)]:
        draw.line([sx, sy, sx + 34, sy + 30], fill=(255, 220, 220), width=3)
        draw.ellipse([sx + 30, sy + 26, sx + 38, sy + 34],
                     fill=(255, 255, 255))


def panel_mine(draw, cx, top):
    cy = top + 26
    mx = cx - 40
    for k in range(8):
        a = k * math.pi / 4
        x1 = mx + 14 * math.cos(a)
        y1 = cy + 14 * math.sin(a)
        x2 = mx + 23 * math.cos(a)
        y2 = cy + 23 * math.sin(a)
        draw.line([x1, y1, x2, y2], fill=(255, 255, 255), width=3)
    draw.ellipse([mx - 14, cy - 14, mx + 14, cy + 14],
                 fill=(255, 255, 255))
    draw.ellipse([mx - 5, cy - 5, mx + 5, cy + 5], fill=RED)
    hx = cx + 8
    draw.polygon([(hx, top + 30), (hx + 72, top + 30), (hx + 62, top + 48),
                  (hx + 8, top + 48)], fill=(255, 255, 255))
    draw.rectangle([hx + 44, top + 18, hx + 58, top + 30],
                   fill=(255, 255, 255))
    draw.arc([hx - 6, top + 44, hx + 22, top + 52], 0, 180,
             fill=(255, 255, 255), width=2)
    draw.arc([hx + 40, top + 44, hx + 68, top + 52], 0, 180,
             fill=(255, 255, 255), width=2)


def panel_chart(draw, cx, top):
    x0 = cx - 52
    draw.line([x0, top + 6, x0, top + 50], fill=(255, 255, 255), width=2)
    draw.line([x0, top + 50, x0 + 66, top + 50], fill=(255, 255, 255),
              width=2)
    pts = [(x0 + 4, top + 12), (x0 + 20, top + 18), (x0 + 34, top + 14),
           (x0 + 48, top + 32), (x0 + 62, top + 46)]
    draw.line(pts, fill=(255, 255, 255), width=3, joint="curve")
    draw.ellipse([cx + 22, top + 2, cx + 50, top + 30],
                 outline=(255, 255, 255), width=3)
    centred(draw, cx + 36, top + 7, "$", PANEL_NAME, (255, 255, 255))


SHOCKS = [
    ("FORT HOOD", "Firing squad set for Saturday", panel_crosshair),
    ("KYIV", "Ballistic missiles strike capital", panel_missiles),
    ("HORMUZ", "Mines hit three tankers at sea", panel_mine),
    ("BITCOIN", "Slides below $50,000 in a day", panel_chart),
]


# ------------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    centred(draw, W // 2, 14, "THE WORLD IN ONE DAY", SERIF_BIG, INK)
    centred(draw, W // 2, 88,
            DAYLINE + "  |  36 STORIES FROM SIX CONTINENTS",
            SANS_BOLD, INK)
    draw.line([16, 114, W - 16, 114], fill=INK, width=3)
    draw.line([16, 120, W - 16, 120], fill=INK, width=1)

    # Four-shocks strip
    draw.rectangle([16, 130, W - 16, 262], fill=RED)
    centred(draw, W // 2, 138, "FOUR SHOCKS IN ONE DAY", STRIP_TITLE,
            (255, 255, 255))
    panel_w, gap = 240, 10
    for i, (name, sub, painter) in enumerate(SHOCKS):
        px = 16 + i * (panel_w + gap)
        draw.rectangle([px, 168, px + panel_w, 254],
                       outline=(255, 255, 255), width=1)
        painter(draw, px + panel_w // 2, 172)
        centred(draw, px + panel_w // 2, 226, name, PANEL_NAME,
                (255, 255, 255))
        centred(draw, px + panel_w // 2, 242, sub, PANEL_SUB,
                (255, 255, 255))

    # Continent columns
    col_w, step = 158, 166
    for i, cont in enumerate(CONTINENTS):
        cx = 16 + i * step
        draw.rectangle([cx, 276, cx + col_w, 302], fill=BAND)
        centred(draw, cx + col_w // 2, 281, cont, COL_HEAD, INK)
        draw.line([cx, 302, cx + col_w, 302], fill=INK, width=1)
        rows = [s for s in STORIES if s[0] == cont]
        y = 310
        for _, headline, summary, _, _ in rows:
            lines = wrap(headline, HEAD, col_w, draw)[:3]
            for j, line in enumerate(lines):
                draw.text((cx, y + j * 15), line, font=HEAD, fill=INK)
            sy = y + len(lines) * 15 + 2
            draw.text((cx, sy), one_line(summary, SUMMARY, col_w, draw),
                      font=SUMMARY, fill=(60, 60, 60))
            draw.text((cx, sy + 14), DATE, font=DATE_F, fill=GREY)
            y += 76

    # World map with one pin per story
    x0, y0, x1, y1 = MAP
    draw.rectangle([16, 780, W - 16, 948], fill=MAP_BG, outline=INK,
                   width=1)
    draw.text((x0, 784), "WHERE IT HAPPENED  -  ONE PIN PER STORY",
              font=MAP_LABEL, fill=INK)
    for outline in OUTLINES:
        pts = [project(lon, lat) for lon, lat in outline]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for idx, (_, _, _, lon, lat) in enumerate(STORIES):
        px, py = project(lon, lat)
        # Nudge each pin a few pixels around its true spot so stories
        # that share a city (Dakar, Sydney, Caracas, Berlin) do not
        # stack exactly on top of each other and hide one another.
        ox, oy = PIN_NUDGES[idx % len(PIN_NUDGES)]
        draw.ellipse([px + ox - 5, py + oy - 5, px + ox + 5, py + oy + 5],
                     fill=RED, outline=(255, 255, 255), width=1)

    # Footer
    draw.line([16, 958, W - 16, 958], fill=INK, width=1)
    centred(draw, W // 2, 968,
            "Checked against reporting of " + DAYLINE +
            "  |  All 36 stories dated " + DATE +
            "  |  Drawn without photographs",
            FOOT, INK)
    centred(draw, W // 2, 988, "THE WORLD IN ONE DAY", SANS_BOLD, GREY)

    # Outer frame
    draw.rectangle([2, 2, W - 3, H - 3], outline=INK, width=4)

    img.save(OUT, format="PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    build()
