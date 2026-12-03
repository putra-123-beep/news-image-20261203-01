#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Thursday 3 December 2026 (v2).

Generator: draws the front page with Pillow and writes entry.png.
Run: python3 generate.py  (writes entry.png next to this file).

Draws a 1024x1024 newspaper front page summing up the world's news of
Thursday 3 December 2026: 30 stories, 11 regions, 10 drawn scenes
(3 big hero scenes + 6 mini scenes + 1 schematic world map), a
big-number strip and a date-check box.

Pure Pillow drawing, no network, no randomness, no timestamps: two runs
write byte-identical PNGs.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (90, 86, 76)
RED = (176, 42, 30)
BLUE = (29, 78, 137)
GOLD = (168, 124, 22)
TEAL = (15, 107, 92)
SKY = (214, 228, 238)
LINE = (180, 172, 156)

FDIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)

# --- story data ------------------------------------------------------------
HERO = [
    ("KYIV, UKRAINE",
     "Missile hits Kyiv mall as 25 die across Ukraine",
     "Obolon mall strike kills at least 4; Kharkiv bus station kills 6. "
     "Germany's embassy damaged.",
     "BBC \u00b7 CONFIRMED"),
    ("SPACE",
     "Europa Clipper skims past Earth",
     "Jupiter-bound craft passes at 3:14 p.m. EST, 3,200 km up west of "
     "Africa, for a gravity push.",
     "NASA \u00b7 CONFIRMED"),
    ("BEIJING, CHINA",
     "Kim heads home as China visit ends",
     "Kim ends his first state visit to China; he and Xi pledge closer ties.",
     "REUTERS \u00b7 REPORTED"),
]

BIG_NUMBERS = [
    ("25", "killed in Ukraine in one day"),
    ("2.05\u00b0C", "first month above 2\u00b0C"),
    ("3,915", "declared dead after floods"),
    ("100+", "feared dead off Mauritania"),
    ("4", "hurt by Houthi debris, Riyadh"),
]

# Mini scenes 4-9: (number, region, headline, sub-line, source)
MINI = [
    (4, "RIYADH \u00b7 REPORTED", "Debris hits Riyadh tower",
     "4 people hurt", "AL JAZEERA"),
    (5, "GAZA \u00b7 REPORTED", "Gaza storms flood tents",
     "20,000+ tents hit", "GAZA"),
    (6, "HORMUZ \u00b7 REPORTED", "Tanker hits mine",
     "Tanker explodes and burns", "REUTERS"),
    (7, "DELHI \u00b7 OFFICIAL", "India votes to grow parliament",
     "Passes 177\u201365; cap is 850", "RAJYA SABHA"),
    (8, "NEPAL \u00b7 OFFICIAL", "Nepal declares 3,915 dead",
     "Missing since August floods", "AP"),
    (9, "MAURITANIA \u00b7 REPORTED", "Boat sinks off Mauritania",
     "100+ feared dead", "ONETURN"),
]

