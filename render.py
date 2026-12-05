#!/usr/bin/env python3
"""Render 'The World in One Day — Saturday 5 December 2026' news image.

Data-driven: edit STORIES / KPIS / TIMELINE / DATE_CHECK below and re-run
to produce a new version (v2 will add full-Saturday outcomes).
Renders at 2048x2048, downscales to 1024x1024, writes entry.png (PNG,
or JPEG bytes if PNG exceeds 1 MiB).
"""
from PIL import Image, ImageDraw, ImageFont
import io, math, os

S = 2048                      # render size (downscaled to 1024 at the end)
M = 52                        # page margin
INK = (24, 24, 28)
PAPER = (250, 248, 243)
RULE = (24, 24, 28)
FAINT = (110, 108, 104)
ACCENT = (176, 32, 40)
TAGCOL = {
    "CONFIRMED": (28, 122, 62),
    "TODAY": (30, 84, 168),
    "CLAIM": (178, 110, 10),
    "OFFICIAL": (96, 52, 150),
    "FRI CLOSE": (90, 90, 96),
}
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

# ---------------------------------------------------------------- data ----
DAY = "Saturday 5 December 2026"
SUBHEAD = ("Ukraine cuts power all day  ·  Gambia votes on a third term  ·  "
           "Saudis destroy missile aimed at Riyadh")
COUNTLINE = "27 STORIES · 6 CONTINENTS · EVERY FACT SOURCED"
COMPILED = "Compiled Sat 5 Dec 2026, ~02:00 UTC — later results still pending"

KPIS = [
    ("40,500", "without heat in Kherson"),
    ("1.15M", "Gambia voters today"),
    ("6,750", "Doha delegates, 126 nations"),
    ("5½–3½", "Sindarov leads Gukesh"),
    ("<$50K", "Bitcoin, two-year low"),
    ("1961", "last US military execution"),
]

TIMELINE = [
    ("EARLY SAT", "Riyadh missile destroyed"),
    ("08:00", "Gambia polls open"),
    ("08:20", "WBBL final, Sydney"),
    ("12:30", "Chelsea v Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:00", "Fort Hood execution"),
    ("SUNDOWN", "Hanukkah 2nd candle"),
]

LEADS = [
    dict(n=1, kick="UKRAINE · ENERGY", tag="CONFIRMED", scene="power",
         head="Ukraine cuts power all day after grid strikes",
         body=("Round-the-clock cuts Saturday after grid strikes. Kherson "
               "heat plant “almost completely destroyed”: 40,500 without "
               "heat; 51,800 Odesa households dark."),
         why="The grid, not the front line, decides how Ukrainians live this winter.",
         src="Ukrenergo · Naftogaz · Reuters"),
    dict(n=2, kick="THE GAMBIA · ELECTION", tag="TODAY", scene="ballot",
         head="Gambia votes on Barrow's third term",
         body=("Polls 08:00–17:00 GMT for 1,146,474 voters. Barrow seeks a "
               "third term against six rivals; one round, winner takes all."),
         why="Ten years after Jammeh fell, is a third term still a free choice?",
         src="IEC · Al Jazeera · Afrikeye"),
    dict(n=3, kick="SAUDI ARABIA · MISSILE DEFENCE", tag="CONFIRMED", scene="riyadh",
         head="Saudis destroy Houthi missile aimed at Riyadh",
         body=("The coalition said early Saturday it destroyed a Houthi "
               "ballistic missile toward Riyadh — third straight night of "
               "attacks on the capital."),
         why="The Iran war's spillover now reaches the Saudi capital nightly.",
         src="Reuters · AP"),
]

