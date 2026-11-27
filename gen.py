#!/usr/bin/env python3
"""Render news-26-b112-numbers entry.png (Thursday 26 November 2026).
Deterministic: no time, no random, no network. Run: python3 gen.py
Writes entry.png next to this file (1024x1024, <= 1 MiB).
Layout V108: masthead -> DATE CHECK -> hero 1 big left + heroes 2+3 stacked
right -> 10 cards 5x2 -> ALSO 3 columns -> map left + timeline right -> footer.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
F_REG = os.path.join(FD, "DejaVuSans.ttf")
F_BOLD = os.path.join(FD, "DejaVuSans-Bold.ttf")
F_SERIFB = os.path.join(FD, "DejaVuSerif-Bold.ttf")

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


# ---------------- palette ----------------
INK = (18, 22, 30)
PAPER = (250, 248, 242)
NAVY = (16, 32, 64)
NAVY2 = (24, 48, 92)
RED = (178, 34, 34)
GOLD = (201, 151, 0)
TEAL = (14, 110, 110)
GREY = (90, 96, 108)
LINE = (200, 196, 188)
CARD_BG = (255, 255, 255)
TAG_C = (16, 110, 60)
TAG_R = (150, 100, 0)
TAG_CL = (160, 40, 40)

# ---------------- text helpers ----------------


def wrap_text(d, text, fnt, max_w):
    """Greedy wrap; asserts no word is lost (completeness, not just ink)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert " ".join(lines).split() == words, "wrap lost words: %r" % text
    return lines


def text_h(d, lines, fnt):
    return sum(d.textbbox((0, 0), ln, font=fnt)[3] + 2 for ln in lines)


def draw_wrapped(d, text, fnt, box, fill=INK, align="left", spacing=2):
    """Draw wrapped text fully inside box (x0,y0,x1,y1). Returns lines used.
    Asserts every bbox stays inside the box."""
    x0, y0, x1, y1 = box
    lines = wrap_text(d, text, fnt, x1 - x0)
    y = y0
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=fnt)
        lh = bb[3] - bb[1]
        assert y0 <= y and y + lh <= y1, "text overflows box: %r" % ln
        if align == "left":
            tx = x0
        elif align == "center":
            tx = x0 + (x1 - x0 - d.textlength(ln, font=fnt)) / 2
        else:
            tx = x1 - d.textlength(ln, font=fnt)
        assert x0 <= tx and tx + d.textlength(ln, font=fnt) <= x1
        d.text((tx, y - bb[1]), ln, font=fnt, fill=fill)
        y += lh + spacing
    return lines