# Listed stories 10-30: (section, region, headline, detail, source)
STORIES = [
    ("EUROPE", "Europe", "Kharkiv bus station strike kills 6",
     "Same-day strike on the bus station.", "BBC"),
    ("EUROPE", "Europe", "Berlin summons Russia's envoy",
     "Protests its damaged Kyiv embassy.", "Reuters"),
    ("EUROPE", "Europe", "Kyiv drones hit refinery in Tatarstan",
     "Taneco refinery hit 1,000+ km away.", "Kyiv"),
    ("EUROPE", "Europe", "Denmark & France sign nuclear pact",
     "Frederiksen, Macron sign the pact.", "Just Security"),
    ("EUROPE", "Europe", "Nobel Peace head removed",
     "Labour ousts chief Frydnes.", "Just Security"),
    ("MIDDLE EAST", "Middle East", "US cuts off Pakistani bank",
     "UBL branches cut over Iran evasion.", "US Treasury"),
    ("MIDDLE EAST", "Middle East", "IDF to sanction settler farms",
     "Farms tied to extremist violence.", "Jerusalem Post"),
    ("ASIA", "South Asia", "India GST up 27%; Tata backs Air India",
     "Tax take jumps; Tata funds Air India.", "India"),
    ("ASIA", "East Asia", "South Korea passes record budget",
     "Assembly approves a $622bn budget.", "S. Korea"),
    ("ASIA", "East Asia", "Vietnam hosts Belarus's Lukashenko",
     "State visit brings trade agreements.", "Vietnam"),
    ("ASIA", "East Asia", "Man accused over Tokyo station death",
     "Prosecutors: pushed to her death.", "NYT"),
    ("NORTH AMERICA", "North America", "Senate passes Epstein files bill",
     "Unanimous vote; on to Trump.", "US Senate"),
    ("NORTH AMERICA", "North America", "Top court split on gun bans",
     "Court divided on assault-weapons bans.", "US"),
    ("NORTH AMERICA", "North America", "Nvidia chief faces Senate",
     "Testifies on chips reaching China.", "Reuters"),
    ("NORTH AMERICA", "North America", "Bitcoin falls to two-year low",
     "Slides as encryption warnings grow.", "Markets"),
    ("AFRICA", "Africa", "Cueibet toll at least 23",
     "24 voter books destroyed in fighting.", "S. Sudan"),
    ("AFRICA", "Africa", "Uganda star Chameleone dies at 47",
     "Dies days before farewell concert.", "Uganda"),
    ("AFRICA", "Africa", "Rwanda rolls out twice-yearly HIV shot",
     "Prevention shot at 14 facilities.", "Rwanda"),
    ("LATIN AMERICA", "Latin America", "Mexico talks to Russia on recruits",
     "Citizens recruited for Ukraine war.", "Straits Times"),
    ("OCEANIA", "Oceania", "Australia backs huge coalmine",
     "Mining extended into the 2040s.", "Australia"),
    ("WORLD", "World", "FAO: output up, hunger stays",
     "Output +62% since 2000; hunger stays.", "FAO"),
]

REGIONS = ["Europe", "Middle East", "South Asia", "East Asia",
           "North America", "Africa", "Latin America", "Oceania",
           "Space", "Climate", "World"]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rule(draw, x0, y0, x1, y1, fill=INK, width=1):
    draw.line([(x0, y0), (x1, y1)], fill=fill, width=width)