GRID = [
    dict(n=4, kick="INDIA · DIPLOMACY", tag="CONFIRMED", scene="delhi",
         head="Putin pledges uninterrupted fuel in Delhi deals",
         body=("Putin offered steady fuel; trade and defence deals signed, "
               "$100bn target by 2030."),
         src="Reuters · ANI"),
    dict(n=5, kick="STRAIT OF HORMUZ · WAR", tag="CLAIM", scene="f16",
         head="F-16 loss: Pentagon leans shoot-down",
         body=("Jet down Friday; pilot saved by drone boat. Pentagon leans "
               "Iranian shoot-down; cause unconfirmed."),
         src="WSJ · CNN · Reuters"),
    dict(n=6, kick="UNITED STATES · JUSTICE", tag="TODAY", scene="fort",
         head="Fort Hood shooter faces firing squad",
         body=("Nidal Hasan set to die 13:00 CT today; Supreme Court "
               "cleared it Friday. First since 1961."),
         src="AP · Reuters"),
    dict(n=7, kick="QATAR · DIPLOMACY", tag="TODAY", scene="doha",
         head="Doha Forum opens under war's shadow",
         body=("24th forum opens: ~6,750 participants, 126 countries, "
               "“Redefining Global Trust”."),
         src="QNA · Euronews"),
    dict(n=8, kick="MARKETS · CRYPTO", tag="CONFIRMED", scene="bitcoin",
         head="Bitcoin holds under $50,000",
         body=("Broke $50,000 Friday, first since Aug 2024; ~18% weekly "
               "fall, ~$1bn liquidated in 24h."),
         src="The Block · CoinGlass"),
    dict(n=9, kick="UNITED STATES · TECH", tag="FRI CLOSE", scene="chip",
         head="Nvidia misses 10-Q deadline",
         body=("Late-filing notice cites material control weaknesses amid "
               "Huang probe; shares −7.8%."),
         src="SEC filing · TechCrunch"),
    dict(n=10, kick="RUSSIA · WAR", tag="CLAIM", scene="plant",
         head="Kyiv says drones hit chemical plant",
         body=("General Staff: Nevinnomyssk Azot hit overnight; Temryuk "
               "port fire reported. Unverified."),
         src="General Staff · OSW"),
    dict(n=11, kick="UKRAINE · WAR", tag="CLAIM", scene="pokrovsk",
         head="Kyiv says it holds northern Pokrovsk",
         body=("General Staff: 167 engagements Friday, 52 assaults "
               "repelled; northern city held."),
         src="Ukrinform · General Staff"),
    dict(n=12, kick="SWITZERLAND · CHESS", tag="TODAY", scene="chess",
         head="Chess takes a rest day in Geneva",
         body=("Sindarov leads Gukesh 5½–3½ after Game 9 draw. Rest today; "
               "Game 10 Sunday."),
         src="FIDE · Qazinform"),
    dict(n=13, kick="INDIA · AVIATION", tag="TODAY", scene="plane",
         head="SpiceJet grounds scheduled flights",
         body=("Six-day pause from today to Dec 10 on ~6 aircraft; flights "
               "resume Dec 11."),
         src="PTI · IANS"),
]

BRIEFS = [
    ("ISRAEL · POLITICS", "Eisenkot faces a Sunday deadline to form a government; his bloc holds 47–48 of 120 seats (AFP)."),
    ("EUROPE · DEFENCE", "EU disburses €1.79bn for Ukrainian drones, ammunition and SAMP/T air defence (Commission, Fri)."),
    ("PHILIPPINES · POLITICS", "Sara Duterte's defence rested Friday after 11 hours of testimony; Senate verdict vote set Dec 17 (PNA)."),
    ("CHINA · TECH", "Tesla begins staged Assisted Driving rollout: Level 2, ¥64,000, HW4 cars only (TechNode)."),
    ("N. KOREA · DEFENCE", "Seoul says the North's first nuclear-powered submarine is in final exterior construction; reactor status unclear (Reuters, Fri)."),
    ("GAZA · WEATHER", "Winter storm floods 67 displacement sites; about 5,000 families affected, a boy of five drowned Wednesday (UN)."),
    ("NEPAL · DISASTER", "100 days after the August floods, 2,700 people are still displaced as winter bites (IOM)."),
    ("S. AMERICA · TRADE", "Mercosur summit in Montevideo: Lula warns solo deals could break the customs union; Argentina takes the presidency (FT)."),
    ("VENEZUELA · POLITICS", "Edmundo González returns from exile; Rodríguez pledges all political prisoners free by year-end (Al Jazeera, Fri)."),
    ("SOMALIA · DIPLOMACY", "President Hassan Sheikh Mohamud joins the Doha Forum opening today (QNA)."),
    ("FOOTBALL · ENGLAND", "Chelsea host Liverpool at 12:30 GMT; manager Xabi Alonso faces his former club (TNT)."),
    ("AUSTRALIA · CRICKET", "WBBL final tonight: Sixers v Scorchers, North Sydney Oval 19:20 AEDT; Sydney cools to 27°C after Friday's 40° heat (BOM)."),
    ("FAITH · WORLD", "Hanukkah's second candle at sundown; World Soil Day and International Volunteer Day today."),
    ("WORLD · CLIMATE", "A record El Niño will peak Dec–Jan, the WMO said Thursday; near-100% chance through March 2027."),
]

DATE_CHECK = ("US Nov payrolls −6,000 released 4 Dec · Sarov blast, 5 dead, 3 Dec · "
              "Mauritania boat, 100+ dead, 1 Dec · Beirut grenade, 3 Dec · "
              "King AI principles 4 Dec · UN Horn $2.8bn 2 Dec · ADB Bangladesh $350m 2 Dec · "
              "RBI hike to 6.00% 4 Dec · Bolton jailed 4 Dec · Kuno cubs 4 Dec · "
              "Sybiha OSCE speech 3 Dec · Lukoil licence 19 Nov")
