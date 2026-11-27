#!/usr/bin/env python3
"""Draw 'THE WORLD IN ONE DAY' - a one-page broadsheet summing up the world
news of Friday 27 November 2026. Pure Pillow vector drawing, deterministic:
same input always yields the same PNG bytes (no timestamps, no randomness).

Layout (1024x1024): masthead, lead story with two drawn scenes (burning
tanker in the Strait of Hormuz / drone over a Kuwait air base), Ukraine and
EU boxes, a world map with numbered location markers, a 4x4 grid of story
cells, a UTC timeline strip, an 'Also Today' strip and a sources footer.
37 distinct stories, all first reported on Friday 27 November 2026
(Reuters, AP, BBC, AFP and others).
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (248, 243, 230)
INK = (17, 17, 17)
RED = (158, 22, 22)
NAVY = (24, 48, 84)
RULE = (90, 80, 64)
MUTED = (96, 88, 74)
SEA = (198, 220, 230)
LAND = (216, 205, 172)
LAND_EDGE = (120, 108, 82)
BOX = (255, 252, 244)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, width):
    """Wrap text to pixel width, returning a list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=None):
    """Draw wrapped paragraph; return y just below the last line."""
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, width=1, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- map data
# Rough continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44),
     (-75, 38), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-94, 17),
     (-86, 13), (-83, 9), (-79, 9), (-92, 15), (-105, 20), (-110, 24),
     (-117, 33), (-125, 40), (-124, 48), (-135, 58), (-155, 60), (-165, 60)],
    [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-66, -55),
     (-68, -50), (-65, -45), (-62, -40), (-58, -34), (-52, -32), (-48, -28),
     (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
     (-50, 0), (-55, 5), (-60, 8), (-70, 11), (-77, 8)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22),
     (39, 18), (43, 12), (48, 11), (51, 10), (46, 5), (41, 0), (40, -5),
     (39, -12), (36, -18), (33, -26), (28, -33), (20, -35), (17, -32),
     (15, -27), (13, -18), (12, -10), (13, -5), (9, 0), (9, 4), (4, 6),
     (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50),
     (0, 51), (3, 53), (8, 57), (10, 59), (5, 60), (5, 62), (12, 64),
     (18, 69), (25, 71), (32, 70), (40, 68), (50, 69), (60, 69), (70, 72),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 70), (170, 67), (178, 65), (170, 60),
     (162, 56), (158, 52), (150, 60), (142, 55), (140, 50), (135, 44),
     (130, 42), (127, 40), (122, 38), (120, 34), (122, 30), (120, 25),
     (110, 20), (108, 12), (105, 9), (103, 2), (100, 6), (98, 10),
     (95, 16), (92, 21), (89, 22), (86, 20), (80, 16), (76, 10), (75, 8),
     (72, 20), (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 30),
     (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 40), (23, 36),
     (20, 40), (18, 40), (15, 44), (12, 44), (8, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-9, 37)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 42), (143, 44), (145, 44), (142, 42), (140, 38), (138, 35),
     (133, 34), (130, 33)],
]

# (number, lon, lat, label, label dx, label dy) - label offsets in px.
MARKERS = [
    (1, 48, 29, "KUWAIT", -16, 12), (2, 56.5, 26.5, "HORMUZ", 8, 12),
    (3, 34.5, 31.5, "GAZA", -40, -22), (4, 30.5, 50.5, "KYIV", 10, -22),
    (5, 24, 57, "LATVIA", -60, -14), (6, 127, 37.5, "SEOUL", -18, 10),
    (7, -74, 40.7, "NEW YORK", -26, 10), (8, 15.3, -4.3, "CONGO", -18, 10),
    (9, 100.5, 13.7, "BANGKOK", -20, 10), (10, 31.2, 30, "CAIRO", -44, 12),
]