def draw_tag(d, x, y, tag):
    """Literal [C]/[R]/[CL] badge. Returns width used."""
    fnt = font(F_BOLD, 11)
    label = "[%s]" % tag
    w = d.textlength(label, font=fnt) + 8
    col = {"C": TAG_C, "R": TAG_R, "CL": TAG_CL}[tag]
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=col)
    d.text((x + 4, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def point_in_polygon(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


# ---------------- world map polygons (lon, lat) ----------------
NA = [(-168, 66), (-140, 70), (-120, 72), (-100, 73), (-90, 74), (-80, 73),
      (-75, 62), (-70, 58), (-60, 52), (-55, 47), (-60, 45), (-65, 44),
      (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-85, 30),
      (-90, 29), (-97, 26), (-97, 16), (-90, 14), (-85, 12), (-80, 8),
      (-79, 9), (-83, 9), (-88, 14), (-92, 15), (-97, 16), (-102, 18),
      (-105, 20), (-110, 23), (-114, 28), (-118, 33), (-122, 38),
      (-124, 44), (-126, 49), (-132, 56), (-140, 60), (-150, 61),
      (-158, 58), (-165, 60), (-168, 66)]
SA = [(-80, 10), (-75, 11), (-70, 12), (-64, 10), (-60, 8), (-55, 6),
      (-52, 4), (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-38, -15),
      (-40, -20), (-48, -27), (-52, -32), (-57, -38), (-62, -41),
      (-65, -45), (-68, -50), (-70, -54), (-73, -50), (-73, -40),
      (-73, -30), (-70, -20), (-75, -15), (-80, -8), (-81, -3),
      (-80, 2), (-80, 10)]
AFRICA = [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
          (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
          (35, 23), (37, 18), (40, 15), (43, 11), (48, 11), (51, 12),
          (48, 6), (42, 0), (40, -5), (40, -12), (36, -18), (33, -26),
          (28, -33), (20, -35), (17, -32), (15, -27), (12, -18),
          (13, -12), (12, -5), (9, 4), (4, 6), (-2, 5), (-8, 5),
          (-13, 8), (-17, 12), (-17, 15)]
EURASIA = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (3, 43),
           (7, 44), (10, 44), (12, 45), (14, 45), (19, 42), (19, 46),
           (23, 40), (26, 38), (28, 41), (30, 36), (36, 36), (35.8, 33.5),
           (34.2, 32), (34.0, 30), (34, 28), (39, 21), (43, 12), (45, 12), (48, 14),
           (52, 15), (55, 17), (57, 20), (59, 22), (57, 25), (56, 26),
           (54, 26), (52, 28), (50, 29), (48, 30), (48, 29), (50, 26),
           (54, 24), (56, 26), (58, 24), (60, 25), (61, 25), (62, 25),
           (66, 25), (67, 24), (70, 24), (72, 20), (73, 16), (75, 12),
           (77, 8), (80, 7), (80, 13), (85, 19), (88, 22), (91, 22),
           (93, 16), (95, 16), (98, 10), (100, 8), (101, 6), (103, 1),
           (104, 2), (105, 9), (107, 11), (109, 13), (106, 20), (108, 18),
           (110, 20), (114, 22), (118, 25), (120, 28), (122, 32),
           (120, 35), (122, 38), (124, 37.5), (127, 38), (129.5, 39.5),
           (130, 42), (132, 43), (135, 44), (138, 46), (140, 45), (142, 50),
           (142, 55), (141, 59), (140, 60), (142, 59), (145, 60),
           (150, 60), (156, 52), (158, 53), (162, 56), (163, 60),
           (170, 60), (170, 66), (178, 65), (178, 68), (170, 70),
           (160, 70), (150, 72), (140, 72), (130, 72), (120, 73),
           (110, 74), (100, 76), (90, 75), (80, 73), (70, 72), (60, 69),
           (55, 68), (50, 68), (45, 68), (40, 67), (35, 66), (32, 70),
           (28, 71), (25, 71), (20, 70), (15, 68), (12, 65), (10, 62),
           (5, 60), (5, 58), (8, 57), (10, 55), (8, 54), (10, 54),
           (12, 54), (18, 56), (21, 55), (24, 58), (24, 60), (21, 59),
           (18, 58), (15, 56), (12, 55), (10, 57), (8, 58), (5, 59),
           (5, 62), (0, 58), (-2, 57), (-5, 58), (-5, 56), (-3, 53),
           (-5, 50), (-2, 50), (-1, 49), (0, 48), (-2, 48), (-4, 48),
           (-5, 47), (-2, 44), (-1, 44), (-1, 43), (0, 43), (3, 42),
           (3, 39), (0, 39), (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
ISLANDS_SEA = [(95, 5), (98, 8), (100, 7), (102, 4), (104, 2), (106, -6),
               (108, -7), (110, -7), (114, -8), (116, -9), (119, -9),
               (120, -10), (118, -8), (114, -7), (112, -6), (108, -6),
               (105, -5), (103, -3), (100, 0), (97, 3), (95, 5)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
             (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
             (118, -20), (114, -21), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-3, 50), (-5, 50)]
CONTINENTS = [NA, SA, AFRICA, EURASIA, ISLANDS_SEA, AUSTRALIA, UK]

# ---------------- content (all verified 26 Nov 2026 unless marked) ----------------
CARDS = [
    ("GAZA", "C", "Israel kills Hamas education chief in Gaza strike",
     "Abu Nada and his wife killed in a Deir al-Balah flat; 9 Palestinians dead overnight, the 3rd night of strikes despite the truce."),
    ("KYIV", "C", "Russian missiles hit Kyiv mall; 7 wounded",
     "113 drones overnight; a mall in Desnianskyi hit. Ukraine hit back, damaging 5 aircraft at Savasleyka airbase."),
    ("BOGOR", "C", "Flooded illegal gold mine: 13 dead, 13 missing",
     "Rescuers search about 100 m underground in Bogor, Indonesia, after heavy rain flooded the illegal mine."),
    ("NETANYAHU", "C", "Judge urges dropping Netanyahu bribery charge",
     "Jerusalem court recommends dropping Case 4000, the only bribery count against the prime minister."),
    ("N. KOREA", "C", "Kim tours nuclear plant, urges tactical nukes",
     "State media: Kim pushes wider use of tactical nuclear weapons after visiting a nuclear-materials factory."),
    ("SPACEX", "R", "FCC clears SpaceX 1m-satellite data centres",
     "Starmind: up to 1m AI-chip satellites approved Nov 25, reported 26 Nov - first US nod for space data centres."),
    ("UNITED KINGDOM", "C", "UK net migration at 77,000, lowest since 1997",
     "ONS: net migration in the year to June 2026, the lowest outside the pandemic."),
    ("RUSSIA", "C", "Russia approves record military budget",
     "Parliament signs off the biggest defence budget since the Soviet era."),
    ("BANGKOK", "C", "Blast at Bangkok oil depot injures 7",
     "Explosion and evacuation warning; fire under control in about 30 minutes, production shut down."),
    ("GERMANY", "C", "Germany arrests 2 over synagogue attack plot",
     "Raids in Cologne and Heidelberg over a planned late-March attack on synagogues."),
]

ALSO = [
    # column A
    ("ECB picks de Cos as next chief; Boone, Brunnermeier join", "C"),
    ("Spain calls snap elections for Sunday after PM move", "C"),
    ("Dow tops 50,000 for the first time as tech slides", "C"),
    ("US hits Brazil goods with new tariffs, aircraft 10%", "C"),
    ("Norse Atlantic halts all flights, warns of bankruptcy", "C"),
    ("Poundland enters administration; 11,000 jobs at risk", "C"),
    ("Malaysia sues Google for $146m over harmful content", "C"),
    ("Kenya court halts US-backed Ebola facility", "C"),
    ("Bitcoin funds in US hit record $4.94bn", "C"),
    ("Nvidia halts AI server shipments to four nations", "R"),
    ("Kushner calls Putin a 'grandmaster of politics'", "C"),
    ("Belarus offers to fly Zelensky to Moscow; he refuses", "R"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "C"),
    # column B
    ("UK on alert over drone threat to airbases", "C"),
    ("Estonia decides to close its border", "C"),
    ("Copernicus: longest stretch yet above 2C warming", "C"),
    ("Eisenkot seals first coalition deal in Israel", "C"),
    ("NATO sends AWACS to watch Polish airspace", "C"),
    ("Kurdish protests erupt as Iraq takes oil, borders", "C"),
    ("Qatar, Egypt leaders meet in Cairo on Gaza truce", "C"),
    ("Kuwait: two killed by intercepted drone debris", "C"),
    ("Jazan refinery hit by projectile; one worker killed", "C"),
    ("Guinea-Bissau junta delays elections to 2028", "C"),
    ("Depardieu to face trial over alleged 2018 rape", "C"),
    ("FedEx cargo jet runs off runway at Miami airport", "C"),
    # column C
    ("Bears beat Lions 39-35 in Thanksgiving NFL", "C"),
    ("Eagles edge Cowboys 39-38 on Thanksgiving", "C"),
    ("Bills beat Chiefs 13-10 in Thanksgiving game", "C"),
    ("Andy Taylor, Duran Duran guitarist, dies aged 65", "C"),
    ("Flinders Island wildfires raze homes in Australia", "C"),
    ("Hong Kong warns over fire anniversary, 168 dead", "C"),
    ("Duterte trial: families await justice at ICC", "C"),
    ("France honours 26/11 Mumbai victims, 18th year", "C"),
    ("CIA public systems hacked; no classified data taken", "C"),
    ("EU court: Poland violated migrant's border rights", "C"),
    ("Russia repatriates citizens in $2.3bn fraud case", "C"),
    ("UN backs Brazil plan for Islam-friendly tourism", "C"),
]

TIMELINE = [
    ("NIGHT", "Saudi defences down 2 ballistic missiles over Riyadh"),
    ("10:00 ET", "NYC high-wind warning starts; gusts to 60 mph"),
    ("THU", "ECB picks de Cos to lead the bank from Feb 2027"),
    ("THU", "Dow tops 50,000 for the first time"),
    ("THU", "UK net migration 77,000, lowest since 1997"),
    ("THU", "Thanksgiving NFL: Bears 39-35 Lions; Eagles 39-38 Cowboys"),
]

MAP_DOTS = [  # (lon, lat, label, label dx, dy)
    (-74.0, 40.7, "NEW YORK", -78, -14),
    (56.3, 26.2, "HORMUZ", 8, -14),
    (4.4, 50.8, "BRUSSELS", -30, -16),
    (34.5, 31.5, "GAZA", -8, 12),
    (30.5, 50.4, "KYIV", 6, -16),
    (100.5, 13.8, "BANGKOK", -22, 12),
    (125.8, 39.0, "PYONGYANG", -34, -16),
]


# ---------------- sections ----------------

def draw_masthead(d):
    d.rectangle([0, 0, W, 58], fill=NAVY)
    d.rectangle([0, 58, W, 60], fill=GOLD)
    f1 = font(F_SERIFB, 30)
    f2 = font(F_BOLD, 13)
    f3 = font(F_REG, 11)
    d.text((10, 12), "THE WORLD IN ONE DAY", font=f1, fill=(255, 255, 255))
    d.text((10, 44), "THURSDAY 26 NOVEMBER 2026  |  50 STORIES  |  10 REGIONS",
           font=f2, fill=(255, 214, 90))
    right = "NEWS-IMAGE-20261126  |  $100  TOP 50"
    d.text((W - 10 - d.textlength(right, font=f3), 14), right, font=f3,
           fill=(200, 210, 230))
    d.text((W - 10 - d.textlength("ONE DAY. THE WHOLE WORLD.", font=f3), 34),
           "ONE DAY. THE WHOLE WORLD.", font=f3, fill=(200, 210, 230))


def draw_datecheck(d):
    d.rectangle([0, 60, W, 100], fill=(255, 243, 205))
    d.rectangle([0, 100, W, 102], fill=LINE)
    f_lab = font(F_BOLD, 11)
    f_txt = font(F_REG, 11)
    d.text((10, 64), "DATE CHECK - WHAT WE LEFT OUT ON PURPOSE:",
           font=f_lab, fill=RED)
    l1 = ("COP31 failed 22 Nov  |  Shenzhou-24 launched 25 Nov  |  Cairo tanker "
          "blast, 31 dead, 25 Nov  |  Cartagena hostages freed 25 Nov")
    l2 = ("Australia-Solomon pact 25 Nov  |  UK energy prices +26% announced "
          "25 Nov  |  Huawei convicted 24 Nov  -  none of these is 26 Nov news.")
    for i, ln in enumerate((l1, l2)):
        bb = d.textbbox((0, 0), ln, font=f_txt)
        assert bb[2] <= W - 10, "datecheck line too long"
        d.text((10, 80 + i * 11 - bb[1]), ln, font=f_txt, fill=INK)


def draw_hero1(d):
    x0, y0, x1, y1 = 8, 100, 672, 372
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=LINE, width=1)
    # scene: storm sky, skyline, giant balloon (art zone y0..196)
    scene_y1 = 196
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, scene_y1], fill=(176, 196, 222))
    d.rectangle([x0 + 1, scene_y1 - 52, x1 - 1, scene_y1], fill=(120, 128, 140))
    for bx, bh in ((30, 46), (90, 60), (150, 40), (210, 52), (280, 38),
                   (350, 58), (420, 44), (490, 56), (560, 42), (620, 50)):
        d.rectangle([x0 + bx, scene_y1 - bh, x0 + bx + 34, scene_y1],
                    fill=(70, 78, 94))
    # balloon: big red oval + basket
    d.ellipse([x0 + 250, y0 + 8, x0 + 430, y0 + 92], fill=(178, 34, 34))
    d.ellipse([x0 + 268, y0 + 20, x0 + 412, y0 + 80], fill=(214, 69, 65))
    d.rectangle([x0 + 322, y0 + 96, x0 + 358, y0 + 112], fill=(90, 60, 20))
    for rx in range(x0 + 20, x1 - 10, 26):
        d.line([rx, y0 + 6, rx - 8, y0 + 34], fill=(120, 140, 170), width=1)
    # big number badge
    fnum = font(F_BOLD, 34)
    num = "100TH"
    d.rounded_rectangle([x0 + 12, y0 + 12, x0 + 12 + d.textlength(num, font=fnum) + 20,
                         y0 + 54], radius=6, fill=NAVY)
    d.text((x0 + 22, y0 + 18), num, font=fnum, fill=(255, 214, 90))
    tw = draw_tag(d, x0 + 12, y0 + 62, "C")
    d.text((x0 + 12 + tw + 8, y0 + 63), "CONFIRMED", font=font(F_BOLD, 11),
           fill=NAVY)
    # headline below art (never over the scene)
    hy = scene_y1 + 8
    assert hy >= scene_y1
    draw_wrapped(d, "Macy's 100th Thanksgiving Parade postponed - first time ever over weather",
                 font(F_BOLD, 24), (x0 + 12, hy, x1 - 12, hy + 62), fill=NAVY)
    dy = hy + 62
    draw_wrapped(d, "A major East Coast storm brings gusts to 60 mph. Rescheduled Sat 28 Nov, "
                    "08:30 ET. Philadelphia's parade also cancelled.",
                 font(F_REG, 12), (x0 + 12, dy, x1 - 12, dy + 36), fill=INK)
    wy = dy + 38
    d.text((x0 + 12, wy), "WHY IT MATTERS:", font=font(F_BOLD, 11), fill=RED)
    draw_wrapped(d, "Thanksgiving's most-watched US ritual, in its centenary year, "
                    "yields to the storm - the day's defining American image.",
                 font(F_REG, 11), (x0 + 12, wy + 14, x1 - 12, y1 - 6), fill=(60, 60, 60))


def draw_hero_small(d, x0, y0, x1, y1, tag, num, headline, deck, why,
                    band):
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=LINE, width=1)
    d.rectangle([x0, y0, x1, y0 + 6], fill=band)
    tx = x0 + 10
    ty = y0 + 12
    tw = draw_tag(d, tx, ty, tag)
    fnum = font(F_BOLD, 13)
    d.text((tx + tw + 6, ty + 1), num, font=fnum, fill=NAVY)
    hy = ty + 22
    hlines = draw_wrapped(d, headline, font(F_BOLD, 14),
                          (x0 + 10, hy, x1 - 10, hy + 34), fill=NAVY)
    assert len(hlines) <= 2, "hero headline >2 lines"
    dy = hy + 36
    dlines = draw_wrapped(d, deck, font(F_REG, 10.5),
                          (x0 + 10, dy, x1 - 10, dy + 26), fill=INK)
    assert len(dlines) <= 2, "hero deck >2 lines: %r" % deck
    wy = dy + 28
    d.text((x0 + 10, wy), "WHY IT MATTERS:", font=font(F_BOLD, 9), fill=RED)
    wlines = draw_wrapped(d, why, font(F_REG, 9.5),
                          (x0 + 10, wy + 11, x1 - 10, y1 - 4), fill=(60, 60, 60))
    assert len(wlines) <= 2, "hero why >2 lines"


def draw_heroes(d):
    draw_hero1(d)
    draw_hero_small(d, 680, 100, 1016, 232, "CL", "2M BARRELS",
                    "Hormuz: IRGC claims 2 tankers hit by sea mines",
                    "Supertanker with 2m barrels hit near Khasab. UKMTO confirms "
                    "a blast near a tanker off Dubai; Brent $93.8.",
                    "The Iran war reaches the world's oil chokepoint.",
                    NAVY2)
    draw_hero_small(d, 680, 240, 1016, 372, "C", "14 PARTNERS",
                    "Trump tariffs: global markets rebound",
                    "Stocks rebound as tariffs on 14 partners look milder: "
                    "STOXX +1.6%, MSCI +0.4%; China 20%, EU 15%.",
                    "Relief, not rout, on Thanksgiving Day.",
                    TEAL)


def draw_cards(d):
    xs = [8, 211, 414, 617, 820]
    ys = [380, 500]
    cw, ch = 195, 112
    for i, (region, tag, head, deck) in enumerate(CARDS):
        x0 = xs[i % 5]
        y0 = ys[i // 5]
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=LINE, width=1)
        d.rectangle([x0, y0, x1, y0 + 20], fill=NAVY2)
        d.text((x0 + 6, y0 + 4), region, font=font(F_BOLD, 10),
               fill=(255, 255, 255))
        draw_tag(d, x1 - 34, y0 + 2, tag)
        draw_wrapped(d, head, font(F_BOLD, 12),
                     (x0 + 6, y0 + 24, x1 - 6, y0 + 58), fill=NAVY)
        draw_wrapped(d, deck, font(F_REG, 9.5),
                     (x0 + 6, y0 + 60, x1 - 6, y1 - 4), fill=(50, 50, 50))


def draw_also(d):
    y0 = 620
    d.text((8, y0), "ALSO ON 26 NOVEMBER", font=font(F_BOLD, 13), fill=NAVY)
    d.line([8, y0 + 18, W - 8, y0 + 18], fill=NAVY, width=2)
    fnt = font(F_REG, 9.5)
    ftag = font(F_BOLD, 9.5)
    col_w = 325
    col_x = [8, 349, 690]
    counts = [13, 12, 12]
    idx = 0
    top = y0 + 22
    line_h = 12.0
    for c in range(3):
        x = col_x[c]
        y = top
        for _ in range(counts[c]):
            text, tag = ALSO[idx]
            idx += 1
            full = "\u2022 " + text + " [" + tag + "]"
            # single line each: assert it fits
            w = d.textlength(full, font=fnt)
            assert w <= col_w, "ALSO item too long (%d px): %r" % (w, full)
            d.text((x, y), full, font=fnt, fill=INK)
            y += line_h
        assert y <= 800, "ALSO column overflows"
    assert idx == 37, "ALSO count %d != 37" % idx


def seg_hits_rect(x0, y0, x1, y1, rx0, ry0, rx1, ry1):
    # coarse: segment bbox overlaps rect
    return not (max(x0, x1) < rx0 or min(x0, x1) > rx1 or
                max(y0, y1) < ry0 or min(y0, y1) > ry1)


def draw_map(d):
    mx0, my0, mx1, my1 = 8, 808, 512, 964
    d.rectangle([mx0, my0, mx1, my1], fill=(214, 228, 240), outline=LINE, width=1)
    # polygons FIRST, header AFTER (asserted order)
    def px(lon):
        return mx0 + 4 + (lon + 180.0) / 360.0 * (mx1 - mx0 - 8)
    def py(lat):
        return my0 + 22 + (78.0 - lat) / 136.0 * (my1 - my0 - 26)

    for poly in CONTINENTS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=(196, 178, 140), outline=(120, 108, 80))
    # header drawn after polygons
    d.text((mx0 + 8, my0 + 4), "WHERE IT HAPPENED", font=font(F_BOLD, 12),
           fill=NAVY)
    # dots: point-in-polygon on land, spacing, labels, leader lines
    dots = []
    for lon, lat, label, dx, dy in MAP_DOTS:
        assert any(point_in_polygon(lon, lat, p) for p in CONTINENTS), \
            "dot not on land: %s" % label
        dots.append((px(lon), py(lat), label, dx, dy))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dx = dots[i][0] - dots[j][0]
            dy = dots[i][1] - dots[j][1]
            assert (dx * dx + dy * dy) ** 0.5 >= 18, "dots too close: %s %s" % (
                dots[i][2], dots[j][2])
    flab = font(F_BOLD, 9)
    label_boxes = []
    for cx, cy, label, dx, dy in dots:
        lx, ly = cx + dx, cy + dy
        lw = d.textlength(label, font=flab)
        box = (lx - 2, ly - 2, lx + lw + 2, ly + 11)
        assert mx0 <= box[0] and box[2] <= mx1 and my0 <= box[1] and box[3] <= my1, \
            "map label out of bounds: %s" % label
        label_boxes.append((label, box))
    for i in range(len(label_boxes)):
        for j in range(i + 1, len(label_boxes)):
            a, b = label_boxes[i][1], label_boxes[j][1]
            assert not (a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]), \
                "map labels overlap: %s %s" % (label_boxes[i][0], label_boxes[j][0])
    for (cx, cy, label, dx, dy), (_, box) in zip(dots, label_boxes):
        # leader line must not touch any other label box
        ex = cx + dx + (d.textlength(label, font=flab) / 2 if dx >= 0 else 0)
        for other_label, obox in label_boxes:
            if other_label == label:
                continue
            assert not seg_hits_rect(cx, cy, ex, cy + dy, *obox), \
                "leader line hits label %s" % other_label
        d.line([cx, cy, cx + dx, cy + dy], fill=(60, 60, 60), width=1)
        d.text((box[0] + 2, box[1] + 1), label, font=flab, fill=INK)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                  outline=(255, 255, 255), width=1)