LEGEND = ("CONFIRMED two or more outlets agree · OFFICIAL government / court / agency · "
          "TODAY set for 5 Dec · CLAIM one side, unverified · "
          "FRI CLOSE Friday US close carried into Saturday")
FOOTNOTE = "Scenes are original illustrations, not photographs. Numbers are as reported by the sources named."

# map pins: story number -> (lon, lat)
PINS = {1: (23, 42), 2: (-15, 13.5), 3: (42, 20), 4: (81, 32),
        5: (60, 30), 6: (-97.7, 31.1), 7: (49, 23), 8: (-40, 30),
        9: (-122, 37.4), 10: (51, 41), 11: (30, 55), 12: (-3, 39),
        13: (68, 14)}

# ------------------------------------------------------------- helpers ----
def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def para(draw, x, y, text, font, width, fill=INK, lh=1.28, max_lines=None):
    lines = wrap(draw, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    step = int(font.size * lh)
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += step
    return y

def chip(draw, x, y, text):
    f = F(SANS_B, 22)
    w = int(draw.textlength(text, font=f)) + 22
    draw.rounded_rectangle([x, y, x + w, y + 34], radius=8, fill=TAGCOL[text])
    draw.text((x + 11, y + 5), text, font=f, fill=(255, 255, 255))
    return w

def sky(draw, box, top, bot):
    x0, y0, x1, y1 = box
    h = y1 - y0
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)

def person(draw, cx, base, h, col):
    r = h * 0.16
    draw.ellipse([cx - r, base - h, cx + r, base - h + 2 * r], fill=col)
    draw.rectangle([cx - r * 0.9, base - h + 2 * r, cx + r * 0.9, base], fill=col)

# -------------------------------------------------------------- scenes ----
def scene_power(d, b):
    x0, y0, x1, y1 = b
    h = y1 - y0
    sky(d, b, (16, 22, 52), (60, 60, 96))
    d.ellipse([x1 - 64, y0 + 10, x1 - 32, y0 + 42], fill=(240, 236, 210))
    for bx, bw, fr, lit in [(x0 + 14, 84, 0.72, 3), (x0 + 112, 70, 0.92, 1),
                            (x1 - 216, 98, 0.8, 0), (x1 - 108, 82, 0.66, 2)]:
        bh = int(h * fr)
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(28, 30, 44))
        rows = max(2, bh // 26)
        for r in range(rows):
            for c in range(3):
                on = (r * 3 + c) % 7 < lit
                col = (246, 205, 92) if on else (52, 56, 76)
                d.rectangle([bx + 10 + c * 22, y1 - bh + 10 + r * 24,
                             bx + 22 + c * 22, y1 - bh + 22 + r * 24], fill=col)
    px = (x0 + x1) // 2
    top = y0 + int(h * 0.18)
    d.line([(px - 40, y1), (px, top)], fill=(10, 10, 16), width=8)
    d.line([(px + 40, y1), (px, top)], fill=(10, 10, 16), width=8)
    for fr in (0.32, 0.56, 0.8):
        yy = int(top + (y1 - top) * fr)
        d.line([(px - 54, yy), (px + 54, yy)], fill=(10, 10, 16), width=6)
    d.line([(px, top), (px, y1)], fill=(10, 10, 16), width=5)
    bolt = [(px + 26, y0 + 4), (px - 7, y0 + int(h * 0.42)),
            (px + 10, y0 + int(h * 0.42)), (px - 18, y0 + int(h * 0.78)),
            (px + 28, y0 + int(h * 0.36)), (px + 6, y0 + int(h * 0.36))]
    d.polygon(bolt, fill=(250, 214, 74))
    d.rectangle([x0, y1 - 5, x1, y1], fill=(12, 12, 20))

def scene_ballot(d, b):
    x0, y0, x1, y1 = b
    h = y1 - y0
    sky(d, b, (250, 214, 140), (252, 240, 205))
    d.ellipse([x0 + 30, y0 + 8, x0 + 86, y0 + 64], fill=(248, 178, 54))
    fx = x1 - 176
    for i, col in enumerate([(206, 17, 38), (255, 255, 255), (12, 40, 122),
                             (255, 255, 255), (58, 124, 68)]):
        d.rectangle([fx, y0 + 8 + i * 11, fx + 128, y0 + 19 + i * 11], fill=col)
    d.rectangle([fx - 5, y0 + 5, fx, y1 - 12], fill=(90, 70, 50))
    bx, by = x0 + 120, y1 - 70
    d.rectangle([bx, by, bx + 170, by + 58], fill=(196, 120, 40))
    d.rectangle([bx - 10, by - 10, bx + 180, by + 3], fill=(150, 88, 28))
    d.rectangle([bx + 62, by - 5, bx + 108, by + 1], fill=(60, 40, 20))
    d.ellipse([bx + 74, by - 30, bx + 96, by - 8], fill=(240, 240, 240))
    for i, cx in enumerate([x0 + 372, x0 + 424, x0 + 476]):
        person(d, cx, y1 - 8, 62 - i * 6, (70, 60, 90))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(196, 150, 92))