# (kicker, headline, short summary <= ~72 chars) - 16 grid cells.
GRID = [
    ("GAZA", "Israeli strikes kill 9 in Gaza",
     "Dead include a Hamas deputy minister; Hamas weighs a response."),
    ("GULF WAR", "Houthis hit Saudi ports, Riyadh",
     "Coalition hits a missile site after an Aramco refinery attack."),
    ("EUROPE", "Drone briefly enters Latvian airspace",
     "NATO member reports the incursion; Russia says 40+ drones downed."),
    ("ASIA", "Myanmar rejects parts of ICJ ruling",
     "Junta refuses 'inappropriate' measures after genocide finding."),
    ("AFRICA", "UN: famine risk rising in 16 hotspots",
     "Sudan, South Sudan, Somalia, N. Nigeria and Yemen worst hit."),
    ("HEALTH", "Congo Ebola passes 12,000 cases",
     "5,904 dead as fighting forces some aid responders to evacuate."),
    ("MARKETS", "China stocks jump on Beijing vow",
     "Shanghai +3%, STAR 50 +12% as cabinet pledges market support."),
    ("CHINA", "Beijing tests boat-bridge landings",
     "Civilian vessels linked into a floating bridge off Taiwan."),
    ("TRADE", "CPTPP opens talks with 3 nations",
     "UAE, Indonesia and the Philippines to start accession talks."),
    ("TRADE", "Partners reject new US tariff case",
     "Tariffs target 14 economies, about half of world output."),
    ("TECH", "Nvidia curbs chip flows to China",
     "Suppliers warned over Chinese clients; SE Asia shipments halted."),
    ("ASIA", "Brands shift $254m from Bangladesh",
     "Zara, H&M move orders to India as unrest costs $400m+."),
    ("INDONESIA", "Nickel tycoon accused of treason",
     "Arif Kurniawan may have fled to China, an official says."),
    ("KOREA", "Seoul sends home 6 North Koreans",
     "Rescued fishermen repatriated by sea; a seventh chose to stay."),
    ("TURKEY", "Erdogan ratifies Mecca defence pact",
     "Turkey approves the joint deal with Pakistan and Saudi Arabia."),
    ("OCEANIA", "NZ coalition one seat short",
     "National-led bloc holds 65 of 130 seats, needs a centrist ally."),
]

TIMELINE = [
    ("00:30", "AFP takes its platform offline after a cyberattack"),
    ("02:50", "Gaza strikes reported: 9 killed, officials say"),
    ("04:44", "South Korea repatriates six rescued North Koreans"),
    ("09:25", "CPTPP agrees accession talks with 3 nations"),
    ("10:17", "Myanmar rejects parts of the ICJ ruling"),
    ("12:31", "Asian shares steady after a bruising month"),
]

ALSO = [
    "13 Niger soldiers killed in an attack near the Mali border",
    "Thanksgiving storms cut power to about a million in the US",
    "NFL: three last-second Thanksgiving wins - Bills, Bears, Eagles",
    "UK calls up 100,000 veterans over military readiness",
    "Driver held over the Cairo tanker fire that killed 31",
    "Tanker sinks off Ibiza, one dead; Spain acts on pollution",
    "Bangkok refinery blast injures seven, four critically",
    "Argentina bars the central bank from printing money for the state",
    "Depardieu to stand trial on a rape charge, lawyer says",
    "Trump calls pre-election GDP figures 'fake', demands inquiry",
    "Guinea-Bissau vote postponed to November 2028",
    "Hasina sets 16 December return to Bangladesh",
]