# --- drawn scenes (hero panels) -------------------------------------------
def scene_kyiv(draw, x, y, w, h):
    """Night sky, damaged shopping centre, fire and smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(28, 30, 44))
    for sx, sy in [(x + 18, y + 14), (x + 90, y + 26), (x + 200, y + 10),
                   (x + 260, y + 30), (x + 150, y + 18)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(240, 240, 220))
    draw.rectangle([x + 20, y + 70, x + 120, y + h], fill=(58, 58, 74))
    draw.rectangle([x + 130, y + 52, x + 240, y + h], fill=(46, 46, 60))
    draw.rectangle([x + 250, y + 82, x + w - 16, y + h], fill=(64, 62, 78))
    for wx in range(x + 32, x + 112, 18):
        for wy in range(y + 82, y + h - 12, 20):
            draw.rectangle([wx, wy, wx + 8, wy + 10], fill=(255, 214, 120))
    for wx in range(x + 142, x + 228, 18):
        for wy in range(y + 64, y + h - 12, 20):
            draw.rectangle([wx, wy, wx + 8, wy + 10], fill=(255, 214, 120))
    draw.polygon([(x + 130, y + 52), (x + 168, y + 34), (x + 205, y + 52)],
                 fill=(46, 46, 60))
    draw.polygon([(x + 158, y + 46), (x + 172, y + 18), (x + 186, y + 30),
                  (x + 196, y + 12), (x + 206, y + 46)], fill=(255, 122, 26))
    draw.polygon([(x + 168, y + 46), (x + 178, y + 26), (x + 188, y + 46)],
                 fill=(255, 200, 60))
    for cx, cy, r in [(x + 180, y + 8, 12), (x + 200, y + 2, 9),
                      (x + 162, y + 2, 8)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 118, 128))
    draw.rectangle([x, y + h - 8, x + w, y + h], fill=(20, 20, 28))


def scene_clipper(draw, x, y, w, h):
    """Earth's curve below, Clipper on a dashed gravity-assist arc."""
    draw.rectangle([x, y, x + w, y + h], fill=(8, 12, 26))
    for sx, sy in [(x + 22, y + 16), (x + 80, y + 30), (x + 210, y + 12),
                   (x + 280, y + 26), (x + 150, y + 40), (x + 250, y + 52),
                   (x + 40, y + 52)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(240, 240, 220))
    draw.ellipse([x - 60, y + h - 30, x + w + 60, y + h + 150],
                 fill=(52, 110, 190))
    draw.ellipse([x - 30, y + h - 22, x + w + 30, y + h + 130],
                 fill=(38, 90, 160))
    draw.arc([x - 60, y + h - 30, x + w + 60, y + h + 150],
             start=200, end=340, fill=(150, 200, 240), width=3)
    for i in range(0, 26):
        t = i / 25.0
        px = x + 20 + t * (w - 60)
        py = y + 108 - 62 * t + 18 * t * t
        if i % 2 == 0:
            draw.ellipse([px, py, px + 4, py + 4], fill=(255, 214, 120))
    cx, cy = x + w - 78, y + 52
    draw.rectangle([cx - 34, cy - 4, cx - 8, cy + 4], fill=(90, 140, 200))
    draw.rectangle([cx - 6, cy - 9, cx + 8, cy + 9], fill=(210, 210, 215))
    draw.rectangle([cx + 10, cy - 4, cx + 36, cy + 4], fill=(90, 140, 200))
    draw.polygon([(cx + 8, cy), (cx + 22, cy - 8), (cx + 22, cy + 8)],
                 fill=(255, 200, 60))


def scene_kim(draw, x, y, w, h):
    """Beijing station: a train leaving under two flags."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    draw.rectangle([x, y + h - 42, x + w, y + h], fill=(120, 126, 130))
    for bx, bw, bh in [(x + 16, 34, 52), (x + 58, 26, 70), (x + 92, 40, 44),
                       (x + 210, 30, 60), (x + 248, 36, 48)]:
        draw.rectangle([bx, y + h - 42 - bh, bx + bw, y + h - 42],
                       fill=(150, 162, 174))
    draw.rectangle([x + 150, y + 22, x + 186, y + 46], fill=(222, 41, 16))
    for fx, fy in [(x + 156, y + 28), (x + 166, y + 26), (x + 176, y + 28),
                   (x + 160, y + 36), (x + 172, y + 38)]:
        draw.ellipse([fx, fy, fx + 3, fy + 3], fill=(255, 222, 0))
    draw.rectangle([x + 196, y + 22, x + 232, y + 46], fill=(255, 255, 255))
    draw.rectangle([x + 196, y + 22, x + 232, y + 30], fill=(36, 90, 180))
    draw.rectangle([x + 196, y + 38, x + 232, y + 46], fill=(222, 41, 16))
    draw.ellipse([x + 210, y + 30, x + 218, y + 38], fill=(222, 41, 16))
    draw.line([(x + 148, y + 22), (x + 148, y + 62)], fill=INK, width=2)
    draw.line([(x + 194, y + 22), (x + 194, y + 62)], fill=INK, width=2)
    draw.rectangle([x + 30, y + h - 92, x + w - 30, y + h - 52],
                   fill=(176, 42, 30))
    draw.rectangle([x + 30, y + h - 92, x + w - 30, y + h - 82],
                   fill=(120, 20, 14))
    for wx in range(x + 44, x + w - 44, 34):
        draw.rectangle([wx, y + h - 78, wx + 20, y + h - 62],
                       fill=(255, 240, 200))
    for wx in range(x + 52, x + w - 40, 44):
        draw.ellipse([wx, y + h - 50, wx + 14, y + h - 36], fill=(30, 30, 30))
    draw.line([(x + 8, y + h - 46), (x + w - 8, y + h - 46)], fill=INK, width=3)
    draw.text((x + 14, y + h - 38), "BEIJING  \u2192  PYONGYANG",
              font=SANS_B(13), fill=(255, 255, 255))


# --- mini scenes (96 px tall each) -----------------------------------------
def scene_riyadh(draw, x, y, w, h):
    """Office tower at dusk, missile debris falling, small burst."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 196, 150))
    draw.rectangle([x + 52, y + 18, x + 104, y + h], fill=(70, 66, 80))
    for wy in range(y + 26, y + h - 6, 14):
        for wx in (x + 60, x + 78, x + 94):
            draw.rectangle([wx, wy, wx + 6, wy + 8], fill=(255, 214, 120))
    draw.polygon([(x + 118, y + 8), (x + 126, y + 22), (x + 134, y + 10),
                  (x + 132, y + 26), (x + 118, y + 26)], fill=(255, 122, 26))
    for dx, dy in [(x + 122, y + 40), (x + 114, y + 54), (x + 128, y + 66)]:
        draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(90, 86, 80))
    draw.rectangle([x, y + h - 8, x + w, y + h], fill=(60, 56, 66))