def scene_riyadh(d, b):
    x0, y0, x1, y1 = b
    h = y1 - y0
    sky(d, b, (24, 30, 66), (120, 84, 84))
    tx = x1 - 220
    d.polygon([(tx, y1), (tx + 16, y0 + int(h * 0.3)), (tx + 52, y0 + int(h * 0.3)),
               (tx + 68, y1)], fill=(36, 38, 58))
    d.polygon([(tx + 18, y0 + int(h * 0.34)), (tx + 34, y0 + int(h * 0.62)),
               (tx + 50, y0 + int(h * 0.34))], fill=(250, 240, 200))
    for bx, bw, fr in [(x0 + 24, 62, 0.62), (x0 + 100, 50, 0.46), (x1 - 140, 54, 0.52)]:
        bh = int(h * fr)
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(40, 42, 62))
        for r in range(max(2, bh // 22)):
            d.rectangle([bx + 9, y1 - bh + 10 + r * 20, bx + 19,
                         y1 - bh + 19 + r * 20], fill=(246, 205, 92))
    arc = []
    for t in range(0, 101, 4):
        u = t / 100
        arc.append((x0 + 44 + u * 250, y1 - 24 - math.sin(u * math.pi) * int(h * 0.55)))
    d.line(arc, fill=(240, 180, 90), width=5)
    cx, cy = x0 + 300, y0 + int(h * 0.3)
    for a in range(0, 360, 30):
        d.line([(cx, cy), (cx + 36 * math.cos(math.radians(a)),
                            cy + 36 * math.sin(math.radians(a)))],
               fill=(252, 160, 60), width=5)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(254, 230, 150))
    d.arc([cx - 76, cy - 50, cx + 76, cy + 84], 200, 340,
          fill=(140, 190, 240), width=4)
    d.rectangle([x0, y1 - 6, x1, y1], fill=(70, 52, 44))

def mini(d, b, kind):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "delhi":
        sky(d, b, (250, 222, 170), (252, 242, 214))
        d.rectangle([cx - 56, cy + 2, cx + 56, y1 - 6], fill=(214, 150, 100))
        d.pieslice([cx - 24, cy - 22, cx + 24, cy + 14], 180, 360, fill=(190, 120, 76))
        d.rectangle([x0 + 20, y0 + 6, x0 + 25, y1 - 6], fill=(90, 70, 50))
        for i, col in enumerate([(255, 153, 51), (255, 255, 255), (19, 136, 8)]):
            d.rectangle([x0 + 25, y0 + 6 + i * 7, x0 + 72, y0 + 13 + i * 7], fill=col)
        d.rectangle([x1 - 25, y0 + 6, x1 - 20, y1 - 6], fill=(90, 70, 50))
        for i, col in enumerate([(255, 255, 255), (0, 57, 166), (213, 43, 30)]):
            d.rectangle([x1 - 72, y0 + 6 + i * 7, x1 - 25, y0 + 13 + i * 7], fill=col)
    elif kind == "f16":
        sky(d, b, (150, 190, 226), (206, 228, 246))
        d.rectangle([x0, y1 - 12, x1, y1], fill=(52, 110, 160))
        d.polygon([(cx - 78, cy - 4), (cx + 34, cy - 14), (cx + 84, cy - 3),
                   (cx + 26, cy + 3), (cx + 38, cy + 12), (cx - 5, cy + 5),
                   (cx - 52, cy + 11)], fill=(70, 78, 92))
        d.polygon([(cx - 3, cy + 3), (cx - 24, cy + 18), (cx + 15, cy + 6)],
                  fill=(56, 64, 78))
        d.rectangle([x0 + 34, y1 - 15, x0 + 92, y1 - 9], fill=(240, 240, 240))
        d.line([(x0 + 63, y1 - 15), (x0 + 63, y1 - 24)], fill=(240, 240, 240), width=3)
    elif kind == "fort":
        sky(d, b, (238, 224, 190), (250, 240, 218))
        d.rectangle([cx - 66, cy - 2, cx + 66, y1 - 5], fill=(120, 110, 96))
        d.rectangle([cx - 12, y0 + 8, cx + 12, cy], fill=(104, 94, 82))
        d.polygon([(cx - 18, y0 + 9), (cx, y0 + 1), (cx + 18, y0 + 9)],
                  fill=(84, 74, 64))
        for i in range(5):
            d.rectangle([cx - 54 + i * 24, cy + 5, cx - 44 + i * 24, cy + 15],
                        fill=(60, 56, 50))
        d.polygon([(cx, cy + 16), (cx + 3, cy + 21), (cx + 9, cy + 21),
                   (cx + 5, cy + 25), (cx + 6, cy + 31), (cx, cy + 27),
                   (cx - 6, cy + 31), (cx - 5, cy + 25), (cx - 9, cy + 21),
                   (cx - 3, cy + 21)], fill=(176, 32, 40))
    elif kind == "doha":
        sky(d, b, (250, 206, 160), (252, 236, 204))
        for bx, bw, fr in [(cx - 96, 36, 0.62), (cx - 50, 30, 0.84), (cx - 8, 26, 0.5),
                           (cx + 28, 34, 0.72), (cx + 72, 28, 0.44)]:
            bh = int(h * fr)
            d.rectangle([bx, y1 - 5 - bh, bx + bw, y1 - 5], fill=(96, 88, 110))
        d.rectangle([x0 + 24, y0 + 4, x1 - 24, y0 + 20], fill=(176, 32, 40))
        d.text((cx, y0 + 7), "DOHA FORUM", font=F(SANS_B, 13),
               fill=(255, 255, 255), anchor="ma")
    elif kind == "bitcoin":
        sky(d, b, (240, 238, 232), (250, 248, 243))
        d.ellipse([cx - 108, cy - 19, cx - 70, cy + 19], fill=(247, 147, 26))
        d.text((cx - 89, cy), "B", font=F(SANS_B, 26), fill=(255, 255, 255), anchor="mm")
        pts = [(cx - 44, y0 + 8), (cx - 6, y0 + 15), (cx + 28, y0 + 11),
               (cx + 62, y0 + 26), (cx + 92, y0 + 36)]
        d.line(pts, fill=(176, 32, 40), width=4)
        d.polygon([(cx + 92, y0 + 36), (cx + 76, y0 + 33), (cx + 85, y0 + 22)],
                  fill=(176, 32, 40))
    elif kind == "chip":
        sky(d, b, (226, 232, 240), (244, 246, 250))
        d.rectangle([cx - 40, cy - 15, cx + 40, cy + 15], fill=(44, 58, 74))
        d.rectangle([cx - 22, cy - 8, cx + 22, cy + 8], fill=(120, 190, 60))
        for i in range(-2, 3):
            d.line([(cx + i * 15, cy - 15), (cx + i * 15, cy - 22)], fill=(44, 58, 74), width=3)
            d.line([(cx + i * 15, cy + 15), (cx + i * 15, cy + 22)], fill=(44, 58, 74), width=3)
        d.polygon([(x1 - 62, y0 + 5), (x1 - 44, y0 + 30), (x1 - 80, y0 + 30)],
                  fill=(240, 180, 40))
        d.text((x1 - 62, y0 + 13), "!", font=F(SANS_B, 17), fill=(60, 50, 10), anchor="ma")
    elif kind == "plant":
        sky(d, b, (200, 210, 222), (236, 240, 244))
        for tx in (cx - 82, cx - 26, cx + 34):
            d.rectangle([tx, cy - 8, tx + 42, y1 - 5], fill=(150, 156, 164))
            d.pieslice([tx, cy - 20, tx + 42, cy + 2], 180, 360, fill=(130, 136, 144))
        d.rectangle([cx + 84, y0 + 12, cx + 96, y1 - 5], fill=(120, 126, 134))
        d.ellipse([cx + 74, y0 + 2, cx + 106, y0 + 14], fill=(180, 184, 190))
        d.line([(x0 + 22, y0 + 8), (x0 + 48, y0 + 20)], fill=(60, 60, 66), width=3)
        d.line([(x0 + 48, y0 + 8), (x0 + 22, y0 + 20)], fill=(60, 60, 66), width=3)
        d.ellipse([x0 + 30, y0 + 10, x0 + 40, y0 + 20], fill=(60, 60, 66))
    elif kind == "pokrovsk":
        sky(d, b, (210, 200, 188), (240, 232, 218))
        d.rectangle([x0 + 24, cy - 12, x0 + 88, y1 - 7], fill=(140, 130, 118))
        d.polygon([(x0 + 24, cy - 12), (x0 + 56, cy - 22), (x0 + 88, cy - 12)],
                  fill=(120, 110, 100))
        d.rectangle([cx + 26, cy - 2, cx + 100, y1 - 7], fill=(128, 118, 106))
        d.line([(x0 + 12, y1 - 11), (x1 - 12, y1 - 11)], fill=(90, 80, 70), width=3)
        for i in range(8):
            d.line([(x0 + 24 + i * 38, y1 - 16), (x0 + 24 + i * 38, y1 - 6)],
                   fill=(90, 80, 70), width=3)
        d.rectangle([cx - 48, y0 + 5, cx - 43, cy + 8], fill=(90, 80, 70))
        d.rectangle([cx - 43, y0 + 5, cx - 12, y0 + 13], fill=(0, 91, 187))
        d.rectangle([cx - 43, y0 + 13, cx - 12, y0 + 21], fill=(255, 213, 0))
    elif kind == "chess":
        sq = max(5, h // 8)
        ox, oy = cx - 4 * sq, cy - 4 * sq
        for r in range(8):
            for c in range(8):
                col = (238, 220, 190) if (r + c) % 2 == 0 else (150, 110, 74)
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                             oy + (r + 1) * sq], fill=col)
        d.polygon([(ox + 2 * sq + 1, oy + 5 * sq), (ox + 2 * sq + sq - 1, oy + 5 * sq),
                   (ox + 2 * sq + sq // 2, oy + 3 * sq)], fill=(40, 36, 32))
        d.ellipse([ox + 5 * sq + 1, oy + 2 * sq, ox + 5 * sq + sq - 1,
                   oy + 2 * sq + sq - 2], fill=(250, 250, 246))
    elif kind == "plane":
        sky(d, b, (196, 220, 240), (232, 242, 250))
        d.rectangle([x0, y1 - 10, x1, y1], fill=(150, 152, 156))
        d.line([(x0 + 16, y1 - 5), (x1 - 16, y1 - 5)], fill=(250, 250, 250), width=3)
        d.polygon([(cx - 92, cy + 2), (cx + 66, cy - 5), (cx + 96, cy + 2),
                   (cx + 58, cy + 8), (cx - 66, cy + 9)], fill=(240, 240, 244))
        d.polygon([(cx - 80, cy + 2), (cx - 98, cy - 14), (cx - 71, cy - 2)],
                  fill=(220, 40, 60))
        d.polygon([(cx + 5, cy + 5), (cx - 14, cy + 17), (cx + 28, cy + 8)],
                  fill=(210, 214, 220))
        d.ellipse([x1 - 74, y0 + 4, x1 - 44, y0 + 34], outline=(200, 30, 40), width=4)
        d.line([(x1 - 71, y0 + 29), (x1 - 47, y0 + 9)], fill=(200, 30, 40), width=4)

# ----------------------------------------------------------------- map ----
CONTINENTS = [
    # North America (lon, lat)
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-70, 55), (-60, 52), (-55, 47), (-65, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 31), (-81, 25), (-84, 30),
     (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21),
     (-87, 21), (-88, 16), (-83, 15), (-79, 9), (-83, 9), (-86, 13),
     (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-108, 23), (-110, 24),
     (-114, 29), (-117, 33), (-122, 37), (-124, 42), (-124, 47), (-130, 54),
     (-140, 60), (-152, 58), (-162, 61), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-69, -54), (-71, -54), (-74, -50), (-74, -44),
     (-72, -37), (-70, -30), (-70, -22), (-75, -15), (-77, -12), (-80, -5),
     (-80, 1), (-77, 4), (-79, 9)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22),
     (40, 15), (43, 12), (48, 11), (51, 12), (51, 10), (48, 5), (42, -2),
     (40, -10), (36, -20), (33, -26), (28, -33), (20, -35), (17, -32),
     (15, -27), (13, -18), (12, -10), (9, -1), (9, 4), (4, 6), (-3, 5),
     (-8, 5), (-13, 8), (-17, 15), (-16, 20), (-17, 21), (-14, 24),
     (-10, 29), (-6, 35)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53), (8, 55),
     (8, 57), (10, 59), (5, 60), (5, 62), (10, 65), (14, 68), (18, 69),
     (25, 71), (31, 70), (40, 68), (45, 68), (50, 69), (60, 69), (68, 69),
     (68, 66), (60, 64), (55, 60), (48, 58), (40, 55), (35, 50), (38, 47),
     (35, 45), (30, 46), (28, 41), (23, 40), (22, 37), (19, 40), (15, 38),
     (16, 40), (12, 44), (8, 44), (7, 44), (3, 43), (3, 42), (0, 39),
     (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # Asia
    [(40, 68), (50, 69), (60, 69), (68, 69), (75, 72), (85, 73), (95, 76),
     (105, 77), (115, 73), (125, 72), (135, 72), (145, 72), (155, 70),
     (165, 69), (178, 66), (170, 64), (162, 60), (158, 52), (156, 50),
     (142, 50), (141, 45), (138, 40), (135, 35), (129, 33), (122, 31),
     (120, 26), (110, 20), (108, 16), (106, 9), (103, 8), (100, 8),
     (98, 10), (97, 16), (92, 16), (92, 21), (88, 22), (86, 20), (80, 15),
     (77, 8), (72, 20), (66, 25), (61, 25), (57, 26), (52, 26), (50, 29),
     (48, 30), (50, 24), (55, 24), (59, 22), (55, 17), (52, 15), (45, 12),
     (43, 12), (39, 20), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37),
     (30, 41), (35, 42), (38, 47), (40, 55), (40, 68)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (135, -35), (138, -36), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (151, -24), (149, -20), (146, -19), (142, -11), (142, -14),
     (141, -17), (136, -15), (135, -12), (132, -11), (126, -14), (122, -17),
     (117, -20), (113, -22)],
]

