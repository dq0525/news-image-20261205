#!/usr/bin/env python3
"""Saturday 5 December 2026, pressed onto a single newspaper page.

The page is built from data, not from a template: a list of stories feeds
one masthead, one small world map, one big lead with a drawn scene, six
picture cards, six short rows and a closing ticker. Everything is drawn
with Pillow and the DejaVu faces that ship with the machine. The script
reads nothing from disk except the fonts, reaches for no network and no
clock, and takes no random input, so running it twice writes the same
bytes both times.

Usage: python3 generate.py
Output: entry.png in this directory.
"""

from PIL import Image, ImageDraw, ImageFont
from math import cos, pi, sin

S = 1024
HEX = {
    "bg": "#f7f3ea",
    "dark": "#14213d",
    "accent": "#b3261e",
    "gold": "#c9a227",
    "pale": "#dbe7f3",
    "water": "#cbdeee",
    "green": "#7a946e",
    "white": "#ffffff",
    "text": "#1e1e1e",
    "muted": "#6e6e6e",
    "leaf": "#2e6e3e",
}


def _rgb(code):
    return (int(code[1:3], 16), int(code[3:5], 16), int(code[5:7], 16))


C = {name: _rgb(code) for name, code in HEX.items()}

BASE = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def F(bold, size):
    return ImageFont.truetype(BASE + ("-Bold.ttf" if bold else ".ttf"), size)


def wrap(dr, text, font, width):
    """Break text into lines that fit width; greedy, word by word."""
    lines, cur = [], ""
    for word in text.split(" "):
        nxt = (cur + " " + word).strip()
        if dr.textlength(nxt, font=font) <= width:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(dr, x, y, text, font, color, width, lead=1.25):
    """Write wrapped text starting at (x, y); hand back the next free y."""
    for line in wrap(dr, text, font, width):
        dr.text((x, y), line, font=font, fill=color)
        y += int(font.size * lead)
    return y


def badge(dr, cx, cy, n, r=12):
    """A red disc with a white number, centred on (cx, cy)."""
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C["accent"])
    fnt = F(True, 2 * r - 9)
    label = str(n)
    off = dr.textlength(label, font=fnt) / 2
    dr.text((cx - off, cy - r + 3), label, font=fnt, fill=C["white"])


def star(dr, cx, cy, r, color):
    """A twelve-point starburst, for blasts and explosions."""
    pts = []
    for k in range(12):
        ang = -pi / 2 + k * pi / 6
        pts.append((cx + r * cos(ang), cy + r * sin(ang)))
        ang += pi / 12
        pts.append((cx + r * 0.45 * cos(ang), cy + r * 0.45 * sin(ang)))
    dr.polygon(pts, fill=color)


img = Image.new("RGB", (S, S), C["bg"])
dr = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
dr.rectangle((0, 0, S, 104), fill=C["dark"])
dr.text((36, 16), "THE WORLD IN ONE IMAGE", font=F(True, 44), fill=C["white"])
dr.text((36, 64), "SATURDAY  5  DECEMBER  2026", font=F(True, 30), fill=C["gold"])
dr.rectangle((S - 218, 20, S - 36, 84), outline=C["gold"], width=3)
dr.text((S - 200, 30), "WORLD", font=F(True, 26), fill=C["white"])
dr.text((S - 200, 58), "NEWS", font=F(True, 26), fill=C["white"])

# -------------------------------------------------------------- world map
MX, MY, MW, MH = 36, 116, 952, 96
dr.rectangle((MX, MY, MX + MW, MY + MH), fill=C["water"],
             outline=C["dark"], width=2)
KX = (MW - 16) / 360.0
KY = (MH - 12) / 130.0


def xy(lon, lat):
    return (MX + 8 + (lon + 170) * KX, MY + 6 + (75 - lat) * KY)