def draw_lead_scenes(draw, x, y, w, h):
    """Two drawn scenes side by side: burning tanker / drone over air base."""
    mid = x + w // 2
    # --- left: tanker burning in the Strait of Hormuz (dusk sky, sea)
    for i in range(h):
        t = i / h
        r = int(238 + (246 - 238) * t)
        g = int(204 + (176 - 204) * t)
        b = int(158 + (118 - 158) * t)
        draw.line([(x, y + i), (mid - 4, y + i)], fill=(r, g, b))
    sea_y = y + int(h * 0.66)
    draw.rectangle([x, sea_y, mid - 4, y + h], fill=(38, 72, 96))
    for k in range(4):  # wave strokes
        wy = sea_y + 6 + k * 6
        draw.arc([x + 10 + k * 60, wy, x + 46 + k * 60, wy + 7], 0, 180,
                 fill=(120, 160, 185))
    # tanker hull and deck
    hx0, hx1 = x + 16, mid - 28
    draw.polygon([(hx0, sea_y - 6), (hx1, sea_y - 6), (hx1 - 12, sea_y + 14),
                  (hx0 + 8, sea_y + 14)], fill=(24, 24, 28))
    draw.rectangle([hx0 + 24, sea_y - 22, hx0 + 56, sea_y - 6], fill=(52, 52, 58))
    draw.rectangle([hx0 + 116, sea_y - 18, hx0 + 132, sea_y - 6],
                   fill=(158, 22, 22))  # funnel
    draw.rectangle([hx0 + 146, sea_y - 12, hx0 + 200, sea_y - 6],
                   fill=(70, 70, 78))
    # flames hugging the deck
    for fx, fh, fw in [(hx0 + 62, 26, 22), (hx0 + 92, 34, 26),
                       (hx0 + 138, 22, 20), (hx0 + 168, 28, 22)]:
        draw.polygon([(fx, sea_y - 6), (fx + fw // 2, sea_y - 6 - fh),
                      (fx + fw, sea_y - 6)], fill=(232, 122, 26))
        draw.polygon([(fx + 5, sea_y - 6), (fx + fw // 2, sea_y - 6 - fh + 10),
                      (fx + fw - 5, sea_y - 6)], fill=(246, 196, 60))
    for sx, sy, sr in [(hx0 + 80, sea_y - 40, 9), (hx0 + 110, sea_y - 50, 11),
                       (hx0 + 150, sea_y - 42, 8), (hx0 + 180, sea_y - 52, 10)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(96, 96, 96))
    draw.text((x + 8, y + h - 16), "STRAIT OF HORMUZ: TANKERS HIT BY MINES",
              font=SANS_B(9), fill=(255, 255, 255))
    # --- right: drone over a Kuwait air base (night sky, runway lights)
    for i in range(h):
        t = i / h
        draw.line([(mid + 4, y + i), (x + w, y + i)],
                  fill=(int(30 + 40 * t), int(42 + 46 * t), int(74 + 40 * t)))
    for sx, sy in [(mid + 40, y + 12), (mid + 120, y + 22), (mid + 210, y + 9),
                   (mid + 260, y + 26), (mid + 80, y + 34)]:
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # runway and hangars
    draw.polygon([(mid + 20, y + h - 16), (x + w - 14, y + h - 16),
                  (x + w - 58, y + h - 40), (mid + 68, y + h - 40)],
                 fill=(52, 56, 62))
    for k in range(6):
        lx = mid + 40 + k * 40
        draw.ellipse([lx, y + h - 26, lx + 5, y + h - 21], fill=(246, 196, 60))
    draw.rectangle([mid + 30, y + h - 60, mid + 108, y + h - 40],
                   fill=(70, 74, 82))
    draw.rectangle([mid + 128, y + h - 54, mid + 196, y + h - 40],
                   fill=(70, 74, 82))
    # quadcopter drone with red warning light
    dx, dy = mid + 190, y + 30
    draw.ellipse([dx - 26, dy - 4, dx + 26, dy + 4], fill=(200, 200, 205))
    draw.ellipse([dx - 7, dy - 6, dx + 7, dy + 6], fill=(40, 40, 44))
    draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(232, 60, 40))
    for px in (dx - 26, dx + 26):
        draw.ellipse([px - 9, dy - 8, px + 9, dy + 2], fill=(160, 160, 165))
    draw.line([(dx - 26, dy), (dx - 7, dy)], fill=(120, 120, 125), width=2)
    draw.line([(dx + 7, dy), (dx + 26, dy)], fill=(120, 120, 125), width=2)
    draw.text((mid + 12, y + h - 16), "KUWAIT: DRONE ATTACK KILLS TWO ITALIANS",
              font=SANS_B(9), fill=(255, 255, 255))
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)


