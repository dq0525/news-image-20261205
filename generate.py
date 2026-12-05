#!/usr/bin/env python3
"""Draw entry.png for the 5 December 2026 news-image bounty.

One dense broadsheet page summing up Saturday 5 December 2026: a masthead,
a schematic world map carrying eight numbered pins, one lead story with a
small jet-and-rescue-boat scene over the Strait of Hormuz, six illustrated
cards, six compact rows and a ticker of four more stories. Pillow plus the
DejaVu fonts on this machine do all the drawing; nothing here touches the
network, the clock or any random source, so two runs write identical bytes.

Run: python3 generate.py   (writes entry.png next to this file)
"""

from PIL import Image, ImageDraw, ImageFont
from math import pi, cos, sin

PAGE = 1024
PAL = {
    "paper": (247, 243, 234), "navy": (20, 33, 61), "red": (179, 38, 30),
    "gold": (201, 162, 39), "sky": (219, 231, 243), "sea": (203, 222, 238),
    "land": (122, 148, 110), "white": (255, 255, 255), "ink": (30, 30, 30),
    "grey": (110, 110, 110), "green": (46, 110, 62),
}
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def load_font(bold, size):
    path = DEJA + ("-Bold.ttf" if bold else ".ttf")
    return ImageFont.truetype(path, size)