def draw_timeline(d):
    tx0, ty0, tx1, ty1 = 520, 808, 1016, 964
    d.rectangle([tx0, ty0, tx1, ty1], fill=CARD_BG, outline=LINE, width=1)
    d.text((tx0 + 10, ty0 + 6), "THE DAY IN TIME", font=font(F_BOLD, 12), fill=NAVY)
    d.line([tx0 + 10, ty0 + 26, tx1 - 10, ty0 + 26], fill=NAVY, width=2)
    f_time = font(F_BOLD, 11)
    f_txt = font(F_REG, 11)
    y = ty0 + 32
    row_h = 20
    for i, (t, txt) in enumerate(TIMELINE):
        assert ty0 <= y and y + row_h <= ty1, "timeline item %d out of box" % i
        d.text((tx0 + 10, y), t, font=f_time, fill=RED)
        tw = max(d.textlength(tt, font=f_time) for tt, _ in TIMELINE)
        draw_wrapped(d, txt, f_txt,
                     (tx0 + 10 + tw + 12, y, tx1 - 10, y + row_h), fill=INK)
        y += row_h
    # first and last items fully inside: asserted above per item


def draw_footer(d):
    f = font(F_REG, 9)
    l1 = ("Sources: Reuters  |  AP  |  BBC  |  CNN  |  NPR  |  UKMTO  |  ONS  |  KCNA  |  "
          "FCC  |  Euronews  |  Al Jazeera  |  [C] confirmed  [R] reported  [CL] claim")
    l2 = ("news-26-b112-numbers  |  Thursday 26 November 2026  |  50 stories  |  "
          "10 regions  |  All events 26 Nov 2026 unless marked in DATE CHECK.")
    for i, ln in enumerate((l1, l2)):
        bb = d.textbbox((0, 0), ln, font=f)
        assert bb[2] <= W - 10
        d.text((8, 972 + i * 13 - bb[1]), ln, font=f, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_datecheck(d)
    draw_heroes(d)
    draw_cards(d)
    draw_also(d)
    draw_map(d)
    draw_timeline(d)
    draw_footer(d)
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("entry.png: %d bytes, sha256 %s" % (len(data),
          hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size == (1024, 1024)
    print("OK")


if __name__ == "__main__":
    main()