def draw_map(draw, x0, y0, x1, y1):
    """Simplified world map with numbered location markers."""
    draw.rectangle([x0, y0, x1, y1], fill=SEA, outline=INK, width=1)

    def px(lon, lat):
        return (x0 + (lon + 180) / 360 * (x1 - x0),
                y0 + (75 - lat) / 135 * (y1 - y0))

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon in range(-150, 180, 30):
        gx = x0 + (lon + 180) / 360 * (x1 - x0)
        draw.line([(gx, y0), (gx, y1)], fill=(178, 198, 210), width=1)
    for lat in (60, 30, 0, -30):
        gy = y0 + (75 - lat) / 135 * (y1 - y0)
        draw.line([(x0, gy), (x1, gy)], fill=(178, 198, 210), width=1)
    # Two passes: dots first (largest numbers underneath so close pairs like
    # Gaza/Cairo both stay visible), then numbers and labels on top.
    for num, lon, lat, label, ldx, ldy in sorted(MARKERS, key=lambda m: -m[0]):
        mx, my = px(lon, lat)
        rx = 10 if num >= 10 else 7
        draw.ellipse([mx - rx, my - 7, mx + rx, my + 7], fill=RED,
                     outline=(255, 255, 255), width=2)
    for num, lon, lat, label, ldx, ldy in MARKERS:
        mx, my = px(lon, lat)
        tw = draw.textlength(str(num), font=SANS_B(9))
        draw.text((mx - tw / 2, my - 6), str(num), font=SANS_B(9),
                  fill=(255, 255, 255))
        lx, ly = mx + ldx, my + ldy
        draw.line([(mx, my), (lx + 8, ly + 4)], fill=NAVY, width=1)
        draw.text((lx, ly), label, font=SANS_B(8), fill=NAVY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, W - 7, H - 7], outline=INK, width=2)
    d.rectangle([11, 11, W - 12, H - 12], outline=RULE, width=1)

    # ---------------- masthead ----------------
    title = "THE WORLD IN ONE DAY"
    tf = SERIF_B(47)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 20), title, font=tf, fill=INK)
    rule(d, 24, 76, W - 24, 2, INK)
    date = "FRIDAY 27 NOVEMBER 2026"
    df = SERIF_B(25)
    dw = d.textlength(date, font=df)
    d.text(((W - dw) / 2, 82), date, font=df, fill=RED)
    left = "ALL THE NEWS OF THE DAY"
    right = "37 STORIES  •  11 REGIONS"
    sf = SANS_B(11)
    d.text((24, 86), left, font=sf, fill=MUTED)
    rw = d.textlength(right, font=sf)
    d.text((W - 24 - rw, 86), right, font=sf, fill=MUTED)
    rule(d, 24, 114, W - 24, 3, INK)

    # ---------------- lead story ----------------
    lx, ly, lw = 24, 124, 636
    d.text((lx, ly), "THE GULF  —  LEAD STORY", font=SANS_B(13), fill=RED)
    y = para(d, lx, ly + 19,
             "Drone attack in Kuwait kills two Italians as the Gulf war widens",
             SERIF_B(26), lw, leading=30)
    y = para(d, lx, y + 3,
             "Italy blames drones of Iranian origin for the strike on a Kuwaiti "
             "air-defence site; Tehran denies any role. Iran says mines hit "
             "tankers and an LNG carrier in the Strait of Hormuz.",
             SANS(12.5), lw, leading=16)
    draw_lead_scenes(d, lx, y + 6, lw, 92)

    # ---------------- right column: Ukraine + EU ----------------
    rx, rw2 = 676, 324
    d.rectangle([rx, 124, rx + rw2, 232], fill=BOX, outline=INK, width=1)
    d.text((rx + 10, 130), "UKRAINE", font=SANS_B(12), fill=RED)
    yy = para(d, rx + 10, 147,
              "Zelenskyy warns of a new Russian mass strike",
              SERIF_B(15), rw2 - 20, leading=18)
    para(d, rx + 10, yy + 3,
         "Trump urges Putin to pull back across Europe; Kyiv says "
         "North Korea halted missile aid to Russia.",
         SANS(11), rw2 - 20, leading=14)
    d.rectangle([rx, 240, rx + rw2, 348], fill=BOX, outline=INK, width=1)
    d.text((rx + 10, 246), "EUROPE", font=SANS_B(12), fill=RED)
    yy = para(d, rx + 10, 263,
              "EU summit ends early with no Ukraine loan deal",
              SERIF_B(15), rw2 - 20, leading=18)
    para(d, rx + 10, yy + 3,
         "The \u20ac45bn loan is pushed to December. Spain's de Cos is "
         "chosen as the next ECB president.",
         SANS(11), rw2 - 20, leading=14)

    # ---------------- world map ----------------
    d.text((24, 356), "THE WORLD TODAY  —  WHERE IT HAPPENED",
           font=SANS_B(12), fill=NAVY)
    draw_map(d, 24, 372, 1000, 446)
    legend = "  ".join("%d %s" % (n, lab) for n, _, _, lab, _, _ in MARKERS)
    lw2 = d.textlength(legend, font=SANS_B(9))
    d.text(((W - lw2) / 2, 450), legend, font=SANS_B(9), fill=MUTED)

    # ---------------- story grid: 4 cols x 4 rows ----------------
    d.text((24, 466), "MORE OF THE DAY", font=SANS_B(12), fill=NAVY)
    gx0, gy0 = 24, 482
    cw, ch, gap = 238, 82, 8
    for i, (kick, head, summ) in enumerate(GRID):
        col, row = i % 4, i // 4
        cx = gx0 + col * (cw + gap)
        cy = gy0 + row * (ch + gap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=BOX, outline=RULE, width=1)
        d.text((cx + 8, cy + 5), kick, font=SANS_B(10), fill=RED)
        yy = para(d, cx + 8, cy + 19, head, SERIF_B(12.5), cw - 16, leading=15)
        para(d, cx + 8, yy + 1, summ, SANS(10), cw - 16, leading=12)

    # ---------------- UTC timeline ----------------
    ty = 838
    d.text((24, ty), "THE DAY IN UTC", font=SANS_B(12), fill=NAVY)
    rule(d, 24, ty + 20, W - 24, 2, INK)
    n = len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = 48 + i * ((W - 96) // (n - 1))
        d.ellipse([cx - 4, ty + 16, cx + 4, ty + 24], fill=RED)
        tw3 = d.textlength(t, font=SANS_B(10))
        d.text((cx - tw3 / 2, ty + 28), t, font=SANS_B(10), fill=RED)
        yy = ty + 42
        for line in wrap(d, txt, SANS(9), 150):
            lw3 = d.textlength(line, font=SANS(9))
            tx = min(max(cx - lw3 / 2, 24), W - 24 - lw3)
            d.text((tx, yy), line, font=SANS(9), fill=INK)
            yy += 11

    # ---------------- Also Today ----------------
    ay = 912
    rule(d, 24, ay, W - 24, 2, INK)
    d.text((24, ay + 6), "ALSO TODAY", font=SANS_B(12), fill=NAVY)
    also_text = "  \u2022  ".join(ALSO)
    para(d, 24, ay + 24, also_text, SANS(10), W - 48, leading=13)

    # ---------------- footer ----------------
    rule(d, 24, H - 26, W - 24, 1, RULE)
    foot = ("Sources: Reuters, AP, BBC, AFP and others, as reported on Friday "
            "27 November 2026. Drawn by hand in code; no photographs.")
    fw = d.textlength(foot, font=SANS(9))
    d.text(((W - fw) / 2, H - 20), foot, font=SANS(9), fill=MUTED)

    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