def split_words(d, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit inside width."""
    out, current = [], ""
    for word in text.split(" "):
        trial = (current + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def draw_para(d, x, y, text, fnt, colour, width, spacing=1.25):
    """Draw wrapped text; returns the y just below the last line."""
    for line in split_words(d, text, fnt, width):
        d.text((x, y), line, font=fnt, fill=colour)
        y += int(fnt.size * spacing)
    return y


def num_disc(d, x, y, n, size=24):
    """Red disc with a white story number, top-left corner at (x, y)."""
    d.ellipse([x, y, x + size, y + size], fill=PAL["red"])
    label = str(n)
    fnt = load_font(True, size - 9)
    tw = d.textlength(label, font=fnt)
    d.text((x + (size - tw) / 2, y + 3), label, font=fnt, fill=PAL["white"])


def burst(d, cx, cy, r, colour):
    """Twelve-point starburst for an explosion glyph."""
    pts = []
    for i in range(24):
        ang = -pi / 2 + i * pi / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * cos(ang), cy + rr * sin(ang)))
    d.polygon(pts, fill=colour)


canvas = Image.new("RGB", (PAGE, PAGE), PAL["paper"])
d = ImageDraw.Draw(canvas)

# ------------------------------------------------------------------ masthead
d.rectangle([0, 0, PAGE, 104], fill=PAL["navy"])
d.text((36, 16), "THE WORLD IN ONE IMAGE", font=load_font(True, 44), fill=PAL["white"])
d.text((36, 64), "SATURDAY  5  DECEMBER  2026", font=load_font(True, 30), fill=PAL["gold"])
d.rectangle([PAGE - 218, 20, PAGE - 36, 84], outline=PAL["gold"], width=3)
d.text((PAGE - 200, 30), "WORLD", font=load_font(True, 26), fill=PAL["white"])
d.text((PAGE - 200, 58), "NEWS", font=load_font(True, 26), fill=PAL["white"])

# ------------------------------------------------------------------ map strip
MX, MY, MW, MH = 36, 116, 952, 96
d.rectangle([MX, MY, MX + MW, MY + MH], fill=PAL["sea"], outline=PAL["navy"], width=2)


def project(lon, lat):
    # Equirectangular over the strip; longitude -170..190, latitude 75..-55.
    px = MX + 8 + (lon + 170) / 360.0 * (MW - 16)
    py = MY + 6 + (75 - lat) / 130.0 * (MH - 12)
    return (px, py)


# Simplified continent outlines, written as "lon,lat" runs.
SHAPES = {
    "namerica": "-165,65 -140,70 -120,71 -100,73 -85,70 -70,60 -55,50 -65,44 -75,35 -81,25 -90,20 -97,16 -105,20 -117,30 -125,42 -130,55 -155,58",
    "samerica": "-80,10 -75,5 -60,0 -50,-5 -35,-8 -40,-20 -48,-28 -58,-38 -65,-45 -70,-52 -73,-40 -72,-20 -80,-5",
    "europe": "-10,36 -9,43 -2,48 0,51 5,53 8,57 10,59 18,56 21,55 28,59 30,60 24,65 18,70 12,71 5,60 -5,58 -10,50",
    "africa": "-17,15 -10,30 0,35 10,37 20,32 30,31 35,28 40,15 48,11 51,12 43,0 40,-10 35,-20 32,-28 25,-34 18,-35 15,-27 12,-18 9,-2 9,4 -8,5",
    "asia": "30,36 35,42 40,45 48,47 55,50 60,55 70,60 80,68 90,72 100,75 110,73 120,72 130,72 140,72 150,70 158,60 162,55 158,50 142,45 135,43 130,38 127,35 122,30 120,25 110,20 108,12 105,8 100,8 95,15 90,22 85,20 80,15 75,8 72,20 68,24 60,25 55,27 50,29 48,30 43,35 40,36 35,36",
    "oceania": "113,-22 122,-14 132,-12 142,-11 146,-19 150,-22 153,-27 150,-37 140,-38 130,-32 124,-33 115,-35",
}
for run in SHAPES.values():
    pts = []
    for pair in run.split(" "):
        lon, lat = pair.split(",")
        pts.append(project(float(lon), float(lat)))
    d.polygon(pts, fill=PAL["land"])

# Numbered pins for the first eight stories; nudged so none overlap.
PINS = [(1, 57, 26), (2, 118, 26), (3, 30, 50), (4, 68, 33),
        (5, 48, 57), (6, 40, 27), (7, 138, -4), (8, -74, 40)]
for num, lon, lat in PINS:
    cx, cy = project(lon, lat)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=PAL["red"],
              outline=PAL["white"], width=2)
    fnt = load_font(True, 13)
    tw = d.textlength(str(num), font=fnt)
    d.text((cx - tw / 2, cy - 7), str(num), font=fnt, fill=PAL["white"])
d.text((MX + 8, MY + MH - 20), "WHERE IT HAPPENED  ·  SCHEMATIC MAP",
       font=load_font(True, 13), fill=PAL["navy"])

# ------------------------------------------------------------------ lead story
LX, LY, LW, LH = 36, 224, 952, 168
d.rectangle([LX, LY, LX + LW, LY + LH], fill=PAL["white"], outline=PAL["navy"], width=2)
# Scene: an F-16 over the Strait of Hormuz, a rescue boat below on the sea.
sx, sy, sw, sh = LX + 14, LY + 14, 260, LH - 28
d.rectangle([sx, sy, sx + sw, sy + sh], fill=(238, 240, 244))          # sky
d.ellipse([sx + 8, sy + 8, sx + 38, sy + 38], fill=PAL["gold"])          # sun
d.rectangle([sx, sy + sh - 52, sx + sw, sy + sh], fill=(47, 93, 138))  # sea
for k in range(4):
    d.arc([sx + 10 + k * 62, sy + sh - 46, sx + 46 + k * 62, sy + sh - 30],
          0, 180, fill=PAL["white"], width=2)
# jet: slim fuselage, swept wings, tail fin, canopy
d.ellipse([sx + 28, sy + 44, sx + 212, sy + 68], fill=PAL["navy"])
d.polygon([(sx + 96, sy + 56), (sx + 138, sy + 22), (sx + 156, sy + 56)], fill=PAL["navy"])
d.polygon([(sx + 186, sy + 50), (sx + 212, sy + 24), (sx + 224, sy + 52)], fill=PAL["navy"])
d.polygon([(sx + 52, sy + 56), (sx + 76, sy + 78), (sx + 96, sy + 56)], fill=PAL["navy"])
d.ellipse([sx + 150, sy + 48, sx + 176, sy + 60], fill=PAL["sky"])
# rescue boat: hull, cabin, mast, wake
d.polygon([(sx + 96, sy + sh - 40), (sx + 196, sy + sh - 40),
           (sx + 184, sy + sh - 22), (sx + 108, sy + sh - 22)], fill=PAL["red"])
d.rectangle([sx + 132, sy + sh - 52, sx + 160, sy + sh - 40], fill=PAL["white"])
d.rectangle([sx + 144, sy + sh - 64, sx + 147, sy + sh - 52], fill=PAL["navy"])
for k in range(3):
    d.line([sx + 84 + k * 8, sy + sh - 18, sx + 76 + k * 8, sy + sh - 12],
           fill=PAL["white"], width=2)
d.rectangle([sx, sy + sh - 30, sx + sw, sy + sh], fill=PAL["navy"])
d.text((sx + 10, sy + sh - 26), "STRAIT OF HORMUZ", font=load_font(True, 15),
       fill=PAL["white"])
# lead text
tx = LX + 296
d.text((tx, LY + 12), "1  ·  STRAIT OF HORMUZ  ·  JET DOWN  ·  5 DEC",
       font=load_font(True, 19), fill=PAL["red"])
y = draw_para(d, tx, LY + 38, "F-16 DOWN NEAR HORMUZ", load_font(True, 40),
              PAL["navy"], LW - 310, 1.05)
draw_para(d, tx, y + 4,
          "A US F-16 crashes near the Strait of Hormuz; the pilot is rescued "
          "off Oman. Iran claims its defences shot the jet down; Washington "
          "has not confirmed it.",
          load_font(False, 20), PAL["ink"], LW - 310, 1.28)

# ------------------------------------------------------------------ glyphs
def glyph_flame(dr, x, y, s, col):
    dr.polygon([(x + s * 0.50, y + s * 0.06), (x + s * 0.78, y + s * 0.34),
                (x + s * 0.86, y + s * 0.58), (x + s * 0.72, y + s * 0.86),
                (x + s * 0.50, y + s * 0.94), (x + s * 0.28, y + s * 0.86),
                (x + s * 0.14, y + s * 0.58), (x + s * 0.22, y + s * 0.34)],
               fill=col)
    dr.polygon([(x + s * 0.50, y + s * 0.42), (x + s * 0.66, y + s * 0.58),
                (x + s * 0.62, y + s * 0.78), (x + s * 0.38, y + s * 0.78),
                (x + s * 0.34, y + s * 0.58)], fill=PAL["gold"])


def glyph_bars(dr, x, y, s, col):
    dr.rectangle([x + s * 0.12, y + s * 0.10, x + s * 0.88, y + s * 0.20], fill=col)
    dr.rectangle([x + s * 0.12, y + s * 0.80, x + s * 0.88, y + s * 0.90], fill=col)
    for kx in (0.20, 0.42, 0.64):
        dr.rectangle([x + s * kx, y + s * 0.20, x + s * (kx + 0.10),
                      y + s * 0.80], fill=col)


def glyph_atom(dr, x, y, s, col):
    cx, cy = x + s * 0.5, y + s * 0.5
    dr.ellipse([cx - s * 0.08, cy - s * 0.08, cx + s * 0.08, cy + s * 0.08],
               fill=col)
    for w, h in [(0.86, 0.34), (0.34, 0.86)]:
        dr.ellipse([cx - s * w / 2, cy - s * h / 2, cx + s * w / 2,
                    cy + s * h / 2], outline=col, width=3)


def glyph_waves(dr, x, y, s, col):
    for k in range(3):
        yy = y + s * (0.26 + k * 0.22)
        pts = []
        for i in range(17):
            px = x + s * 0.10 + i * s * 0.80 / 16
            py = yy + (s * 0.06 if i % 2 == 0 else -s * 0.06)
            pts.append((px, py))
        dr.line(pts, fill=col, width=3)


def glyph_troops(dr, x, y, s, col):
    for kx, ky in [(0.28, 0.34), (0.72, 0.34), (0.50, 0.62)]:
        dr.ellipse([x + s * (kx - 0.14), y + s * (ky - 0.14),
                    x + s * (kx + 0.14), y + s * (ky + 0.14)], fill=col)
        dr.rectangle([x + s * (kx - 0.16), y + s * ky,
                      x + s * (kx + 0.16), y + s * (ky + 0.22)], fill=col)


def glyph_blast(dr, x, y, s, col):
    burst(dr, x + s * 0.5, y + s * 0.45, s * 0.34, col)
    dr.ellipse([x + s * 0.42, y + s * 0.72, x + s * 0.58, y + s * 0.88], fill=col)


GLYPHS = {"flame": glyph_flame, "bars": glyph_bars, "atom": glyph_atom,
          "waves": glyph_waves, "troops": glyph_troops, "blast": glyph_blast}

# ------------------------------------------------------------------ six cards
CARDS = [
    dict(n=2, tag="CHINA · 5 DEC", title="Tunnel fire kills 26 in China",
         body="A truck fire in a Fujian highway tunnel kills 26 people.",
         icon="flame"),
    dict(n=3, tag="UKRAINE · 5 DEC", title="Missile hits Kyiv mall; 4 killed",
         body="A Russian missile strikes the Oasis mall; 12 are wounded.",
         icon="blast"),
    dict(n=4, tag="PAKISTAN · 5 DEC", title="Hostages seized at Pakistan mine",
         body="Separatists take about 30 hostages at the Reko Diq mine.",
         icon="bars"),
    dict(n=5, tag="RUSSIA · 5 DEC", title="Blast kills 5 at nuclear centre",
         body="An explosion at the Sarov research centre kills five people.",
         icon="atom"),
    dict(n=6, tag="GAZA · 5 DEC", title="Floods swamp Gaza tent camps",
         body="Heavy rain floods tent camps; over 2,800 shelters damaged.",
         icon="waves"),
    dict(n=7, tag="INDONESIA · 5 DEC", title="Papua unrest toll reaches 62",
         body="At least 62 die in riots in Papua, most of them civilians.",
         icon="troops"),
]
CW, CH = 309, 146
for i, c in enumerate(CARDS):
    px = 36 + (i % 3) * (CW + 12)
    py = 404 + (i // 3) * (CH + 10)
    d.rectangle([px, py, px + CW, py + CH], fill=PAL["white"],
                outline=PAL["navy"], width=2)
    num_disc(d, px + 10, py + 10, c["n"])
    d.text((px + 42, py + 12), c["tag"], font=load_font(True, 14), fill=PAL["red"])
    ax, ay, s = px + 12, py + 46, 52
    d.rectangle([ax, ay, ax + s, ay + s], fill=PAL["sky"])
    GLYPHS[c["icon"]](d, ax + 4, ay + 4, s - 8, PAL["navy"])
    tx = px + 76
    y = draw_para(d, tx, py + 42, c["title"], load_font(True, 19), PAL["navy"],
                  CW - 88, 1.1)
    draw_para(d, tx, y + 2, c["body"], load_font(False, 15), PAL["ink"],
              CW - 88, 1.18)

# ------------------------------------------------------------------ six rows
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
    px = 36 + (i % 2) * (RW + 24)
    py = 706 + (i // 2) * (RH + 8)
    d.rectangle([px, py, px + RW, py + RH], fill=PAL["white"],
                outline=PAL["navy"], width=2)
    num_disc(d, px + 10, py + 10, n, size=22)
    d.text((px + 40, py + 11), tag, font=load_font(True, 13), fill=PAL["red"])
    d.text((px + 40, py + 30), title, font=load_font(True, 18), fill=PAL["navy"])
    d.text((px + 40, py + 53), body, font=load_font(False, 14), fill=PAL["ink"])

# ------------------------------------------------------------------ ticker
d.rectangle([36, 950, 988, 1002], fill=PAL["navy"])
d.text((52, 962), "ALSO 5 DEC", font=load_font(True, 18), fill=PAL["gold"])
d.text((196, 965),
       "Missile downed over Riyadh  ·  Cuba leaflet flight  ·  World Bank minerals pact  ·  India–EU deal soon",
       font=load_font(False, 15), fill=PAL["white"])

# ------------------------------------------------------------------ footer
d.text((36, 1006), "Summarised from reports published Saturday 5 December 2026  ·  17 stories",
       font=load_font(False, 13), fill=PAL["grey"])

canvas.save("entry.png", format="PNG", optimize=True)
print("saved entry.png")