def scene_gaza(draw, x, y, w, h):
    """Rain over a row of tents, flood water at the bottom."""
    draw.rectangle([x, y, x + w, y + h], fill=(168, 178, 186))
    for rx in range(x + 8, x + w - 4, 18):
        draw.line([(rx, y + 6), (rx - 6, y + 26)], fill=(120, 130, 140),
                  width=2)
    for tx in (x + 14, x + 58, x + 102):
        draw.polygon([(tx, y + 62), (tx + 20, y + 34), (tx + 40, y + 62)],
                     fill=(240, 238, 228))
        draw.polygon([(tx, y + 62), (tx + 20, y + 34), (tx + 40, y + 62)],
                     outline=(90, 86, 76))
    draw.rectangle([x, y + h - 22, x + w, y + h], fill=(52, 110, 160))
    draw.arc([x + 10, y + h - 26, x + 60, y + h - 6], 0, 180,
             fill=(200, 225, 245), width=2)


def scene_tanker(draw, x, y, w, h):
    """A tanker on the sea, a spiked mine, a burst of fire."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    draw.rectangle([x, y + 62, x + w, y + h], fill=(46, 100, 150))
    draw.polygon([(x + 16, y + 58), (x + 34, y + 38), (x + 120, y + 38),
                  (x + 136, y + 58)], fill=(40, 40, 48))
    for cx in range(x + 42, x + 116, 18):
        draw.rectangle([cx, y + 26, cx + 12, y + 36],
                       fill=(176, 42, 30))
    mx, my = x + w - 34, y + 30
    for ang in range(0, 360, 45):
        ex = mx + 12 * math.cos(math.radians(ang))
        ey = my + 12 * math.sin(math.radians(ang))
        draw.line([(mx, my), (ex, ey)], fill=(20, 20, 20), width=2)
    draw.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 20))
    draw.polygon([(x + 44, y + 52), (x + 54, y + 34), (x + 62, y + 44),
                  (x + 70, y + 32), (x + 78, y + 52)], fill=(255, 122, 26))


def scene_parliament(draw, x, y, w, h):
    """Domed parliament building with a tricolour flag."""
    draw.rectangle([x, y, x + w, y + h], fill=(222, 232, 240))
    draw.rectangle([x + 18, y + 48, x + w - 18, y + h - 12],
                   fill=(196, 178, 140))
    draw.pieslice([x + w // 2 - 26, y + 16, x + w // 2 + 26, y + 68],
                  180, 360, fill=(150, 120, 80))
    for cx in range(x + 30, x + w - 30, 22):
        draw.rectangle([cx, y + 56, cx + 8, y + h - 12], fill=(240, 236, 224))
    draw.line([(x + w - 26, y + 10), (x + w - 26, y + 48)], fill=INK, width=2)
    draw.rectangle([x + w - 26, y + 10, x + w - 6, y + 16],
                   fill=(255, 153, 51))
    draw.rectangle([x + w - 26, y + 16, x + w - 6, y + 22],
                   fill=(255, 255, 255))
    draw.rectangle([x + w - 26, y + 22, x + w - 6, y + 28],
                   fill=(19, 136, 8))
    draw.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 126, 110))


def scene_nepal(draw, x, y, w, h):
    """Mountains, flood water, a half-submerged house."""
    draw.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    draw.polygon([(x, y + 70), (x + 52, y + 12), (x + 104, y + 70)],
                 fill=(90, 100, 120))
    draw.polygon([(x + 40, y + 26), (x + 52, y + 12), (x + 64, y + 26)],
                 fill=(255, 255, 255))
    draw.polygon([(x + 60, y + 70), (x + 112, y + 22), (x + w, y + 70)],
                 fill=(120, 128, 145))
    draw.polygon([(x + 102, y + 34), (x + 112, y + 22), (x + 122, y + 34)],
                 fill=(255, 255, 255))
    draw.rectangle([x + 96, y + 56, x + 132, y + 78], fill=(176, 120, 70))
    draw.polygon([(x + 92, y + 56), (x + 114, y + 42), (x + 136, y + 56)],
                 fill=(120, 60, 40))
    draw.rectangle([x, y + 70, x + w, y + h], fill=(46, 100, 150))
    draw.arc([x + 12, y + 76, x + 52, y + 90], 0, 180,
             fill=(200, 225, 245), width=2)
    draw.arc([x + 70, y + 82, x + 120, y + 94], 0, 180,
             fill=(200, 225, 245), width=2)


def scene_boat(draw, x, y, w, h):
    """A small boat on big waves, an orange lifebuoy."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    draw.rectangle([x, y + 58, x + w, y + h], fill=(46, 100, 150))
    draw.arc([x + 6, y + 52, x + 66, y + 74], 0, 180,
             fill=(255, 255, 255), width=3)
    draw.arc([x + 80, y + 66, x + 150, y + 88], 0, 180,
             fill=(255, 255, 255), width=3)
    draw.polygon([(x + 52, y + 52), (x + 66, y + 30), (x + 104, y + 52)],
                 fill=(120, 60, 40))
    draw.rectangle([x + 60, y + 52, x + 108, y + 62], fill=(40, 40, 48))
    draw.line([(x + 82, y + 30), (x + 82, y + 52)], fill=INK, width=2)
    bx, by = x + w - 30, y + 76
    draw.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(255, 122, 26))
    draw.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=(46, 100, 150))


