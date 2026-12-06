#!/usr/bin/env python3
"""news-image-20261205 v3 renderer: "Saturday, settled" Sunday-morning edition.

Written from scratch for v3 (scene-density rebuild). Renders entry.png at
1024x1024 via 3x supersampling. Facts per STORY_AUDIT.md (verified 6 Dec 2026).
Build-time only; the grader runs main.py (stdlib shipper), never this file.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 3
W = 1024 * SS
H = 1024 * SS

CREAM = (247, 242, 231)
PAPER = (255, 253, 246)
NAVY = (13, 34, 64)
NAVY2 = (18, 46, 84)
RED = (178, 34, 34)
RED2 = (198, 40, 40)
GOLD = (212, 160, 32)
INK = (26, 26, 26)
GREY = (90, 86, 78)
LINE = (216, 207, 184)

FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"
_fonts = {}


def F(name, size):
    key = (name, size)
    if key not in _fonts:
        paths = {
            "serif-b": FL + "LiberationSerif-Bold.ttf",
            "serif": FD + "DejaVuSerif.ttf",
            "sans": FD + "DejaVuSans.ttf",
            "sans-b": FL + "LiberationSans-Bold.ttf",
            "sans-i": FL + "LiberationSans-Italic.ttf",
        }
        _fonts[key] = ImageFont.truetype(paths[name], int(size * SS))
    return _fonts[key]


def S(v):
    return int(round(v * SS))


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(d, x, y, text, fname, size, maxw, color, max_lines, lh=1.12, min_size=7.5):
    """Draw wrapped text, shrinking size until it fits max_lines. Returns bottom y (final px)."""
    s = size
    while s >= min_size:
        f = F(fname, s)
        lines = wrap(d, text, f, S(maxw))
        if len(lines) <= max_lines:
            break
        s -= 0.5
    f = F(fname, s)
    lines = wrap(d, text, f, S(maxw))[:max_lines]
    yy = y
    for ln in lines:
        d.text((S(x), S(yy)), ln, font=f, fill=color)
        yy += s * lh
    return yy


def chip(d, x, y, text, bg, fg=(255, 255, 255), size=8.5, align="left"):
    f = F("sans-b", size)
    tw = d.textlength(text, font=f)
    w = tw / SS + 12
    h = size + 6
    x0 = x if align == "left" else x - w
    d.rounded_rectangle([S(x0), S(y), S(x0 + w), S(y + h)], radius=S(3), fill=bg)
    d.text((S(x0 + 6), S(y + 2.5)), text, font=f, fill=fg)
    return w


def num_badge(d, x, y, n, r=11):
    d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=RED2, outline=(255, 255, 255), width=S(1.5))
    f = F("sans-b", 11)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((S(x) - tw / 2, S(y - 7.5)), t, font=f, fill=(255, 255, 255))


def scene_tag(d, x, y, text, bg=RED2):
    chip(d, x, y, text, bg, size=8, align="right")


# ---------- scene primitives (coords in final px, box = x,y,w,h) ----------

def vgrad(base, box, top, bottom):
    x, y, w, h = box
    ov = Image.new("RGB", (S(w), S(h)), top)
    od = ImageDraw.Draw(ov)
    for i in range(S(h)):
        t = i / max(1, S(h) - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        od.line([(0, i), (S(w), i)], fill=c)
    base.paste(ov, (S(x), S(y)))


def overlay(base):
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    return ov, ImageDraw.Draw(ov)


def smoke(d, cx, cy, r, n, seed, dark=70, alpha=150):
    rnd = random.Random(seed)
    for i in range(n):
        t = i / max(1, n - 1)
        px = cx + rnd.uniform(-r, r) * (0.4 + t) + t * r * 1.6
        py = cy - t * r * 2.6 + rnd.uniform(-r * 0.3, r * 0.3)
        pr = r * (0.45 + t * 0.9)
        g = dark + int(60 * t)
        d.ellipse([S(px - pr), S(py - pr * 0.8), S(px + pr), S(py + pr * 0.8)],
                  fill=(g, g, g + 6, alpha))


def flame(d, cx, cy, w, h, seed=1):
    rnd = random.Random(seed)
    layers = [((230, 90, 20, 235), 1.0), ((245, 150, 30, 240), 0.72), ((252, 205, 80, 245), 0.45)]
    for col, sc in layers:
        pts = []
        for i in range(9):
            t = i / 8
            sway = math.sin(t * 5 + seed) * w * 0.14 * t
            pts.append((S(cx - w * sc / 2 * (1 - t * 0.85) + sway), S(cy - h * sc * t)))
        for i in range(8, -1, -1):
            t = i / 8
            sway = math.sin(t * 5 + seed) * w * 0.14 * t
            pts.append((S(cx + w * sc / 2 * (1 - t * 0.85) + sway), S(cy - h * sc * t)))
        d.polygon(pts, fill=col)
    for _ in range(7):
        px = cx + rnd.uniform(-w * 0.5, w * 0.5)
        py = cy - rnd.uniform(0, h * 1.25)
        d.ellipse([S(px - 1.2), S(py - 1.2), S(px + 1.2), S(py + 1.2)], fill=(255, 190, 60, 230))


def building(d, x, ybase, w, h, col, seed, lit=0.5, damage=0.0):
    rnd = random.Random(seed)
    d.rectangle([S(x), S(ybase - h), S(x + w), S(ybase)], fill=col)
    d.rectangle([S(x + w * 0.62), S(ybase - h), S(x + w), S(ybase)],
                fill=tuple(max(0, c - 22) for c in col))
    cols = max(2, int(w // 7))
    rows = max(2, int(h // 8))
    for c in range(cols):
        for r in range(rows):
            wx = x + 3 + c * (w - 5) / cols
            wy = ybase - h + 4 + r * (h - 6) / rows
            if damage and rnd.random() < damage:
                d.rectangle([S(wx), S(wy), S(wx + 3.4), S(wy + 4.4)], fill=(30, 28, 30))
            elif rnd.random() < lit:
                d.rectangle([S(wx), S(wy), S(wx + 3.4), S(wy + 4.4)], fill=(250, 205, 110))
            else:
                d.rectangle([S(wx), S(wy), S(wx + 3.4), S(wy + 4.4)], fill=(52, 58, 74))


def person(d, x, y, h, col, head_r=None):
    hr = head_r or h * 0.16
    d.ellipse([S(x - hr), S(y - h), S(x + hr), S(y - h + 2 * hr)], fill=col)
    d.polygon([(S(x - h * 0.20), S(y)), (S(x - h * 0.13), S(y - h + 2 * hr)),
               (S(x + h * 0.13), S(y - h + 2 * hr)), (S(x + h * 0.20), S(y))], fill=col)


def crowd(d, x, y, w, h, n, seed, cols=((240, 240, 240), (60, 90, 180), (200, 60, 60), (240, 200, 90))):
    rnd = random.Random(seed)
    for _ in range(n):
        px = x + rnd.uniform(0, w)
        py = y + rnd.uniform(0, h)
        r = rnd.uniform(1.1, 2.0)
        c = cols[rnd.randrange(len(cols))]
        d.ellipse([S(px - r), S(py - r), S(px + r), S(py + r)], fill=c)


def waves(d, x, y, w, rows, col, seed=3, amp=2.2):
    rnd = random.Random(seed)
    for r in range(rows):
        yy = y + r * 6
        pts = []
        for i in range(int(w) + 1):
            pts.append((S(x + i), S(yy + math.sin(i / 9 + r * 1.7) * amp)))
        d.line(pts, fill=col, width=S(1.4))


def stars(d, box, n, seed=5):
    x, y, w, h = box
    rnd = random.Random(seed)
    for _ in range(n):
        px = x + rnd.uniform(0, w)
        py = y + rnd.uniform(0, h)
        r = rnd.uniform(0.5, 1.3)
        a = rnd.randint(120, 255)
        d.ellipse([S(px - r), S(py - r), S(px + r), S(py + r)], fill=(255, 255, 240, a))


def rain(d, box, n, seed=7, col=(170, 195, 220, 150)):
    x, y, w, h = box
    rnd = random.Random(seed)
    for _ in range(n):
        px = x + rnd.uniform(0, w)
        py = y + rnd.uniform(0, h)
        ln = rnd.uniform(5, 11)
        d.line([(S(px), S(py)), (S(px - ln * 0.35), S(py + ln))], fill=col, width=S(1))


def arc_trail(d, p0, p1, lift, col, width=1.6, dash=False):
    pts = []
    for i in range(25):
        t = i / 24
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t - math.sin(t * math.pi) * lift
        pts.append((S(x), S(y)))
    if dash:
        for i in range(0, 24, 2):
            d.line([pts[i], pts[i + 1]], fill=col, width=S(width))
    else:
        d.line(pts, fill=col, width=S(width))


# ---------- scenes ----------

def sc_ukraine(img, box):
    x, y, w, h = box
    vgrad(img, box, (38, 44, 78), (150, 96, 70))
    ov, d = overlay(img)
    gy = y + h
    # far skyline
    for i, (bx, bw, bh) in enumerate([(0, 46, 52), (40, 34, 66), (150, 40, 58), (196, 52, 70), (252, 40, 54), (292, 44, 62)]):
        building(d, x + bx * w / 325, gy, bw * w / 325, bh * h / 104, (74, 78, 98), 10 + i, lit=0.35)
    # near damaged blocks
    building(d, x + w * 0.06, gy, w * 0.24, h * 0.62, (96, 92, 96), 21, lit=0.25, damage=0.45)
    building(d, x + w * 0.66, gy, w * 0.26, h * 0.7, (88, 84, 92), 22, lit=0.3, damage=0.3)
    building(d, x + w * 0.38, gy, w * 0.2, h * 0.5, (104, 98, 100), 23, lit=0.4, damage=0.2)
    # missile trails + drone dots
    arc_trail(d, (x + w * 0.98, y + h * 0.06), (x + w * 0.2, y + h * 0.4), h * 0.16, (255, 214, 145, 245), 2.3)
    arc_trail(d, (x + w * 0.9, y + h * 0.02), (x + w * 0.72, y + h * 0.34), h * 0.12, (255, 196, 128, 235), 2.0)
    rnd = random.Random(4)
    for _ in range(14):
        px = x + rnd.uniform(w * 0.3, w * 0.98)
        py = y + rnd.uniform(h * 0.04, h * 0.3)
        d.ellipse([S(px - 1.6), S(py - 1.6), S(px + 1.6), S(py + 1.6)], fill=(255, 170, 90, 255))
    # fire + smoke on damaged block
    flame(d, x + w * 0.18, gy - h * 0.6, w * 0.13, h * 0.34, seed=3)
    smoke(d, x + w * 0.18, gy - h * 0.62, w * 0.05, 12, 8, dark=46, alpha=165)
    flame(d, x + w * 0.8, gy - h * 0.68, w * 0.09, h * 0.24, seed=5)
    smoke(d, x + w * 0.8, gy - h * 0.7, w * 0.04, 9, 9, dark=60, alpha=150)
    # rubble
    for i in range(16):
        rx = x + rnd.uniform(0, w)
        d.polygon([(S(rx), S(gy)), (S(rx + rnd.uniform(4, 12)), S(gy - rnd.uniform(2, 6))),
                   (S(rx + rnd.uniform(10, 18)), S(gy))], fill=(60, 56, 58, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_gambia(img, box):
    x, y, w, h = box
    vgrad(img, box, (168, 208, 235), (240, 230, 200))
    ov, d = overlay(img)
    gy = y + h
    # sun
    d.ellipse([S(x + w * 0.84), S(y + h * 0.08), S(x + w * 0.84 + 26), S(y + h * 0.08 + 26)], fill=(250, 200, 70, 255))
    # ground strip
    d.rectangle([S(x), S(gy - h * 0.16), S(x + w), S(gy)], fill=(222, 204, 164, 255))
    # canopy in Gambia colours
    cx0, cx1 = x + w * 0.3, x + w * 0.74
    cols = [(200, 40, 40), (30, 90, 160), (40, 140, 70), (200, 40, 40), (30, 90, 160)]
    for i, c in enumerate(cols):
        sx = cx0 + (cx1 - cx0) * i / 5
        d.polygon([(S(sx), S(y + h * 0.26)), (S(sx + (cx1 - cx0) / 5), S(y + h * 0.26)),
                   (S(sx + (cx1 - cx0) / 5 - 4), S(y + h * 0.37)), (S(sx - 4), S(y + h * 0.37))], fill=c + (255,))
    for px in (cx0 + 4, cx1 - 6):
        d.rectangle([S(px), S(y + h * 0.35), S(px + 3), S(gy - h * 0.14)], fill=(90, 70, 50, 255))
    # marble drum (larger)
    dx, dy = x + w * 0.52, gy - h * 0.42
    d.rounded_rectangle([S(dx - 22), S(dy), S(dx + 22), S(dy + h * 0.3)], radius=S(4), fill=(120, 120, 128, 255))
    d.ellipse([S(dx - 22), S(dy - 6), S(dx + 22), S(dy + 6)], fill=(70, 70, 78, 255))
    rnd = random.Random(6)
    for _ in range(11):
        mx = dx + rnd.uniform(-15, 15)
        my = dy + rnd.uniform(-3, 3)
        d.ellipse([S(mx - 2.8), S(my - 2.8), S(mx + 2.8), S(my + 2.8)], fill=(240, 240, 245, 255), outline=(90, 90, 90, 255))
    d.text((S(dx - 16), S(dy + h * 0.13)), "VOTE", font=F("sans-b", 10), fill=(255, 255, 255, 255))
    # voter dropping a marble
    person(d, dx - 34, gy - h * 0.13, h * 0.36, (40, 44, 60, 255))
    d.line([(S(dx - 30), S(gy - h * 0.3)), (S(dx - 14), S(dy + 2))], fill=(40, 44, 60, 255), width=S(2.2))
    # queue of voters
    for i in range(6):
        px = x + w * 0.07 + i * w * 0.05
        person(d, px, gy - h * 0.12, h * 0.34, (40, 44, 60, 255))
    for i in range(4):
        px = x + w * 0.82 + i * w * 0.045
        person(d, px, gy - h * 0.11, h * 0.3, (60, 50, 44, 255))
    # official at drum
    person(d, dx + 32, gy - h * 0.13, h * 0.36, (30, 80, 50, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_forthood(img, box):
    x, y, w, h = box
    vgrad(img, box, (44, 52, 96), (238, 160, 90))
    ov, d = overlay(img)
    gy = y + h
    # rising sun + soft rays
    sx, sy = x + w * 0.5, y + h * 0.62
    for i in range(9):
        a = math.pi * (0.14 + i * 0.09)
        d.line([(S(sx), S(sy)), (S(sx + math.cos(a) * w * 0.4), S(sy - math.sin(a) * h * 0.5))],
               fill=(255, 205, 120, 52), width=S(5))
    d.ellipse([S(sx - 20), S(sy - 20), S(sx + 20), S(sy + 20)], fill=(252, 205, 110, 255))
    # low building silhouettes behind gate
    for i, (bx, bw, bh) in enumerate([(0.04, 0.16, 0.3), (0.8, 0.16, 0.26)]):
        building(d, x + w * bx, gy - h * 0.1, w * bw, h * bh, (58, 56, 70), 60 + i, lit=0.3)
    # gate
    gx0, gx1 = x + w * 0.22, x + w * 0.78
    for px in (gx0, gx1 - 10):
        d.rectangle([S(px), S(y + h * 0.3), S(px + 10), S(gy)], fill=(96, 84, 72, 255))
        d.rectangle([S(px - 2), S(y + h * 0.26), S(px + 12), S(y + h * 0.32)], fill=(70, 60, 50, 255))
    d.rectangle([S(gx0 - 4), S(y + h * 0.2), S(gx1 + 4), S(y + h * 0.3)], fill=(70, 60, 50, 255))
    f = F("sans-b", 11)
    t = "FORT HOOD"
    tw = d.textlength(t, font=f)
    d.text((S(x + w / 2) - tw / 2, S(y + h * 0.215)), t, font=f, fill=(250, 240, 210, 255))
    # flag pole + flag
    fx = x + w * 0.87
    d.rectangle([S(fx), S(y + h * 0.12), S(fx + 2.4), S(gy)], fill=(60, 60, 66, 255))
    for i in range(5):
        d.rectangle([S(fx + 2.4), S(y + h * 0.12 + i * 3.2), S(fx + 24), S(y + h * 0.12 + i * 3.2 + 3.2)],
                    fill=(190, 40, 50, 255) if i % 2 == 0 else (245, 245, 245, 255))
    d.rectangle([S(fx + 2.4), S(y + h * 0.12), S(fx + 11), S(y + h * 0.12 + 8)], fill=(40, 60, 140, 255))
    # clock 13:17
    kx, ky = x + w * 0.1, y + h * 0.34
    d.ellipse([S(kx - 13), S(ky - 13), S(kx + 13), S(ky + 13)], fill=(252, 250, 240, 255), outline=(40, 40, 46, 255), width=S(2))
    d.line([(S(kx), S(ky)), (S(kx + 6.5), S(ky - 3.5))], fill=(30, 30, 36, 255), width=S(2))
    d.line([(S(kx), S(ky)), (S(kx + 3), S(ky + 8.5))], fill=(30, 30, 36, 255), width=S(2))
    # ground + guard silhouettes
    d.rectangle([S(x), S(gy - h * 0.1), S(x + w), S(gy)], fill=(52, 48, 44, 255))
    person(d, gx0 + 22, gy - 2, h * 0.3, (34, 36, 44, 255))
    person(d, gx1 - 24, gy - 2, h * 0.3, (34, 36, 44, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_chelsea(img, box):
    x, y, w, h = box
    vgrad(img, box, (16, 24, 52), (30, 44, 80))
    ov, d = overlay(img)
    gy = y + h
    # stadium tiers with crowd
    for t in range(3):
        ty = y + h * (0.1 + t * 0.17)
        d.rectangle([S(x + 4), S(ty), S(x + w - 4), S(ty + h * 0.15)], fill=(28, 36, 66, 255))
        crowd(d, x + 8, ty + 2, w - 16, h * 0.11, 130, 30 + t,
              cols=((90, 130, 230), (240, 240, 240), (50, 80, 190), (250, 210, 120)))
    # floodlights
    for fx in (x + w * 0.06, x + w * 0.94):
        d.rectangle([S(fx - 1.5), S(y + h * 0.02), S(fx + 1.5), S(y + h * 0.3)], fill=(200, 205, 215, 255))
        for i in range(3):
            for j in range(2):
                d.ellipse([S(fx - 7 + i * 6), S(y + h * 0.02 + j * 6), S(fx - 2 + i * 6), S(y + h * 0.02 + j * 6 + 5)],
                          fill=(255, 250, 210, 255))
        d.polygon([(S(fx), S(y + h * 0.06)), (S(fx + (w * 0.3 if fx < x + w / 2 else -w * 0.3)), S(gy - h * 0.1)),
                   (S(fx + (w * 0.12 if fx < x + w / 2 else -w * 0.12)), S(gy - h * 0.1))], fill=(255, 244, 190, 46))
    # pitch
    py = gy - h * 0.3
    for i in range(8):
        c = (46, 140, 66, 255) if i % 2 == 0 else (56, 158, 76, 255)
        d.rectangle([S(x + i * w / 8), S(py), S(x + (i + 1) * w / 8), S(gy)], fill=c)
    d.ellipse([S(x + w * 0.42), S(py + h * 0.08), S(x + w * 0.58), S(py + h * 0.24)], outline=(245, 245, 245, 220), width=S(1.6))
    d.line([(S(x + w / 2), S(py)), (S(x + w / 2), S(gy))], fill=(245, 245, 245, 200), width=S(1.6))
    # players + ball (clear of the scoreboard)
    person(d, x + w * 0.13, gy - h * 0.03, h * 0.24, (30, 60, 180, 255))
    person(d, x + w * 0.87, gy - h * 0.04, h * 0.24, (190, 40, 40, 255))
    d.ellipse([S(x + w * 0.2), S(gy - h * 0.08), S(x + w * 0.2 + 6), S(gy - h * 0.08 + 6)], fill=(250, 250, 250, 255), outline=(40, 40, 40, 255))
    # confetti (behind scoreboard)
    rnd = random.Random(11)
    for _ in range(40):
        px = x + rnd.uniform(0, w)
        py2 = y + rnd.uniform(h * 0.05, h * 0.55)
        c = [(250, 205, 90), (90, 140, 240), (250, 250, 250), (240, 110, 110)][rnd.randrange(4)]
        d.rectangle([S(px), S(py2), S(px + 3), S(py2 + 1.8)], fill=c + (230,))
    # scoreboard
    bw, bh = w * 0.52, h * 0.32
    bx, by = x + w / 2 - bw / 2, y + h * 0.3
    d.rounded_rectangle([S(bx), S(by), S(bx + bw), S(by + bh)], radius=S(4), fill=(8, 12, 24, 240), outline=(250, 200, 60, 255), width=S(2))
    f1 = F("sans-b", 15)
    t = "CHE 3-0 LIV"
    tw = d.textlength(t, font=f1)
    d.text((S(x + w / 2) - tw / 2, S(by + 3)), t, font=f1, fill=(255, 255, 255, 255))
    f2 = F("sans-b", 8.5)
    t2 = "FULL TIME"
    tw2 = d.textlength(t2, font=f2)
    d.text((S(x + w / 2) - tw2 / 2, S(by + bh - 13)), t2, font=f2, fill=(250, 205, 90, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_rekodiq(img, box):
    x, y, w, h = box
    vgrad(img, box, (240, 200, 140), (214, 160, 100))
    ov, d = overlay(img)
    gy = y + h
    # layered mountains
    for layer, (col, base, amp) in enumerate([((196, 150, 104, 255), 0.42, 0.2), ((168, 122, 80, 255), 0.55, 0.16), ((138, 98, 64, 255), 0.68, 0.12)]):
        pts = [(S(x), S(gy))]
        for i in range(9):
            px = x + w * i / 8
            py = y + h * base - (amp * h if i % 2 else 0)
            pts.append((S(px), S(py)))
        pts.append((S(x + w), S(gy)))
        d.polygon(pts, fill=col)
    # mine headframe (large)
    hx, hy = x + w * 0.64, gy - h * 0.62
    d.line([(S(hx - 17), S(gy - h * 0.16)), (S(hx), S(hy))], fill=(44, 38, 34, 255), width=S(3.2))
    d.line([(S(hx + 17), S(gy - h * 0.16)), (S(hx), S(hy))], fill=(44, 38, 34, 255), width=S(3.2))
    d.line([(S(hx - 12), S(hy + h * 0.18)), (S(hx + 12), S(hy + h * 0.18))], fill=(44, 38, 34, 255), width=S(2.4))
    d.line([(S(hx - 14), S(gy - h * 0.3)), (S(hx + 14), S(gy - h * 0.3))], fill=(44, 38, 34, 255), width=S(2.4))
    d.ellipse([S(hx - 5), S(hy - 5), S(hx + 5), S(hy + 5)], fill=(44, 38, 34, 255))
    d.line([(S(hx), S(hy)), (S(hx - w * 0.2), S(gy - h * 0.2))], fill=(44, 38, 34, 200), width=S(1.4))
    # trucks + dust (larger)
    for i, tx in enumerate([x + w * 0.08, x + w * 0.26, x + w * 0.8]):
        ty = gy - h * 0.2
        d.rectangle([S(tx), S(ty), S(tx + 30), S(ty + 10)], fill=(66, 62, 58, 255))
        d.rectangle([S(tx + 21), S(ty - 7), S(tx + 31), S(ty + 3)], fill=(84, 80, 76, 255))
        d.rectangle([S(tx + 24), S(ty - 5), S(tx + 29), S(ty - 1)], fill=(170, 200, 225, 255))
        for wx in (tx + 6, tx + 23):
            d.ellipse([S(wx - 4), S(ty + 8), S(wx + 4), S(ty + 16)], fill=(28, 28, 28, 255))
        smoke(d, tx - 5, ty + 5, 5, 6, 20 + i, dark=150, alpha=95)
    # smoke column from camp
    smoke(d, x + w * 0.44, gy - h * 0.3, 6, 11, 14, dark=80, alpha=150)
    flame(d, x + w * 0.44, gy - h * 0.28, 10, h * 0.2, seed=8)
    # tents
    for tx in (x + w * 0.36, x + w * 0.5):
        d.polygon([(S(tx - 9), S(gy - h * 0.14)), (S(tx), S(gy - h * 0.26)), (S(tx + 9), S(gy - h * 0.14))], fill=(110, 100, 84, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_fujian(img, box):
    x, y, w, h = box
    vgrad(img, box, (26, 28, 40), (52, 46, 52))
    ov, d = overlay(img)
    gy = y + h
    # mountain silhouette
    d.polygon([(S(x), S(gy)), (S(x + w * 0.2), S(y + h * 0.18)), (S(x + w * 0.45), S(y + h * 0.34)),
               (S(x + w * 0.7), S(y + h * 0.14)), (S(x + w), S(y + h * 0.3)), (S(x + w), S(gy))], fill=(38, 40, 50, 255))
    # tunnel mouth
    tx, tw2, th = x + w * 0.3, w * 0.42, h * 0.58
    d.pieslice([S(tx), S(gy - th), S(tx + tw2), S(gy - th + tw2 * 0.62)], 180, 360, fill=(8, 8, 12, 255))
    d.rectangle([S(tx), S(gy - th + tw2 * 0.31), S(tx + tw2), S(gy)], fill=(8, 8, 12, 255))
    d.arc([S(tx), S(gy - th), S(tx + tw2), S(gy - th + tw2 * 0.62)], 180, 360, fill=(120, 118, 124, 255), width=S(3))
    # bus silhouette in mouth + flames
    bx, by = tx + tw2 * 0.2, gy - h * 0.22
    d.rounded_rectangle([S(bx), S(by), S(bx + tw2 * 0.6), S(by + h * 0.18)], radius=S(3), fill=(20, 20, 26, 255))
    for i in range(4):
        d.rectangle([S(bx + 5 + i * tw2 * 0.14), S(by + 3), S(bx + 11 + i * tw2 * 0.14), S(by + 9)], fill=(120, 130, 150, 255))
    flame(d, tx + tw2 * 0.5, gy - h * 0.14, tw2 * 0.42, h * 0.42, seed=6)
    flame(d, tx + tw2 * 0.8, gy - h * 0.12, tw2 * 0.26, h * 0.3, seed=9)
    flame(d, tx + tw2 * 0.26, gy - h * 0.12, tw2 * 0.2, h * 0.24, seed=12)
    smoke(d, tx + tw2 * 0.5, gy - th * 0.82, 7, 12, 17, dark=40, alpha=170)
    # road + rescue lights
    d.rectangle([S(x), S(gy - h * 0.08), S(x + w), S(gy)], fill=(30, 30, 36, 255))
    for i in range(6):
        d.rectangle([S(x + 6 + i * w / 6), S(gy - h * 0.045), S(x + 16 + i * w / 6), S(gy - h * 0.03)], fill=(230, 220, 170, 255))
    for lx, lc in [(x + w * 0.12, (240, 60, 60)), (x + w * 0.88, (80, 140, 250))]:
        d.ellipse([S(lx - 5), S(gy - h * 0.2), S(lx + 5), S(gy - h * 0.2 + 10)], fill=lc + (255,))
        d.ellipse([S(lx - 12), S(gy - h * 0.2 - 7), S(lx + 12), S(gy - h * 0.2 + 17)], fill=lc + (60,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_houthi(img, box):
    x, y, w, h = box
    vgrad(img, box, (250, 214, 160), (250, 240, 210))
    ov, d = overlay(img)
    gy = y + h
    sy = y + h * 0.58
    # sea
    d.rectangle([S(x), S(sy), S(x + w), S(gy)], fill=(52, 110, 150, 255))
    waves(d, x, sy + 3, w, 3, (170, 210, 235, 200), seed=2)
    # pier + cranes
    d.rectangle([S(x + w * 0.52), S(sy - 4), S(x + w), S(sy + 3)], fill=(110, 100, 90, 255))
    for cx in (x + w * 0.62, x + w * 0.84):
        d.rectangle([S(cx), S(sy - h * 0.34), S(cx + 3), S(sy)], fill=(70, 66, 62, 255))
        d.line([(S(cx), S(sy - h * 0.34)), (S(cx + 20), S(sy - h * 0.4))], fill=(70, 66, 62, 255), width=S(2.4))
        d.line([(S(cx + 20), S(sy - h * 0.4)), (S(cx + 20), S(sy - h * 0.2))], fill=(70, 66, 62, 255), width=S(1.4))
    # cargo ship
    shx, shy = x + w * 0.08, sy - h * 0.1
    d.polygon([(S(shx), S(shy)), (S(shx + w * 0.34), S(shy)), (S(shx + w * 0.3), S(shy + h * 0.12)), (S(shx + 6), S(shy + h * 0.12))], fill=(60, 64, 76, 255))
    for i, cc in enumerate([(200, 90, 60), (60, 120, 180), (90, 160, 90), (220, 170, 60)]):
        d.rectangle([S(shx + 6 + i * w * 0.07), S(shy - 8), S(shx + 6 + (i + 1) * w * 0.07 - 2), S(shy)], fill=cc + (255,))
    # incoming missile + intercept burst
    arc_trail(d, (x + w * 0.04, y + h * 0.06), (x + w * 0.66, sy - h * 0.18), h * 0.1, (220, 90, 40, 230), 2.0)
    bx, by = x + w * 0.66, sy - h * 0.18
    for i in range(10):
        a = i * math.pi / 5
        d.line([(S(bx), S(by)), (S(bx + math.cos(a) * 11), S(by + math.sin(a) * 11))], fill=(250, 180, 60, 255), width=S(2))
    d.ellipse([S(bx - 4), S(by - 4), S(bx + 4), S(by + 4)], fill=(255, 230, 150, 255))
    # pier hit smoke
    smoke(d, x + w * 0.9, sy - 6, 5, 8, 12, dark=90, alpha=150)
    flame(d, x + w * 0.9, sy - 4, 9, h * 0.18, seed=4)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_tianwen(img, box):
    x, y, w, h = box
    vgrad(img, box, (6, 8, 22), (16, 20, 44))
    ov, d = overlay(img)
    stars(d, box, 90, seed=8)
    # asteroid
    ax, ay, ar = x + w * 0.62, y + h * 0.58, w * 0.2
    rnd = random.Random(3)
    pts = []
    for i in range(14):
        a = i * math.pi / 7
        rr = ar * rnd.uniform(0.78, 1.05)
        pts.append((S(ax + math.cos(a) * rr * 1.25), S(ay + math.sin(a) * rr * 0.72)))
    d.polygon(pts, fill=(150, 138, 124, 255))
    for cx, cy, cr in [(ax - ar * 0.4, ay - 4, 5), (ax + ar * 0.3, ay + 5, 7), (ax + ar * 0.05, ay - 9, 3.5)]:
        d.ellipse([S(cx - cr), S(cy - cr * 0.7), S(cx + cr), S(cy + cr * 0.7)], fill=(110, 100, 88, 255))
        d.arc([S(cx - cr), S(cy - cr * 0.7), S(cx + cr), S(cy + cr * 0.7)], 200, 340, fill=(190, 178, 160, 255), width=S(1.4))
    # probe body + panels + sampling arm
    px, py = x + w * 0.24, y + h * 0.3
    d.rectangle([S(px - 26), S(py - 5), S(px - 8), S(py + 5)], fill=(70, 110, 190, 255))
    d.rectangle([S(px + 8), S(py - 5), S(px + 26), S(py + 5)], fill=(70, 110, 190, 255))
    for gx in (-22, -16, 12, 18):
        d.line([(S(px + gx), S(py - 5)), (S(px + gx), S(py + 5))], fill=(40, 70, 140, 255), width=S(1))
    d.rounded_rectangle([S(px - 8), S(py - 8), S(px + 8), S(py + 8)], radius=S(3), fill=(215, 190, 120, 255))
    d.ellipse([S(px - 3), S(py - 3), S(px + 3), S(py + 3)], fill=(90, 80, 60, 255))
    # arm to asteroid surface + sample sparkle
    txp, typ = ax - ar * 0.7, ay - ar * 0.4
    d.line([(S(px + 6), S(py + 6)), (S((px + txp) / 2), S((py + typ) / 2 + 8)), (S(txp), S(typ))], fill=(220, 220, 228, 255), width=S(2.4))
    for i in range(8):
        a = i * math.pi / 4
        d.line([(S(txp), S(typ)), (S(txp + math.cos(a) * 7), S(typ + math.sin(a) * 7))], fill=(255, 225, 140, 255), width=S(1.6))
    # earth dot
    ex, ey = x + w * 0.88, y + h * 0.18
    d.ellipse([S(ex - 6), S(ey - 6), S(ex + 6), S(ey + 6)], fill=(90, 150, 230, 255))
    d.arc([S(ex - 6), S(ey - 6), S(ex + 6), S(ey + 6)], 40, 200, fill=(120, 200, 140, 255), width=S(2.4))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_bitcoin(img, box):
    x, y, w, h = box
    vgrad(img, box, (14, 16, 28), (24, 26, 40))
    ov, d = overlay(img)
    # grid
    for i in range(1, 5):
        yy = y + h * i / 5
        d.line([(S(x + 6), S(yy)), (S(x + w - 6), S(yy))], fill=(70, 76, 100, 160), width=S(1))
    for i in range(1, 6):
        xx = x + w * i / 6
        d.line([(S(xx), S(y + 5)), (S(xx), S(y + h - 5))], fill=(70, 76, 100, 120), width=S(1))
    # crashing line with area fill
    pts = [(0.04, 0.3), (0.16, 0.24), (0.28, 0.34), (0.4, 0.3), (0.52, 0.48), (0.62, 0.44),
           (0.72, 0.66), (0.82, 0.62), (0.9, 0.8), (0.97, 0.86)]
    xy = [(x + w * a, y + h * b) for a, b in pts]
    area = [(S(px), S(py)) for px, py in xy] + [(S(x + w * 0.97), S(y + h - 4)), (S(x + w * 0.04), S(y + h - 4))]
    d.polygon(area, fill=(200, 50, 50, 70))
    d.line([(S(px), S(py)) for px, py in xy], fill=(240, 80, 70, 255), width=S(2.6))
    for px, py in xy:
        d.ellipse([S(px - 2.2), S(py - 2.2), S(px + 2.2), S(py + 2.2)], fill=(255, 160, 140, 255))
    # down arrow
    axp, ayp = xy[-1]
    d.polygon([(S(axp - 7), S(ayp - 3)), (S(axp + 2), S(ayp + 3)), (S(axp - 3), S(ayp - 9))], fill=(240, 80, 70, 255))
    # coin
    cx, cy, cr = x + w * 0.24, y + h * 0.68, h * 0.21
    d.ellipse([S(cx - cr), S(cy - cr), S(cx + cr), S(cy + cr)], fill=(247, 180, 40, 255), outline=(190, 130, 20, 255), width=S(2.4))
    d.ellipse([S(cx - cr * 0.78), S(cy - cr * 0.78), S(cx + cr * 0.78), S(cy + cr * 0.78)], outline=(255, 220, 120, 255), width=S(1.6))
    f = F("sans-b", 15)
    tw = d.textlength("B", font=f)
    d.text((S(cx) - tw / 2, S(cy - 9)), "B", font=f, fill=(140, 90, 10, 255))
    d.line([(S(cx - 1.5), S(cy - 11)), (S(cx - 1.5), S(cy + 11))], fill=(140, 90, 10, 255), width=S(1.6))
    d.line([(S(cx + 2.5), S(cy - 11)), (S(cx + 2.5), S(cy + 11))], fill=(140, 90, 10, 255), width=S(1.6))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_hormuz(img, box):
    x, y, w, h = box
    vgrad(img, box, (246, 206, 150), (252, 238, 204))
    ov, d = overlay(img)
    gy = y + h
    sy = y + h * 0.52
    # headlands
    d.polygon([(S(x), S(sy + 6)), (S(x + w * 0.34), S(sy - h * 0.2)), (S(x + w * 0.44), S(sy + 6))], fill=(196, 160, 110, 255))
    d.polygon([(S(x + w), S(sy + 6)), (S(x + w * 0.72), S(sy - h * 0.16)), (S(x + w * 0.6), S(sy + 6))], fill=(186, 148, 100, 255))
    # sea
    d.rectangle([S(x), S(sy + 4), S(x + w), S(gy)], fill=(56, 116, 156, 255))
    waves(d, x, sy + 9, w, 3, (175, 215, 240, 200), seed=9)
    # burning tanker
    tx, ty = x + w * 0.3, sy + h * 0.08
    d.polygon([(S(tx), S(ty)), (S(tx + w * 0.4), S(ty)), (S(tx + w * 0.36), S(ty + h * 0.14)), (S(tx + 6), S(ty + h * 0.14))], fill=(52, 56, 68, 255))
    d.rectangle([S(tx + w * 0.3), S(ty - h * 0.14), S(tx + w * 0.38), S(ty)], fill=(220, 224, 230, 255))
    for i in range(3):
        d.rectangle([S(tx + 8 + i * w * 0.09), S(ty - 5), S(tx + 14 + i * w * 0.09), S(ty)], fill=(140, 146, 156, 255))
    flame(d, tx + w * 0.14, ty - 2, w * 0.13, h * 0.4, seed=7)
    flame(d, tx + w * 0.25, ty - 2, w * 0.09, h * 0.27, seed=10)
    smoke(d, tx + w * 0.16, ty - h * 0.2, 7, 13, 21, dark=66, alpha=165)
    # second tanker far
    fx2, fy2 = x + w * 0.78, sy + h * 0.16
    d.polygon([(S(fx2), S(fy2)), (S(fx2 + w * 0.18), S(fy2)), (S(fx2 + w * 0.16), S(fy2 + 6)), (S(fx2 + 3), S(fy2 + 6))], fill=(70, 76, 90, 255))
    d.rectangle([S(fx2 + w * 0.13), S(fy2 - 6), S(fx2 + w * 0.17), S(fy2)], fill=(220, 224, 230, 255))
    # sun haze
    d.ellipse([S(x + w * 0.06), S(y + h * 0.06), S(x + w * 0.06 + 22), S(y + h * 0.06 + 22)], fill=(252, 205, 105, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_hadjar(img, box):
    x, y, w, h = box
    vgrad(img, box, (10, 14, 34), (26, 30, 58))
    ov, d = overlay(img)
    gy = y + h
    stars(d, (x, y, w, h * 0.4), 26, seed=13)
    # floodlight towers
    for fx in (x + w * 0.1, x + w * 0.9):
        d.rectangle([S(fx - 1.4), S(y + h * 0.08), S(fx + 1.4), S(gy - h * 0.3)], fill=(190, 196, 208, 255))
        for i in range(3):
            d.ellipse([S(fx - 8 + i * 6.5), S(y + h * 0.05), S(fx - 3 + i * 6.5), S(y + h * 0.05 + 5.5)], fill=(255, 250, 215, 255))
        d.polygon([(S(fx), S(y + h * 0.1)), (S(fx + (w * 0.26 if fx < x + w / 2 else -w * 0.26)), S(gy - h * 0.22)),
                   (S(fx + (w * 0.08 if fx < x + w / 2 else -w * 0.08)), S(gy - h * 0.22))], fill=(255, 244, 190, 40))
    # track
    ty = gy - h * 0.3
    d.rectangle([S(x), S(ty), S(x + w), S(gy)], fill=(44, 46, 56, 255))
    for i in range(7):
        d.rectangle([S(x + 8 + i * w / 7), S(ty + h * 0.13), S(x + 26 + i * w / 7), S(ty + h * 0.16)], fill=(240, 240, 240, 255))
    # kerb
    for i in range(10):
        c = (210, 50, 50, 255) if i % 2 == 0 else (240, 240, 240, 255)
        d.rectangle([S(x + i * w / 10), S(ty), S(x + (i + 1) * w / 10), S(ty + 4)], fill=c)
    # F1 car silhouette (side profile, low wedge)
    cx, cy = x + w * 0.22, ty + h * 0.06
    u = w / 200
    v = h / 100
    body = [(6, 16), (22, 13), (40, 10), (58, 6), (70, 2), (78, -3), (88, -4), (96, 0), (112, 3),
            (132, 5), (152, 8), (168, 11), (170, 15), (156, 17), (138, 17), (120, 17), (96, 17), (70, 17), (44, 17), (22, 17)]
    d.polygon([(S(cx + px * u), S(cy + py * v)) for px, py in body], fill=(36, 90, 200, 255))
    # nose + front wing
    d.polygon([(S(cx + 150 * u), S(cy + 8 * v)), (S(cx + 176 * u), S(cy + 13 * v)), (S(cx + 176 * u), S(cy + 17 * v)), (S(cx + 152 * u), S(cy + 15 * v))], fill=(30, 70, 170, 255))
    d.rectangle([S(cx + 162 * u), S(cy + 15 * v), S(cx + 182 * u), S(cy + 18 * v)], fill=(24, 28, 38, 255))
    # halo + driver helmet
    d.arc([S(cx + 74 * u), S(cy - 9 * v), S(cx + 96 * u), S(cy + 3 * v)], 180, 360, fill=(16, 20, 30, 255), width=S(2.2))
    d.ellipse([S(cx + 80 * u), S(cy - 6 * v), S(cx + 90 * u), S(cy + 1 * v)], fill=(250, 205, 60, 255))
    # rear wing
    d.rectangle([S(cx + 2 * u), S(cy - 6 * v), S(cx + 5 * u), S(cy + 10 * v)], fill=(24, 28, 38, 255))
    d.rectangle([S(cx - 2 * u), S(cy - 10 * v), S(cx + 16 * u), S(cy - 6 * v)], fill=(30, 70, 170, 255))
    # wheels
    for wx in (cx + 34 * u, cx + 138 * u):
        d.ellipse([S(wx - 6.5), S(cy + 9 * v), S(wx + 6.5), S(cy + 9 * v + 13)], fill=(16, 16, 20, 255))
        d.ellipse([S(wx - 2.6), S(cy + 9 * v + 3.9), S(wx + 2.6), S(cy + 9 * v + 9.1)], fill=(160, 166, 176, 255))
    # speed lines
    for i in range(5):
        ly = cy - 6 + i * 5
        d.line([(S(cx - 26 - i * 4), S(ly)), (S(cx - 4), S(ly))], fill=(160, 200, 255, 170), width=S(1.6))
    # chequered flag corner
    fx3, fy3 = x + w * 0.82, y + h * 0.16
    for r in range(3):
        for c in range(5):
            col = (20, 20, 24, 255) if (r + c) % 2 == 0 else (245, 245, 245, 255)
            d.rectangle([S(fx3 + c * 5), S(fy3 + r * 5 + math.sin(c) * 1.2), S(fx3 + c * 5 + 5), S(fy3 + r * 5 + 5 + math.sin(c) * 1.2)], fill=col)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_doha(img, box):
    x, y, w, h = box
    vgrad(img, box, (52, 44, 96), (240, 170, 110))
    ov, d = overlay(img)
    gy = y + h
    sy = y + h * 0.66
    # skyline
    towers = [(0.04, 0.34, 0.3), (0.12, 0.2, 0.48), (0.2, 0.26, 0.38), (0.3, 0.16, 0.56), (0.4, 0.3, 0.42),
              (0.52, 0.18, 0.5), (0.62, 0.24, 0.34), (0.72, 0.16, 0.44), (0.82, 0.22, 0.3), (0.92, 0.14, 0.4)]
    for i, (tx, tw2, th) in enumerate(towers):
        building(d, x + w * tx, sy + 4, w * tw2 * 0.5, h * th, (44, 46, 74), 40 + i, lit=0.55)
    # flags row
    flag_cols = [(200, 40, 50), (250, 250, 250), (40, 120, 70), (250, 200, 60), (60, 110, 200), (140, 30, 60)]
    for i, fc in enumerate(flag_cols):
        fx = x + w * 0.14 + i * w * 0.13
        fy = sy - h * 0.14
        d.rectangle([S(fx), S(fy), S(fx + 1.6), S(sy + 2)], fill=(60, 60, 66, 255))
        d.polygon([(S(fx + 1.6), S(fy)), (S(fx + 13), S(fy + 2.5)), (S(fx + 1.6), S(fy + 6))], fill=fc + (255,))
    # water + dhow
    d.rectangle([S(x), S(sy + 4), S(x + w), S(gy)], fill=(40, 90, 130, 255))
    waves(d, x, sy + 8, w, 2, (150, 200, 230, 180), seed=4)
    for i, tx in enumerate([x + w * 0.2, x + w * 0.55]):
        ty = sy + h * 0.12
        d.polygon([(S(tx), S(ty)), (S(tx + 30), S(ty)), (S(tx + 24), S(ty + 6)), (S(tx + 5), S(ty + 6))], fill=(70, 52, 36, 255))
        d.polygon([(S(tx + 14), S(ty - 16)), (S(tx + 14), S(ty)), (S(tx + 28), S(ty))], fill=(248, 244, 230, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def sc_gaza(img, box):
    x, y, w, h = box
    vgrad(img, box, (120, 128, 140), (176, 180, 184))
    ov, d = overlay(img)
    gy = y + h
    # distant skyline silhouettes
    for i, (bx, bw, bh) in enumerate([(0.02, 0.1, 0.2), (0.16, 0.08, 0.26), (0.78, 0.09, 0.22), (0.9, 0.08, 0.3)]):
        d.rectangle([S(x + w * bx), S(y + h * 0.4 - h * bh), S(x + w * (bx + bw)), S(y + h * 0.4)], fill=(96, 100, 108, 255))
    # tent rows with perspective
    rows = [(0.34, 7, 13), (0.52, 6, 18), (0.72, 5, 24)]
    for ri, (ry, n, tw2) in enumerate(rows):
        for i in range(n):
            tx = x + w * 0.06 + i * (w * 0.88 / n) + (6 if ri % 2 else 0)
            ty = y + h * ry
            th = tw2 * 0.62
            d.polygon([(S(tx - tw2 / 2), S(ty + th)), (S(tx), S(ty)), (S(tx + tw2 / 2), S(ty + th))], fill=(238, 236, 228, 255))
            d.polygon([(S(tx), S(ty)), (S(tx + tw2 / 2), S(ty + th)), (S(tx + tw2 * 0.18), S(ty + th))], fill=(206, 202, 192, 255))
            d.polygon([(S(tx - 2.4), S(ty + th)), (S(tx), S(ty + th * 0.45)), (S(tx + 2.4), S(ty + th))], fill=(90, 88, 84, 255))
    # puddles
    rnd = random.Random(15)
    for _ in range(10):
        px = x + rnd.uniform(w * 0.05, w * 0.95)
        py = gy - rnd.uniform(2, h * 0.14)
        pw = rnd.uniform(10, 26)
        d.ellipse([S(px - pw / 2), S(py - 2.4), S(px + pw / 2), S(py + 2.4)], fill=(150, 175, 200, 190))
    # rain + figures with umbrella
    rain(d, box, 110, seed=19)
    ux, uy = x + w * 0.8, gy - h * 0.2
    d.pieslice([S(ux - 13), S(uy - 16), S(ux + 13), S(uy + 6)], 180, 360, fill=(50, 60, 90, 255))
    person(d, ux, gy - 2, h * 0.22, (44, 46, 54, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


SCENES = {
    "ukraine": sc_ukraine, "gambia": sc_gambia, "forthood": sc_forthood,
    "chelsea": sc_chelsea, "rekodiq": sc_rekodiq, "fujian": sc_fujian,
    "houthi": sc_houthi, "tianwen": sc_tianwen, "bitcoin": sc_bitcoin,
    "hormuz": sc_hormuz, "hadjar": sc_hadjar, "doha": sc_doha, "gaza": sc_gaza,
}

# ---------- world map (simplified continents, equirectangular) ----------

CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-70, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 38), (-76, 34), (-80, 31),
     (-81, 25), (-84, 29), (-89, 29), (-94, 29), (-97, 26), (-97, 22), (-94, 17), (-87, 15),
     (-83, 9), (-79, 9), (-83, 13), (-90, 14), (-95, 16), (-97, 17), (-102, 18), (-105, 20),
     (-108, 23), (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 42), (-124, 47),
     (-130, 54), (-140, 60), (-152, 58), (-158, 56), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8), (-39, -13),
     (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41), (-65, -45), (-67, -50),
     (-68, -54), (-71, -54), (-73, -46), (-73, -37), (-71, -30), (-70, -22), (-70, -18),
     (-75, -15), (-77, -12), (-80, -5), (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 27), (36, 22),
     (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (50, 15), (48, 10), (44, 0), (41, -4),
     (40, -10), (39, -18), (36, -22), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27),
     (13, -18), (12, -10), (13, -5), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8),
     (-16, 12), (-17, 15), (-16, 21), (-13, 27), (-10, 31)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (0, 50), (2, 51), (5, 53), (8, 55), (8, 57),
     (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (25, 66), (20, 64),
     (18, 60), (12, 59), (10, 59), (5, 58), (5, 61), (8, 63), (12, 66), (16, 68), (22, 70),
     (28, 71), (35, 68), (40, 67), (44, 66), (48, 68), (55, 68), (60, 69), (55, 65), (50, 60),
     (48, 55), (45, 50), (40, 47), (35, 46), (32, 46), (28, 45), (24, 42), (23, 40), (22, 37),
     (19, 40), (18, 40), (16, 38), (16, 40), (14, 42), (12, 44), (10, 44), (8, 44), (6, 43),
     (3, 42), (3, 39), (0, 38), (-2, 37), (-5, 36), (-9, 37), (-9, 43)],
    # Asia
    [(48, 68), (60, 69), (70, 72), (85, 73), (100, 77), (110, 74), (125, 72), (140, 72),
     (155, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50), (142, 50), (140, 42),
     (135, 35), (129, 33), (122, 30), (120, 25), (112, 22), (108, 18), (109, 12), (104, 9),
     (100, 7), (98, 10), (95, 16), (92, 16), (91, 22), (88, 22), (86, 20), (80, 15), (77, 8),
     (73, 16), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26), (56, 27), (52, 26), (50, 24),
     (55, 24), (58, 22), (59, 22), (55, 17), (52, 15), (45, 12), (43, 12), (40, 15), (38, 20),
     (36, 24), (35, 28), (36, 31), (34, 31), (36, 36), (36, 42), (40, 47), (45, 50), (48, 55),
     (50, 60), (55, 65)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (147, -38), (150, -37), (153, -30),
     (153, -26), (151, -24), (149, -20), (146, -19), (143, -15), (142, -11), (142, -13),
     (141, -17), (140, -18), (136, -15), (135, -12), (132, -11), (129, -14), (126, -14),
     (122, -17), (118, -20), (114, -21)],
]

PINS = {
    1: (31, 49), 2: (-15.5, 13.4), 3: (-97.7, 31.1), 4: (-0.1, 51.5),
    5: (61.8, 29.2), 6: (118, 26.1), 7: (45, 24), 8: (116, 40),
    9: (-74, 40.7), 10: (56.5, 26.5), 11: (54.4, 24.4), 12: (51.5, 25.3), 13: (34.3, 31.4),
}


def draw_map(d, box):
    x, y, w, h = box
    d.rectangle([S(x), S(y), S(x + w), S(y + h)], fill=(24, 52, 92))
    lon0, lon1, lat0, lat1 = -170, 185, 78, -58

    def proj(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w, y + (lat0 - lat) / (lat0 - lat1) * h)

    for poly in CONTINENTS:
        pts = [(S(px), S(py)) for px, py in (proj(lon, lat) for lon, lat in poly)]
        d.polygon(pts, fill=(222, 206, 160), outline=(160, 142, 96), width=S(1))
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = proj(lon, 0)
        d.line([(S(gx), S(y)), (S(gx), S(y + h))], fill=(70, 110, 160), width=S(0.7))
    for lat in range(-45, 76, 15):
        _, gy2 = proj(0, lat)
        d.line([(S(x), S(gy2)), (S(x + w), S(gy2))], fill=(70, 110, 160), width=S(0.7))
    offsets = {5: (5, -4), 7: (-6, 3), 10: (4, -6), 11: (6, 5), 12: (-5, -5), 13: (-5, 2)}
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        if n in offsets:
            d.ellipse([S(px - 1.6), S(py - 1.6), S(px + 1.6), S(py + 1.6)], fill=(255, 255, 255))
            px += offsets[n][0]
            py += offsets[n][1]
        r = 7
        d.ellipse([S(px - r), S(py - r), S(px + r), S(py + r)], fill=RED2, outline=(255, 255, 255), width=S(1.2))
        f = F("sans-b", 8)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((S(px) - tw / 2, S(py - 5.2)), t, font=f, fill=(255, 255, 255))


# ---------- page layout ----------

CHIP_COLS = {
    "CONFIRMED": (28, 120, 70), "COUNTING": (110, 60, 140), "FINAL": RED,
    "SAT UPDATE": (176, 96, 20), "OFFICIAL": (18, 110, 110), "CLAIM": (150, 40, 40),
    "TODAY": (110, 60, 140), "REPORTED": (150, 96, 24),
}

CARDS = [
    dict(n=1, scene="ukraine", tag="12 KILLED", kicker="UKRAINE · WAR",
         head="Strikes kill 12; Kaniv dam hit",
         body="123 drones, 25 cruise missiles overnight; ballistics hit Kyiv + Kaniv. All-day outage schedules in most regions.",
         why="Winter grid strain deepens as nuclear cooling safety relies on emergency diesels.",
         src="Reuters · Al Jazeera", chip="CONFIRMED"),
    dict(n=2, scene="gambia", tag="COUNTING", kicker="THE GAMBIA · ELECTION",
         head="Marbles in: Gambia counts through the night",
         body="Polls closed 17:00 GMT; 1,146,474 registered, 1,773 stations. Result due Sunday night.",
         why="Ten years after Jammeh fell, is a third term still a choice?",
         src="AP · Reuters · IEC", chip="COUNTING"),
    dict(n=3, scene="forthood", tag="13:17 CT", kicker="UNITED STATES · JUSTICE",
         head="Fort Hood execution carried out",
         body="Nidal Hasan, who killed 13 in 2009, was executed at 13:17 CT before ~55 witnesses.",
         why="First US military execution since 1961; first firing squad since 1945.",
         src="AP · Reuters · US Army", chip="CONFIRMED"),
    dict(n=4, scene="chelsea", tag="FULL TIME 3-0", kicker="ENGLAND · FOOTBALL",
         head="Chelsea 3-0 Liverpool: rout by full time",
         body="Caicedo 17', Barcola red 60', Emegha 82', Estevao 87'. Shots 23-9 · on target 10-2.",
         why="Alonso beats his old club; title race tilts.",
         src="Liverpool FC · Opta · Sky Sports", chip="FINAL"),
    dict(n=5, scene="rekodiq", tag="SIEGE ENDED", kicker="PAKISTAN · SECURITY",
         head="Reko Diq siege ends Saturday night",
         body="7 gunmen killed, 8 hostages murdered; 1,000+ evacuated from the mine site.",
         why="Final Saturday-night count replaces daytime toll.",
         src="AP · Balochistan govt", chip="CONFIRMED"),
    dict(n=6, scene="fujian", tag="26 DEAD", kicker="CHINA · DISASTER",
         head="Fujian toll confirmed Saturday: 26",
         body="Fri 23:50 fire trapped a bus; Sat: 5 detained, State Council team leads probe.",
         why="26 = 22 at scene + 4 in hospital, confirmed Sat.",
         src="CCTV · Reuters", chip="SAT UPDATE"),
    dict(n=7, scene="houthi", tag="PIER HIT", kicker="SAUDI · YEMEN WAR",
         head="Houthi missile hits port; strikes back",
         body="Riyadh missile + drones downed; Farasan pier hit, no injuries. Coalition strikes Sanaa Sat night.",
         why="Both directions verified Sat; Sanaa toll not printed.",
         src="Reuters · AP", chip="CONFIRMED"),
    dict(n=8, scene="tianwen", tag="03:59 UTC", kicker="SPACE · CHINA",
         head="Tianwen-2 grabs first asteroid samples",
         body="Contact 03:59 UTC Sat; smallest body ever sampled (~18m).",
         why="Third nation to sample an asteroid.",
         src="CNSA · SpaceNews", chip="OFFICIAL"),
    dict(n=9, scene="bitcoin", tag="$40,833 LOW", kicker="MARKETS · CRYPTO",
         head="Bitcoin crashes to $40,833",
         body="Sat 13:09 UTC low; $3.8B liquidated in 24h. S&P 7,297.07 FRI CLOSE.",
         why="Quantum-crypto fears spark the sell-off.",
         src="Reuters · CoinGlass", chip="CONFIRMED"),
    dict(n=10, scene="hormuz", tag="5 TANKERS?", kicker="HORMUZ · GULF WAR",
         head="Iran claims five tankers ablaze",
         body="IRGC claim unverified; UKMTO: Sat hit off Fujairah 04:56 GMT.",
         why="F-16 fell Fri; cause still disputed (brief 28).",
         src="AP · UKMTO", chip="CLAIM"),
    dict(n=11, scene="hadjar", tag="POLE", kicker="UAE · F1",
         head="Hadjar takes maiden F1 pole",
         body="1:23.956 in Q3; Antonelli +0.117, Verstappen 4th.",
         why="Race Sunday 17:00 local in Abu Dhabi.",
         src="F1 · FIA", chip="CONFIRMED"),
    dict(n=12, scene="doha", tag="126 NATIONS", kicker="QATAR · DIPLOMACY",
         head="Doha Forum opens on 'global trust'",
         body="6,750 participants, 126 countries; Guterres honoured.",
         why="Mediation diplomacy tests itself.",
         src="QNA · AP", chip="TODAY"),
    dict(n=13, scene="gaza", tag="12 CAMPS", kicker="GAZA · HUMANITARIAN",
         head="Storms flood 12 tent camps",
         body="Overnight rain swamped 12 camps, hits 4,000+ people.",
         why="WHO counts 570 meningitis cases.",
         src="Al Jazeera · WHO", chip="REPORTED"),
]

KPIS = [
    ("12", "1", "killed in Ukraine strikes"),
    ("1,146,474", "2", "Gambia voters registered"),
    ("1961", "3", "previous US execution"),
    ("3-0", "4", "Chelsea beat Liverpool, FT"),
    ("26", "6", "Fujian toll confirmed Sat"),
    ("$40,833", "9", "Bitcoin Sat low, Jan-24 low"),
    ("7,297.07", "9", "S&P 500 FRI CLOSE -1.47%"),
]

BRIEFS_L = [
    ("14", "VENEZUELA", "Machado convoy stoned, unhurt", "Reuters"),
    ("15", "GREECE", "Tax portal offline Sat; cyberattack Thu/Fri", "BBC"),
    ("16", "NAURU", "HIV-test rule; WHO pushes back", "AFP"),
    ("17", "INDIA", "SpiceJet pause starts; back 11 Dec", "Reuters"),
    ("18", "CHESS", "Sindarov 5.5-3.5 up; rest day", "FIDE"),
    ("19", "UAE", "Mitsotakis in Abu Dhabi", "Reuters"),
    ("20", "UKRAINE", "Kyiv: N. Pokrovsk held", "mil. briefing"),
    ("21", "LEBANON", "Grenade wounds 3 soldiers", "Al Jazeera"),
]
BRIEFS_R = [
    ("22", "UN", "$2.8bn Horn famine appeal", "UN · AP"),
    ("23", "FAITH", "Hanukkah 2nd candle at sundown", "Calendar"),
    ("24", "UK", "King + tech chiefs: AI principles", "BBC"),
    ("25", "UKRAINE", "Stavropol plant hit claim", "Gen Staff"),
    ("26", "AUSTRALIA", "WBBL final: Sixers v Scorchers", "CA"),
    ("27", "PHILIPPINES", "Duterte defence rests", "MCT"),
    ("28", "HORMUZ", "F-16 pilot stable; cause disputed", "CENTCOM"),
    ("29", "WORLD", "Soil Day + Volunteer Day", "UN"),
]


def card(img, d, c, x, y, w, h, scene_h, head_size, body_size, lead=False):
    d.rounded_rectangle([S(x), S(y), S(x + w), S(y + h)], radius=S(4), fill=PAPER, outline=LINE, width=S(1.2))
    box = (x + 1.5, y + 1.5, w - 3, scene_h)
    SCENES[c["scene"]](img, box)
    d = ImageDraw.Draw(img)
    num_badge(d, x + 13, y + 13, c["n"])
    scene_tag(d, x + w - 6, y + 6, c["tag"])
    tx = x + 8
    tw = w - 16
    yy = y + scene_h + 5
    d.text((S(tx), S(yy)), c["kicker"], font=F("sans-b", 8.5 if not lead else 9.5), fill=RED)
    yy += 13 if lead else 12
    yy = fit_text(d, tx, yy, c["head"], "serif-b", head_size, tw, INK, 2, lh=1.08)
    yy += 2
    yy = fit_text(d, tx, yy, c["body"], "sans", body_size, tw, (40, 40, 40), 3, lh=1.14)
    yy += 3
    why_top = yy
    yy = fit_text(d, tx + 6, yy, "WHY: " + c["why"], "sans-i", body_size - 0.7, tw - 6, (70, 62, 50), 2, lh=1.12)
    d.rectangle([S(tx), S(why_top), S(tx + 2.4), S(yy - 1)], fill=RED2)
    # source + chip pinned to card bottom
    sy = y + h - 19
    fit_text(d, tx, sy, c["src"], "sans", 8, tw - 86, GREY, 1, lh=1.0)
    chip(d, x + w - 7, sy - 1, c["chip"], CHIP_COLS[c["chip"]], size=8, align="right")


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 14
    CW = 1024 - 2 * M

    # masthead
    d.rectangle([0, 0, W, S(98)], fill=NAVY)
    d.text((S(M), S(7)), "THE WORLD IN ONE DAY", font=F("sans-b", 10), fill=GOLD)
    rt = "29 DATED STORIES · SUNDAY-MORNING EDITION · ALL 5 DEC 2026"
    tw = d.textlength(rt, font=F("sans-b", 10))
    d.text((S(1024 - M) - tw, S(7)), rt, font=F("sans-b", 10), fill=(235, 232, 222))
    title = "Saturday 5 December 2026"
    tf = F("serif-b", 48)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, S(18)), title, font=tf, fill=(255, 255, 255))
    strap = "SATURDAY, SETTLED — 12 killed in Ukraine · Chelsea 3-0 FINAL · Bitcoin $40,833 low · Fort Hood execution carried out"
    sf = F("sans-b", 12.5)
    tw = d.textlength(strap, font=sf)
    d.text(((W - tw) / 2, S(76)), strap, font=sf, fill=(250, 205, 90))

    # KPI strip
    ky = 104
    kw = CW / 7
    for i, (num, ref, lab) in enumerate(KPIS):
        kx = M + i * kw
        if i:
            d.line([(S(kx), S(ky + 2)), (S(kx), S(ky + 34))], fill=LINE, width=S(1))
        nf = F("serif-b", 20)
        d.text((S(kx + 8), S(ky)), num, font=nf, fill=NAVY)
        nw = d.textlength(num, font=nf) / SS
        d.text((S(kx + 10 + nw), S(ky + 1)), ref, font=F("sans-b", 9), fill=RED2)
        fit_text(d, kx + 8, ky + 25, lab, "sans", 8.3, kw - 12, GREY, 2, lh=1.1)
    d.line([(S(M), S(ky + 42)), (S(M + CW), S(ky + 42))], fill=RED2, width=S(1.6))

    # UTC timeline
    ty = ky + 48
    d.rectangle([S(M), S(ty), S(M + CW), S(ty + 17)], fill=(243, 229, 184))
    tl = "SATURDAY IN UTC — 03:59 Tianwen-2 samples · 04:56 tanker hit off Fujairah · 08:00 polls open · 12:30 kick-off · 13:09 BTC low · FT 3-0 · 17:00 polls close · 19:17 Hasan dead"
    fit_text(d, M + 6, ty + 3.5, tl, "sans-b", 9.3, CW - 12, (60, 50, 20), 1, lh=1.0)

    # leads
    ly = ty + 24
    lw = (CW - 20) / 3
    for i in range(3):
        card(img, d, CARDS[i], M + i * (lw + 10), ly, lw, 238, 106, 19, 10.3, lead=True)
        d = ImageDraw.Draw(img)

    # grid rows
    gw = (CW - 32) / 5
    gy1 = ly + 246
    for i in range(5):
        card(img, d, CARDS[3 + i], M + i * (gw + 8), gy1, gw, 186, 62, 13.2, 8.9)
        d = ImageDraw.Draw(img)
    gy2 = gy1 + 194
    for i in range(5):
        card(img, d, CARDS[8 + i], M + i * (gw + 8), gy2, gw, 186, 62, 13.2, 8.9)
        d = ImageDraw.Draw(img)

    # bottom: map + also
    by = gy2 + 194
    d.rounded_rectangle([S(M), S(by), S(M + 338), S(by + 118)], radius=S(4), fill=(24, 52, 92), outline=LINE, width=S(1.2))
    d.text((S(M + 8), S(by + 5)), "WHERE IT HAPPENED — pins match stories 1-13", font=F("sans-b", 9), fill=(255, 255, 255))
    draw_map(d, (M + 6, by + 20, 326, 92))
    d = ImageDraw.Draw(img)

    ax = M + 348
    aw = CW - 348
    d.rounded_rectangle([S(ax), S(by), S(ax + aw), S(by + 118)], radius=S(4), fill=PAPER, outline=LINE, width=S(1.2))
    d.rectangle([S(ax), S(by), S(ax + aw), S(by + 17)], fill=NAVY)
    d.text((S(ax + 8), S(by + 3.5)), "ALSO ON SATURDAY 5 DECEMBER", font=F("sans-b", 9.5), fill=(255, 255, 255))
    rt2 = "16 MORE · ALL SOURCED"
    tw = d.textlength(rt2, font=F("sans-b", 8.5))
    d.text((S(ax + aw - 8) - tw, S(by + 4)), rt2, font=F("sans-b", 8.5), fill=(250, 205, 90))
    colw = aw / 2
    for ci, briefs in enumerate([BRIEFS_L, BRIEFS_R]):
        for ri, (n, reg, txt, src) in enumerate(briefs):
            bx = ax + 8 + ci * colw
            byy = by + 22 + ri * 12
            d.text((S(bx), S(byy)), n, font=F("sans-b", 8.6), fill=RED2)
            fit_text(d, bx + 17, byy, f"{reg} — {txt}", "sans", 8.6, colw - 58, INK, 1, lh=1.0)
            stw = d.textlength(src, font=F("sans", 7.8)) / SS
            d.text((S(bx + colw - 14 - stw), S(byy + 0.5)), src, font=F("sans", 7.8), fill=GREY)

    # date check
    dy = by + 124
    d.rounded_rectangle([S(M), S(dy), S(M + CW), S(dy + 34)], radius=S(3), outline=RED, width=S(1.4))
    fit_text(d, M + 7, dy + 3, "DATE CHECK — NOT 5 DEC: F-16 fell Fri (story 10) · Fujian fire Fri 23:50 (story 6) · Delhi pacts Fri · Sarov Fri · Bolton Fri · Cuba leaflets Fri · payrolls Fri · RBI Fri · Sydney 41C peak Fri",
             "sans-b", 8.8, CW - 14, (120, 30, 30), 1, lh=1.0)
    fit_text(d, M + 7, dy + 19, "EXCLUDED (OLDER): Mauritania boat 1 Dec · children returned 3 Dec · Malang developments 1-2 Dec · lenacapavir 25 Nov · Nauru rule effective 1 Dec · Greece attack detected Thu/Fri",
             "sans", 8.8, CW - 14, (90, 60, 40), 1, lh=1.0)

    # footer
    fy = dy + 39
    fit_text(d, M, fy, "Every story above happened, was set for, or was first confirmed on Sat 5 Dec 2026 — or is labelled with its real date. Scenes are illustrations, not photos.",
             "sans-i", 8.6, CW, GREY, 1, lh=1.0)
    hs = "HOW SURE: FINAL result known · COUNTING pending · CONFIRMED 2+ outlets · OFFICIAL gov/agency · REPORTED single-source · CLAIM unverified · TODAY set for 5 Dec · SAT UPDATE Sat development"
    fit_text(d, M, fy + 12, hs, "sans-b", 8.4, CW, NAVY, 1, lh=1.0)

    out = img.resize((1024, 1024), Image.LANCZOS)
    out.save("entry.png")
    print("entry.png written", out.size)


if __name__ == "__main__":
    main()