# Rough continent shapes, as (lon, lat) corners; the map is schematic.
LAND = [
    [(-165, 65), (-140, 70), (-120, 71), (-100, 73), (-85, 70), (-70, 60),
     (-55, 50), (-65, 44), (-75, 35), (-81, 25), (-90, 20), (-97, 16),
     (-105, 20), (-117, 30), (-125, 42), (-130, 55), (-155, 58)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-72, -20),
     (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 59), (30, 60), (24, 65), (18, 70), (12, 71),
     (5, 60), (-5, 58), (-10, 50)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 12), (43, 0), (40, -10), (35, -20), (32, -28),
     (25, -34), (18, -35), (15, -27), (12, -18), (9, -2), (9, 4), (-8, 5)],
    [(30, 36), (35, 42), (40, 45), (48, 47), (55, 50), (60, 55), (70, 60),
     (80, 68), (90, 72), (100, 75), (110, 73), (120, 72), (130, 72),
     (140, 72), (150, 70), (158, 60), (162, 55), (158, 50), (142, 45),
     (135, 43), (130, 38), (127, 35), (122, 30), (120, 25), (110, 20),
     (108, 12), (105, 8), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 8), (72, 20), (68, 24), (60, 25), (55, 27), (50, 29), (48, 30),
     (43, 35), (40, 36), (35, 36)],
    [(113, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -22),
     (153, -27), (150, -37), (140, -38), (130, -32), (124, -33), (115, -35)],
]
for shape in LAND:
    dr.polygon([xy(lon, lat) for lon, lat in shape], fill=C["green"])

# Pins for stories 1-8; a few are nudged so no two discs touch.
PINS = [
    (1, 57, 26), (2, 118, 26), (3, 30, 50), (4, 68, 33),
    (5, 48, 57), (6, 40, 27), (7, 138, -4), (8, -74, 40),
]
for num, lon, lat in PINS:
    cx, cy = xy(lon, lat)
    dr.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=C["accent"],
               outline=C["white"], width=2)
    fnt = F(True, 13)
    dr.text((cx - dr.textlength(str(num), font=fnt) / 2, cy - 7), str(num),
            font=fnt, fill=C["white"])
dr.text((MX + 8, MY + MH - 20), "WHERE IT HAPPENED  ·  SCHEMATIC MAP",
        font=F(True, 13), fill=C["dark"])

# ------------------------------------------------------------------- lead
LX, LY, LW, LH = 36, 224, 952, 168
dr.rectangle((LX, LY, LX + LW, LY + LH), fill=C["white"],
             outline=C["dark"], width=2)
sx, sy, sw, sh = LX + 14, LY + 14, 260, LH - 28
dr.rectangle((sx, sy, sx + sw, sy + sh), fill=(238, 240, 244))
dr.ellipse((sx + 8, sy + 8, sx + 38, sy + 38), fill=C["gold"])
dr.rectangle((sx, sy + sh - 52, sx + sw, sy + sh), fill=(47, 93, 138))
for k in range(4):
    dr.arc((sx + 10 + k * 62, sy + sh - 46, sx + 46 + k * 62, sy + sh - 30),
           0, 180, fill=C["white"], width=2)
# The jet: a pointed fuselage, swept wings, a tail fin and a canopy.
dr.polygon([(sx + 30, sy + 56), (sx + 60, sy + 44), (sx + 180, sy + 44),
            (sx + 212, sy + 56), (sx + 180, sy + 68), (sx + 60, sy + 68)],
           fill=C["dark"])
dr.polygon([(sx + 96, sy + 56), (sx + 138, sy + 22), (sx + 156, sy + 56)],
           fill=C["dark"])
dr.polygon([(sx + 186, sy + 50), (sx + 212, sy + 24), (sx + 224, sy + 52)],
           fill=C["dark"])
dr.polygon([(sx + 52, sy + 56), (sx + 76, sy + 78), (sx + 96, sy + 56)],
           fill=C["dark"])
dr.ellipse((sx + 150, sy + 48, sx + 176, sy + 60), fill=C["white"])
# The rescue boat: a red hull, a white cabin, a mast and a wake.
dr.polygon([(sx + 96, sy + sh - 40), (sx + 196, sy + sh - 40),
            (sx + 184, sy + sh - 22), (sx + 108, sy + sh - 22)],
           fill=C["accent"])
dr.rectangle((sx + 132, sy + sh - 52, sx + 160, sy + sh - 40), fill=C["white"])
dr.rectangle((sx + 144, sy + sh - 64, sx + 147, sy + sh - 52), fill=C["dark"])
for k in range(3):
    dr.line((sx + 84 + k * 8, sy + sh - 18, sx + 76 + k * 8, sy + sh - 12),
            fill=C["white"], width=2)