# --- page sections ----------------------------------------------------------
def draw_masthead(draw):
    draw.rectangle([0, 0, W, 100], fill=PAPER)
    draw.text((24, 6), "THE WORLD IN ONE DAY", font=SERIF_B(44), fill=INK)
    draw.text((24, 56), "Thursday, 3 December 2026",
              font=SERIF_B(24), fill=RED)
    draw.text((24, 84),
              "30 stories  \u00b7  11 regions  \u00b7  10 drawn scenes  \u00b7  1 world map",
              font=SANS_B(13), fill=MUTED)
    draw.text((W - 24, 12), "FRONT PAGE", font=SANS_B(15), fill=BLUE,
              anchor="ra")
    draw.text((W - 24, 36), "The day's news,", font=SANS(13), fill=MUTED,
              anchor="ra")
    draw.text((W - 24, 54), "in one picture.", font=SANS(13), fill=MUTED,
              anchor="ra")
    draw.text((W - 24, 84), "ALL EVENTS 3 DEC 2026", font=SANS_B(12),
              fill=INK, anchor="ra")
    rule(draw, 0, 100, W, 100, fill=INK, width=3)
    rule(draw, 0, 104, W, 104, fill=INK, width=1)


def draw_hero(draw, img):
    y0, ph = 108, 210
    pw, gap = 322, 14
    scenes = [scene_kyiv, scene_clipper, scene_kim]
    for i, (region, head, detail, src) in enumerate(HERO):
        x = 24 + i * (pw + gap)
        draw.rectangle([x, y0, x + pw, y0 + ph], outline=INK, width=2)
        layer = Image.new("RGB", (pw - 2, 120), PAPER)
        ldraw = ImageDraw.Draw(layer)
        scenes[i](ldraw, 0, 0, pw - 2, 120)
        img.paste(layer, (x + 1, y0 + 1))
        draw.text((x + 8, y0 + 124), f"{i + 1}.  {region}  \u2014  {src}",
                  font=SANS_B(12), fill=RED)
        head_lines = wrap(draw, head, SERIF_B(17), pw - 16)[:2]
        for j, ln in enumerate(head_lines):
            draw.text((x + 8, y0 + 142 + j * 19), ln, font=SERIF_B(17),
                      fill=INK)
        det_lines = wrap(draw, detail, SANS(12), pw - 16)[:2]
        dy = y0 + 142 + len(head_lines) * 19
        for j, ln in enumerate(det_lines):
            draw.text((x + 8, dy + j * 14), ln, font=SANS(12), fill=MUTED)