def draw_map(d, b):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(222, 235, 244), outline=(150, 170, 188), width=2)
    def px(lon, lat):
        return (x0 + (lon + 180) / 360 * (x1 - x0),
                y0 + (86 - lat) / 150 * (y1 - y0))
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(168, 196, 150),
                  outline=(120, 150, 110))
    f = F(SANS_B, 24)
    for n, (lon, lat) in PINS.items():
        cx, cy = px(lon, lat)
        r = 19
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(176, 32, 40),
                  outline=(255, 255, 255), width=3)
        d.text((cx, cy), str(n), font=f, fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 10, y1 - 34), "Pins match story numbers 1–13 (8 = global markets)",
           font=F(SANS_I, 21), fill=(70, 90, 105))

# -------------------------------------------------------------- layout ----
def render():
    img = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(img)
    W = S - 2 * M

    # masthead
    y = 20
    d.line([(M, y), (S - M, y)], fill=RULE, width=4)
    y += 12
    d.text((M, y), "THE WORLD IN ONE DAY", font=F(SANS_B, 30), fill=ACCENT)
    d.text((S - M, y + 2), COUNTLINE, font=F(SANS_B, 25), fill=INK, anchor="ra")
    y += 44
    d.text((M, y), DAY, font=F(SERIF, 82), fill=INK)
    y += 98
    d.text((M, y), SUBHEAD, font=F(SERIF_R, 34), fill=(60, 60, 66))
    y += 44
    d.text((M, y), COMPILED, font=F(SANS_I, 23), fill=FAINT)
    y += 34
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # KPI strip
    y += 12
    kw = W // 6
    for i, (num, lab) in enumerate(KPIS):
        x = M + i * kw
        if i:
            d.line([(x - 8, y + 4), (x - 8, y + 84)], fill=(205, 200, 190), width=2)
        d.text((x + 10, y), num, font=F(SERIF, 52), fill=ACCENT)
        para(d, x + 10, y + 58, lab, F(SANS, 22), kw - 24, fill=(70, 70, 76), lh=1.12)
    y += 98
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # timeline
    y += 8
    d.text((M, y), "SATURDAY IN UTC", font=F(SANS_B, 24), fill=INK)
    ty = y + 62
    d.line([(M + 30, ty), (S - M - 30, ty)], fill=(150, 145, 135), width=3)
    n = len(TIMELINE)
    for i, (t, lab) in enumerate(TIMELINE):
        cx = M + 110 + i * (W - 220) // (n - 1)
        d.ellipse([cx - 8, ty - 8, cx + 8, ty + 8], fill=ACCENT)
        d.text((cx, ty - 38), t, font=F(SANS_B, 23), fill=INK, anchor="ma")
        lines = wrap(d, lab, F(SANS, 21), 260)
        for j, ln in enumerate(lines[:2]):
            d.text((cx, ty + 12 + j * 25), ln, font=F(SANS, 21),
                   fill=(70, 70, 76), anchor="ma")
    y = ty + 60
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # leads
    y += 10
    colw = (W - 40) // 3
    lead_bottom = y
    scenes = {"power": scene_power, "ballot": scene_ballot, "riyadh": scene_riyadh}
    for i, st in enumerate(LEADS):
        x = M + i * (colw + 20)
        sb = (x, y, x + colw, y + 104)
        scenes[st["scene"]](d, sb)
        d.rectangle(sb, outline=(190, 184, 172), width=2)
        yy = y + 116
        d.text((x, yy), f"{st['n']}  {st['kick']}", font=F(SANS_B, 23), fill=ACCENT)
        yy += 30
        yy = para(d, x, yy, st["head"], F(SERIF, 36), colw, lh=1.1, max_lines=3)
        yy += 4
        yy = para(d, x, yy, st["body"], F(SANS, 24), colw, lh=1.2)
        yy += 8
        d.rectangle([x, yy, x + colw, yy + 78], fill=(243, 238, 226))
        d.text((x + 12, yy + 6), "WHY IT MATTERS", font=F(SANS_B, 18), fill=ACCENT)
        para(d, x + 12, yy + 28, st["why"], F(SANS_I, 21), colw - 24, lh=1.16, max_lines=2)
        yy += 82
        cw = chip(d, x, yy, st["tag"])
        d.text((x + cw + 12, yy + 4), st["src"], font=F(SANS, 21), fill=FAINT)
        lead_bottom = max(lead_bottom, yy + 36)
    y = lead_bottom + 8
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # grid 5 x 2
    y += 10
    gw = (W - 4 * 16) // 5
    gh = 244
    for i, st in enumerate(GRID):
        r, c = divmod(i, 5)
        x = M + c * (gw + 16)
        yy = y + r * (gh + 6)
        sb = (x, yy, x + gw, yy + 48)
        mini(d, sb, st["scene"])
        d.rectangle(sb, outline=(190, 184, 172), width=2)
        yy += 56
        d.text((x, yy), f"{st['n']}  {st['kick']}", font=F(SANS_B, 18), fill=ACCENT)
        yy += 24
        yy = para(d, x, yy, st["head"], F(SERIF, 24), gw, lh=1.1, max_lines=2)
        yy = para(d, x, yy + 2, st["body"], F(SANS, 19), gw, lh=1.16, max_lines=3)
        cw = chip(d, x, yy + 2, st["tag"])
        d.text((x + cw + 8, yy + 8), st["src"], font=F(SANS, 17), fill=FAINT)
    y += 2 * gh + 6
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # map + briefs (inline kickers)
    y += 10
    d.text((M, y), "ALSO ON SATURDAY — BRIEFS 14–27", font=F(SANS_B, 23), fill=INK)
    y += 32
    mapw = 760
    draw_map(d, (M, y, M + mapw, y + 340))
    bx = M + mapw + 24
    bw = (S - M - bx - 20) // 2
    half = (len(BRIEFS) + 1) // 2
    brief_bottom = y
    bf, kf = F(SANS, 19), F(SANS_B, 18)
    for ci in range(2):
        items = BRIEFS[ci * half:(ci + 1) * half]
        yy = y
        x = bx + ci * (bw + 20)
        for j, (kick, text) in enumerate(items):
            num = 14 + ci * half + j
            prefix = f"{num} {kick} — "
            pw = d.textlength(prefix, font=kf)
            d.text((x, yy), prefix, font=kf, fill=ACCENT)
            words = text.split()
            lines, cur, first = [], "", True
            for w in words:
                t = (cur + " " + w).strip()
                lim = bw - pw if first else bw
                if d.textlength(t, font=bf) <= lim:
                    cur = t
                else:
                    lines.append(cur)
                    cur, first = w, False
            if cur:
                lines.append(cur)
            for li, ln in enumerate(lines[:3]):
                d.text((x + (pw if li == 0 else 0), yy + li * 21), ln,
                       font=bf, fill=INK)
            yy += 21 * min(len(lines), 3) + 6
        brief_bottom = max(brief_bottom, yy)
    y = max(y + 340, brief_bottom) + 8
    d.line([(M, y), (S - M, y)], fill=RULE, width=3)

    # footer
    y += 6
    d.text((M, y), "DATE CHECK — NOT 5 DEC, SO LEFT OUT:", font=F(SANS_B, 21), fill=INK)
    y = para(d, M, y + 28, DATE_CHECK, F(SANS, 20), W, fill=(70, 70, 76), lh=1.2)
    y = para(d, M, y + 3, LEGEND, F(SANS, 20), W, fill=(70, 70, 76), lh=1.2)
    d.text((M, y + 3), FOOTNOTE, font=F(SANS_I, 19), fill=FAINT)
    print("final y:", y + 28, "of", S)
    return img

def main():
    img = render()
    small = img.resize((1024, 1024), Image.LANCZOS)
    buf = io.BytesIO()
    small.save(buf, "PNG", optimize=True)
    data = buf.getvalue()
    if len(data) > 1048576:
        buf = io.BytesIO()
        small.save(buf, "JPEG", quality=88)
        data = buf.getvalue()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out}: {len(data)} bytes, magic {data[:4]!r}")

if __name__ == "__main__":
    main()