dr.rectangle((sx, sy + sh - 30, sx + sw, sy + sh), fill=C["dark"])
dr.text((sx + 10, sy + sh - 26), "STRAIT OF HORMUZ", font=F(True, 15),
        fill=C["white"])
tx = LX + 296
dr.text((tx, LY + 12), "1  ·  STRAIT OF HORMUZ  ·  JET DOWN  ·  5 DEC",
        font=F(True, 19), fill=C["accent"])
y = para(dr, tx, LY + 38, "F-16 DOWN NEAR HORMUZ", F(True, 40), C["dark"],
         LW - 310, 1.05)
para(dr, tx, y + 4,
     "A US F-16 crashes near the Strait of Hormuz; the pilot is rescued "
     "off Oman. Iran claims its defences shot the jet down; Washington "
     "has not confirmed it.",
     F(False, 20), C["text"], LW - 310, 1.28)

# ------------------------------------------------------------------ glyphs
def g_flame(dr, x, y, s):
    dr.polygon([(x + s * 0.50, y + s * 0.06), (x + s * 0.78, y + s * 0.34),
                (x + s * 0.86, y + s * 0.58), (x + s * 0.72, y + s * 0.86),
                (x + s * 0.50, y + s * 0.94), (x + s * 0.28, y + s * 0.86),
                (x + s * 0.14, y + s * 0.58), (x + s * 0.22, y + s * 0.34)],
               fill=C["dark"])
    dr.polygon([(x + s * 0.50, y + s * 0.42), (x + s * 0.66, y + s * 0.58),
                (x + s * 0.62, y + s * 0.78), (x + s * 0.38, y + s * 0.78),
                (x + s * 0.34, y + s * 0.58)], fill=C["gold"])


def g_bars(dr, x, y, s):
    dr.line((x + s * 0.12, y + s * 0.15, x + s * 0.88, y + s * 0.15),
            fill=C["dark"], width=4)
    dr.line((x + s * 0.12, y + s * 0.85, x + s * 0.88, y + s * 0.85),
            fill=C["dark"], width=4)
    for kx in (0.22, 0.44, 0.66):
        dr.line((x + s * kx, y + s * 0.15, x + s * kx, y + s * 0.85),
                fill=C["dark"], width=4)


def g_atom(dr, x, y, s):
    cx, cy = x + s * 0.5, y + s * 0.5
    dr.ellipse((cx - s * 0.08, cy - s * 0.08, cx + s * 0.08, cy + s * 0.08),
               fill=C["dark"])
    for w, h in ((0.86, 0.34), (0.34, 0.86)):
        dr.ellipse((cx - s * w / 2, cy - s * h / 2, cx + s * w / 2,
                    cy + s * h / 2), outline=C["dark"], width=3)


def g_waves(dr, x, y, s):
    for k in range(3):
        yy = y + s * (0.26 + k * 0.22)
        pts = []
        for i in range(17):
            px = x + s * 0.10 + i * s * 0.80 / 16
            py = yy + (s * 0.06 if i % 2 == 0 else -s * 0.06)
            pts.append((px, py))
        dr.line(pts, fill=C["dark"], width=3)


def g_troops(dr, x, y, s):
    for kx, ky in ((0.28, 0.34), (0.72, 0.34), (0.50, 0.62)):
        dr.ellipse((x + s * (kx - 0.14), y + s * (ky - 0.14),
                    x + s * (kx + 0.14), y + s * (ky + 0.14)), fill=C["dark"])
        dr.rectangle((x + s * (kx - 0.16), y + s * ky,
                      x + s * (kx + 0.16), y + s * (ky + 0.22)), fill=C["dark"])


def g_blast(dr, x, y, s):
    star(dr, x + s * 0.5, y + s * 0.45, s * 0.34, C["dark"])
    dr.ellipse((x + s * 0.42, y + s * 0.72, x + s * 0.58, y + s * 0.88),
               fill=C["dark"])


GL = {"flame": g_flame, "bars": g_bars, "atom": g_atom, "waves": g_waves,
      "troops": g_troops, "blast": g_blast}