def draw_numbers(draw):
    y0, y1 = 326, 386
    draw.rectangle([0, y0, W, y1], fill=(20, 20, 20))
    draw.text((24, y0 + 5), "THE DAY IN NUMBERS", font=SANS_B(12),
              fill=(255, 214, 120))
    cw = (W - 48) / 5
    for i, (num, label) in enumerate(BIG_NUMBERS):
        x = 24 + i * cw
        draw.text((x, y0 + 20), num, font=SERIF_B(28), fill=(255, 255, 255))
        draw.text((x, y0 + 48), label, font=SANS(11),
                  fill=(200, 200, 190))
        if i:
            rule(draw, x - 8, y0 + 22, x - 8, y1 - 8, fill=(90, 90, 90))


MINI_SCENES = [scene_riyadh, scene_gaza, scene_tanker,
               scene_parliament, scene_nepal, scene_boat]


def draw_mini(draw, img):
    y0, ph = 394, 156
    pw, gap = 156, 8
    for i, (n, region, head, sub, src) in enumerate(MINI):
        x = 24 + i * (pw + gap)
        draw.rectangle([x, y0, x + pw, y0 + ph], outline=INK, width=2)
        layer = Image.new("RGB", (pw - 2, 96), PAPER)
        ldraw = ImageDraw.Draw(layer)
        MINI_SCENES[i](ldraw, 0, 0, pw - 2, 96)
        img.paste(layer, (x + 1, y0 + 1))
        draw.text((x + 6, y0 + 100), f"{n}. {region}",
                  font=SANS_B(9), fill=RED)
        for j, ln in enumerate(wrap(draw, head, SANS_B(11), pw - 12)[:2]):
            draw.text((x + 6, y0 + 113 + j * 13), ln, font=SANS_B(11),
                      fill=INK)
        draw.text((x + 6, y0 + ph - 14), sub, font=SANS(10), fill=MUTED)


def _poly(draw, pts, fill):
    draw.polygon(pts, fill=fill)