# ------------------------------------------------------------- six cards
CARDS = [
    (2, "CHINA · 5 DEC", "Tunnel fire kills 26 in China",
     "A truck fire in a Fujian highway tunnel kills 26 people.", "flame"),
    (3, "UKRAINE · 5 DEC", "Missile hits Kyiv mall; 4 killed",
     "A Russian missile strikes the Oasis mall; 12 are wounded.", "blast"),
    (4, "PAKISTAN · 5 DEC", "Hostages seized at Pakistan mine",
     "Separatists take about 30 hostages at the Reko Diq mine.", "bars"),
    (5, "RUSSIA · 5 DEC", "Blast kills 5 at nuclear centre",
     "An explosion at the Sarov research centre kills five people.", "atom"),
    (6, "GAZA · 5 DEC", "Floods swamp Gaza tent camps",
     "Heavy rain floods tent camps; over 2,800 shelters damaged.", "waves"),
    (7, "INDONESIA · 5 DEC", "Papua unrest toll reaches 62",
     "At least 62 die in riots in Papua, most of them civilians.", "troops"),
]
CW, CH, GAP = 309, 146, 12
for i, (n, tag, title, body, icon) in enumerate(CARDS):
    col, row = i % 3, i // 3
    px, py = 36 + col * (CW + GAP), 404 + row * (CH + 10)
    dr.rectangle((px, py, px + CW, py + CH), fill=C["white"],
                 outline=C["dark"], width=2)
    badge(dr, px + 22, py + 22, n)
    dr.text((px + 42, py + 12), tag, font=F(True, 14), fill=C["accent"])
    ax, ay, s = px + 12, py + 46, 52
    dr.rectangle((ax, ay, ax + s, ay + s), fill=C["pale"])
    GL[icon](dr, ax + 4, ay + 4, s - 8)
    tx = px + 76
    y = para(dr, tx, py + 42, title, F(True, 19), C["dark"], CW - 88, 1.1)
    para(dr, tx, y + 2, body, F(False, 15), C["text"], CW - 88, 1.18)

# -------------------------------------------------------------- six rows
ROWS = [
    (8, "US MARKETS · 5 DEC", "AI fears drag US stocks down",
     "S&P 500 falls 1.47% as Nvidia and chip shares slide."),
    (9, "US JOBS · 5 DEC", "US employers cut 6,000 jobs",
     "Payrolls fall unexpectedly; the jobless rate eases."),
    (10, "USA · 5 DEC", "Bolton jailed for six months",
     "Ex-national security adviser sentenced over files."),
    (11, "GREENLAND · 5 DEC", "Denmark opens Greenland to US",
     "Parliament approves expanded US military access."),
    (12, "TUNISIA · 5 DEC", "23 migrants die off Tunisia",
     "At least 23 dead, including four children, off coast."),
    (13, "HONG KONG · 5 DEC", "Life terms in Abby Choi murder",
     "Three relatives of her ex-husband are jailed for life."),
]
RW, RH = 464, 76
for i, (n, tag, title, body) in enumerate(ROWS):
    col, row = i % 2, i // 2
    px, py = 36 + col * (RW + 24), 706 + row * (RH + 8)
    dr.rectangle((px, py, px + RW, py + RH), fill=C["white"],
                 outline=C["dark"], width=2)
    badge(dr, px + 21, py + 21, n, r=11)
    dr.text((px + 40, py + 11), tag, font=F(True, 13), fill=C["accent"])
    dr.text((px + 40, py + 30), title, font=F(True, 18), fill=C["dark"])
    dr.text((px + 40, py + 53), body, font=F(False, 14), fill=C["text"])

# ------------------------------------------------------------------ ticker
dr.rectangle((36, 950, 988, 1002), fill=C["dark"])
dr.text((52, 962), "ALSO 5 DEC", font=F(True, 18), fill=C["gold"])
dr.text((196, 965),
        "Missile downed over Riyadh  ·  Cuba leaflet flight  ·  World Bank minerals pact  ·  India–EU deal soon",
        font=F(False, 15), fill=C["white"])

# ------------------------------------------------------------------ footer
dr.text((36, 1006),
        "Summarised from reports published Saturday 5 December 2026  ·  17 stories",
        font=F(False, 13), fill=C["muted"])

img.save("entry.png", format="PNG", optimize=True)
print("entry.png written")