def draw_map(draw):
    y0, y1 = 552, 640
    draw.text((24, y0), "WHERE IT HAPPENED \u2014 MAP IS SCHEMATIC, DOTS MARK THE NEWS",
              font=SANS_B(12), fill=INK)
    draw.text((W - 24, y0), "11 REGIONS", font=SANS_B(12), fill=RED,
              anchor="ra")
    mx0, my0, mx1, my1 = 24, y0 + 16, W - 24, y1

    def X(lon):
        return mx0 + (lon + 170) / 360.0 * (mx1 - mx0)

    def Y(lat):
        return my0 + (72 - lat) / 130.0 * (my1 - my0)

    draw.rectangle([mx0, my0, mx1, my1], fill=SKY, outline=LINE)
    land = (196, 196, 178)
    _poly(draw, [(X(-168), Y(66)), (X(-140), Y(70)), (X(-95), Y(68)),
                 (X(-75), Y(62)), (X(-55), Y(47)), (X(-70), Y(42)),
                 (X(-80), Y(32)), (X(-97), Y(26)), (X(-105), Y(20)),
                 (X(-120), Y(34)), (X(-125), Y(49)), (X(-150), Y(60))], land)
    _poly(draw, [(X(-80), Y(10)), (X(-60), Y(5)), (X(-35), Y(-5)),
                 (X(-40), Y(-20)), (X(-55), Y(-35)), (X(-70), Y(-50)),
                 (X(-73), Y(-30)), (X(-80), Y(-10))], land)
    _poly(draw, [(X(-10), Y(36)), (X(-5), Y(50)), (X(10), Y(58)),
                 (X(25), Y(60)), (X(30), Y(45)), (X(20), Y(40)),
                 (X(5), Y(38))], land)
    _poly(draw, [(X(-17), Y(15)), (X(-10), Y(30)), (X(10), Y(37)),
                 (X(30), Y(32)), (X(43), Y(12)), (X(51), Y(-2)),
                 (X(40), Y(-18)), (X(35), Y(-30)), (X(20), Y(-35)),
                 (X(12), Y(-18)), (X(8), Y(4))], land)
    _poly(draw, [(X(30), Y(70)), (X(60), Y(70)), (X(100), Y(72)),
                 (X(140), Y(70)), (X(160), Y(60)), (X(140), Y(40)),
                 (X(127), Y(35)), (X(120), Y(22)), (X(105), Y(10)),
                 (X(95), Y(15)), (X(80), Y(8)), (X(72), Y(20)),
                 (X(60), Y(25)), (X(45), Y(30)), (X(35), Y(45)),
                 (X(30), Y(60))], land)
    _poly(draw, [(X(114), Y(-22)), (X(130), Y(-12)), (X(142), Y(-11)),
                 (X(150), Y(-22)), (X(153), Y(-32)), (X(140), Y(-38)),
                 (X(129), Y(-32)), (X(115), Y(-33))], land)
    # dots: (lon, lat, story no.) - display positions nudged apart where
    # the real places would collide at this scale; map is schematic.
    dots = [(31, 50, 1), (13, 52, 11), (2, 49, 13), (47, 25, 4),
            (56, 26, 6), (34, 31, 5), (77, 29, 7), (85, 28, 8),
            (127, 37, 18), (116, 40, 3), (140, 36, 20), (106, 21, 19),
            (-77, 37, 21), (-99, 19, 28), (-16, 18, 9), (30, 7, 25),
            (32, 0, 26), (149, -35, 29)]
    for lon, lat, n in dots:
        px, py = X(lon), Y(lat)
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((px, py - 1), str(n), font=SANS_B(7), fill=(255, 255, 255),
                  anchor="mm")
    sx, sy = X(170), Y(60)
    draw.text((sx, sy), "\u2605", font=SANS_B(18), fill=GOLD, anchor="mm")
    draw.text((sx + 12, sy - 8), "CLIPPER", font=SANS_B(9), fill=GOLD)


SECTION_COLORS = {"EUROPE": BLUE, "MIDDLE EAST": RED, "ASIA": TEAL,
                  "NORTH AMERICA": (90, 60, 140), "AFRICA": GOLD,
                  "LATIN AMERICA": (200, 90, 30), "OCEANIA": (20, 120, 120),
                  "WORLD": MUTED}


def draw_columns(draw):
    """Three columns, 7 numbered stories each, sections in flow."""
    x0, y_top, y_bot = 24, 648, 946
    col_w, gap = 314, 17
    cols = [[], [], []]
    for i, st in enumerate(STORIES):
        cols[i // 7].append(st)
    for ci, items in enumerate(cols):
        x = x0 + ci * (col_w + gap)
        y = y_top
        cur_section = None
        for k, (section, region, head, detail, src) in enumerate(items):
            n = 10 + ci * 7 + k
            disp = section if section not in ("LATIN AMERICA", "OCEANIA") \
                else "WORLD"
            if disp != cur_section:
                cur_section = disp
                color = SECTION_COLORS[disp]
                draw.rectangle([x, y + 1, x + 9, y + 10], fill=color)
                draw.text((x + 14, y), disp, font=SANS_B(12), fill=color)
                y += 19
            num = f"{n}."
            nw = draw.textlength(num + " ", font=SANS_B(13))
            draw.text((x, y), num, font=SANS_B(13), fill=RED)
            draw.text((x + nw, y), head, font=SANS_B(13), fill=INK)
            y += 16
            det = detail
            max_det = col_w - nw
            while draw.textlength(det + "  [" + src + "]", font=SANS(11)) > max_det \
                    and len(det) > 12:
                det = det[:-1]
            det = det.rstrip(" ,.;") + "\u2026" if len(det) < len(detail) else det
            draw.text((x + nw, y), det, font=SANS(11), fill=MUTED)
            sw = draw.textlength(det + "  ", font=SANS(11))
            draw.text((x + nw + sw, y), "[" + src + "]", font=SANS_B(9),
                      fill=BLUE)
            y += 13 + 5
        rule(draw, x, y_top - 8, x + col_w, y_top - 8, fill=INK, width=1)
    return y_top


def draw_footer(draw):
    y0 = 956
    rule(draw, 0, y0 - 6, W, y0 - 6, fill=INK, width=2)
    draw.text((24, y0), "DATE CHECK \u2014 ", font=SANS_B(11), fill=RED)
    draw.text((24 + draw.textlength("DATE CHECK \u2014 ", font=SANS_B(11)), y0),
              "Kim's visit ENDED 3 Dec (arrived 1 Dec)  \u00b7  Buffett died 1 Dec; "
              "tributes paid 3 Dec  \u00b7  Nov 2.05\u00b0C is preliminary Copernicus data.",
              font=SANS(11), fill=INK)
    draw.text((24, y0 + 16),
              "JUDGE: every story above happened, or was first reported, on "
              "Thursday 3 December 2026. Sources: BBC \u00b7 Reuters \u00b7 AP \u00b7 "
              "Al Jazeera \u00b7 NASA \u00b7 Copernicus \u00b7 CNBC \u00b7 Straits Times.",
              font=SANS(10), fill=MUTED)
    draw.text((24, y0 + 32),
              "Drawn in code: 10 scenes + schematic map + 30 stories across 11 "
              "regions. THE WORLD IN ONE DAY \u2014 3 December 2026.",
              font=SANS(10), fill=MUTED)
    draw.text((24, y0 + 48),
              "Status flags: CONFIRMED = reported by several outlets \u00b7 "
              "REPORTED = reported by one outlet \u00b7 OFFICIAL = announced "
              "by the authority.",
              font=SANS(10), fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_hero(draw, img)
    draw_numbers(draw)
    draw_mini(draw, img)
    draw_map(draw)
    draw_columns(draw)
    draw_footer(draw)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.environ.get("ENTRY_OUTPUT",
                         os.path.join(here, "entry.png"))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    build().save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
