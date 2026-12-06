#!/usr/bin/env python3
"""News v2 renderer — news-image-20261205, "Saturday, settled".

Sunday-morning edition of Saturday 5 December 2026: results, not fixtures.
Draws one 2048x2048 newspaper page with Pillow and downscales to the
committed 1024x1024 entry.png. All scenes are original flat illustrations
drawn in code. Every story was date-verified on 6 Dec 2026 (see
STORY_AUDIT.md); non-5-Dec items are named in the DATE CHECK footer.
"""
from PIL import Image, ImageDraw, ImageFont

S = 2048
NAVY = (13, 38, 68)
NAVY2 = (20, 54, 92)
CREAM = (246, 240, 221)
PAPER = (250, 246, 233)
INK = (24, 24, 28)
RED = (176, 36, 36)
GOLD = (232, 184, 64)
GREEN = (28, 120, 70)
PURPLE = (110, 60, 140)
TEAL = (18, 110, 110)
GREY = (105, 105, 105)
LINE = (200, 192, 168)

LIB = "/usr/share/fonts/truetype/liberation/"
def F(name, size):
    return ImageFont.truetype(LIB + name, size)

SERIF_B = "LiberationSerif-Bold.ttf"
SERIF = "LiberationSerif-Regular.ttf"
SERIF_I = "LiberationSerif-Italic.ttf"
SANS_B = "LiberationSans-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"

img = Image.new("RGB", (S, S), CREAM)
d = ImageDraw.Draw(img)

def text_w(txt, font):
    return d.textbbox((0, 0), txt, font=font)[2]

def wrap(txt, font, max_w):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def draw_wrap(x, y, txt, font, max_w, fill, leading=None, max_lines=9):
    leading = leading or int(font.size * 1.22)
    for ln in wrap(txt, font, max_w)[:max_lines]:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

def badge(x, y, n, r=26):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    f = F(SANS_B, 30)
    d.text((x + r - text_w(str(n), f) / 2, y + r - 18), str(n), font=f, fill=(255, 255, 255))

def chip(x, y, label, color):
    f = F(SANS_B, 21)
    w = text_w(label, f) + 22
    d.rounded_rectangle([x, y, x + w, y + 32], 6, fill=color)
    d.text((x + 11, y + 5), label, font=f, fill=(255, 255, 255))
    return w

CHIP_COLORS = {"FINAL": RED, "COUNTING": PURPLE, "CONFIRMED": GREEN,
               "OFFICIAL": TEAL, "TODAY": PURPLE, "FRI CLOSE": (150, 105, 20),
               "SAT UPDATE": (160, 80, 20), "REPORTED": (170, 100, 25),
               "CLAIM": (120, 45, 45)}

def scene_tag(x, y, w, label):
    f = F(SANS_B, 20)
    tw = text_w(label, f) + 18
    d.rectangle([x + w - tw - 8, y + 8, x + w - 8, y + 38], fill=RED)
    d.text((x + w - tw + 1, y + 13), label, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- scenes
def scene_stadium(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 26, 52))
    for i in range(60):
        cx = x + 12 + (i * 37) % (w - 24); cy = y + 14 + (i * 23) % 60
        d.ellipse([cx, cy, cx + 5, cy + 5], fill=(255, 244, 200))
    for fx in (x + 40, x + w - 90):
        d.rectangle([fx, y + 26, fx + 50, y + 52], fill=(240, 240, 230))
        d.polygon([(fx + 8, y + 52), (fx + 42, y + 52), (fx + 70, y + h - 80), (fx - 20, y + h - 80)], fill=(38, 58, 92))
    for i in range(90):
        cx = x + 10 + (i * 29) % (w - 20); cy = y + 170 + (i * 13) % 34
        d.ellipse([cx, cy, cx + 5, cy + 5], fill=(190, 200, 225))
    d.rectangle([x, y + h - 86, x + w, y + h], fill=(30, 120, 55))
    d.line([(x, y + h - 86), (x + w, y + h - 86)], fill=(255, 255, 255), width=3)
    d.ellipse([x + w // 2 - 46, y + h - 122, x + w // 2 + 46, y + h - 50], outline=(255, 255, 255), width=3)
    bw, bh = 300, 96
    bx, by = x + w // 2 - bw // 2, y + 62
    d.rectangle([bx, by, bx + bw, by + bh], fill=(6, 10, 20), outline=GOLD, width=4)
    f1, f2 = F(SANS_B, 44), F(SANS_B, 24)
    d.text((bx + bw // 2 - text_w("CHE 3-0 LIV", f1) / 2, by + 10), "CHE 3-0 LIV", font=f1, fill=GOLD)
    d.text((bx + bw // 2 - text_w("FULL TIME", f2) / 2, by + 60), "FULL TIME", font=f2, fill=(255, 255, 255))

def scene_gambia(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 226, 170))
    d.ellipse([x + w - 130, y + 18, x + w - 56, y + 92], fill=GOLD)
    d.rectangle([x, y + h - 60, x + w, y + h], fill=(196, 140, 70))
    dx, dy, dw, dh = x + w // 2 - 120, y + 60, 240, h - 130
    d.rounded_rectangle([dx, dy, dx + dw, dy + dh], 18, fill=(52, 120, 60))
    d.rectangle([dx, dy + 40, dx + dw, dy + 78], fill=(210, 60, 50))
    d.rectangle([dx, dy + dh - 58, dx + dw, dy + dh - 20], fill=(30, 70, 150))
    d.ellipse([dx + dw // 2 - 30, dy - 8, dx + dw // 2 + 30, dy + 34], fill=(40, 40, 40))
    d.ellipse([dx + dw // 2 - 20, dy - 58, dx + dw // 2 + 20, dy - 18], fill=(245, 245, 245), outline=(60, 60, 60), width=3)
    f = F(SANS_B, 26)
    d.text((dx + dw // 2 - text_w("VOTE", f) / 2, dy + dh // 2 - 14), "VOTE", font=f, fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 150, y + h - 52, x + w // 2 + 150, y + h - 30], fill=(120, 85, 45))
    for i in range(12):
        mx2 = x + w // 2 - 138 + i * 24
        d.ellipse([mx2, y + h - 48, mx2 + 16, y + h - 32], fill=(250, 250, 250), outline=(90, 90, 90), width=2)
    d.text((x + w // 2 - text_w("COUNTING", F(SANS_B, 20)) / 2, y + h - 26), "COUNTING", font=F(SANS_B, 20), fill=(255, 255, 255))
    for i in range(5):
        px = x + 36 + i * 52; py = y + h - 58
        d.ellipse([px, py - 66, px + 30, py - 36], fill=(70, 45, 30))
        d.rectangle([px + 2, py - 38, px + 28, py], fill=[(180, 60, 60), (60, 90, 180), (60, 150, 80), (220, 160, 40), (140, 70, 160)][i])
    for i in range(4):
        px = x + w - 210 + i * 52; py = y + h - 58
        d.ellipse([px, py - 66, px + 30, py - 36], fill=(70, 45, 30))
        d.rectangle([px + 2, py - 38, px + 28, py], fill=[(60, 150, 80), (220, 160, 40), (180, 60, 60), (60, 90, 180)][i])

def scene_forthood(x, y, w, h):
    for i in range(h):
        t = i / h
        d.line([(x, y + i), (x + w, y + i)], fill=(int(250 - 60 * t), int(190 - 60 * t), int(120 + 40 * t)))
    d.ellipse([x + w // 2 - 40, y + h - 168, x + w // 2 + 40, y + h - 88], fill=(255, 224, 140))
    d.rectangle([x, y + h - 58, x + w, y + h], fill=(90, 80, 60))
    gx = x + w // 2
    d.rectangle([gx - 210, y + 62, gx - 156, y + h - 58], fill=(110, 95, 70))
    d.rectangle([gx + 156, y + 62, gx + 210, y + h - 58], fill=(110, 95, 70))
    d.rectangle([gx - 232, y + 34, gx + 232, y + 76], fill=(95, 80, 58))
    f = F(SANS_B, 30)
    d.text((gx - text_w("FORT HOOD", f) / 2, y + 40), "FORT HOOD", font=f, fill=(255, 245, 220))
    d.text((gx - text_w("FIRST SINCE 1961", F(SANS_B, 21)) / 2, y + h - 34), "FIRST SINCE 1961", font=F(SANS_B, 21), fill=(255, 240, 210))
    d.line([(gx - 150, y + 84), (gx - 150, y + h - 58)], fill=(60, 50, 35), width=5)
    d.line([(gx + 150, y + 84), (gx + 150, y + h - 58)], fill=(60, 50, 35), width=5)
    d.line([(gx - 150, y + h - 120), (gx + 150, y + h - 120)], fill=(60, 50, 35), width=4)
    fx = gx + 250
    d.line([(fx, y + 40), (fx, y + h - 58)], fill=(50, 50, 50), width=4)
    d.rectangle([fx, y + 44, fx + 64, y + 84], fill=(170, 40, 50))
    d.rectangle([fx, y + 44, fx + 26, y + 64], fill=(30, 50, 130))

def scene_power(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    px = x + w // 2
    d.line([(px - 70, y + h), (px, y + 18)], fill=GOLD, width=6)
    d.line([(px + 70, y + h), (px, y + 18)], fill=GOLD, width=6)
    d.line([(px - 46, y + 60), (px + 46, y + 60)], fill=GOLD, width=5)
    d.line([(px - 58, y + 92), (px + 58, y + 92)], fill=GOLD, width=5)
    d.polygon([(px + 96, y + 12), (px + 66, y + 58), (px + 88, y + 58), (px + 58, y + 100), (px + 104, y + 50), (px + 82, y + 50)], fill=(255, 220, 80))
    for i in range(7):
        wx = x + 14 + i * (w - 28) // 7
        d.rectangle([wx, y + h - 26, wx + 22, y + h - 8], fill=(40, 48, 70))

def scene_mine(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 205, 150))
    for i, col in enumerate([(200, 140, 80), (178, 115, 62), (152, 92, 48)]):
        d.polygon([(x, y + h - i * 26), (x + w, y + h - i * 26), (x + w - 60 - i * 30, y + h - 30 - i * 26), (x + 60 + i * 30, y + h - 30 - i * 26)], fill=col)
    d.rectangle([x + w // 2 - 70, y + 18, x + w // 2 + 70, y + 52], fill=(120, 70, 40))
    d.rectangle([x + w // 2 - 46, y + 52, x + w // 2 + 46, y + 66], fill=(90, 52, 30))
    f = F(SANS_B, 24)
    d.text((x + 64, y + 24), "REKO DIQ", font=f, fill=(255, 240, 210))

def scene_tunnel(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 64, 74))
    d.pieslice([x + 30, y + 10, x + w - 30, y + h + 70], 180, 360, fill=(28, 28, 34))
    d.rectangle([x + 30, y + h // 2 + 24, x + w - 30, y + h], fill=(28, 28, 34))
    d.polygon([(x + w // 2 - 26, y + h - 8), (x + w // 2, y + h - 62), (x + w // 2 + 26, y + h - 8)], fill=(240, 130, 40))
    d.polygon([(x + w // 2 - 13, y + h - 8), (x + w // 2, y + h - 38), (x + w // 2 + 13, y + h - 8)], fill=(250, 200, 80))
    d.rectangle([x + w // 2 - 58, y + h - 22, x + w // 2 + 58, y + h - 6], fill=(200, 60, 50))

def scene_missile(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 26, 54))
    for i in range(26):
        sx = x + 10 + (i * 53) % (w - 20); sy = y + 8 + (i * 17) % 40
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    for i in range(8):
        bx = x + 12 + i * (w - 24) // 8
        bh = 34 + (i * 29) % 40
        d.rectangle([bx, y + h - bh, bx + 30, y + h], fill=(30, 44, 74))
        d.rectangle([bx + 6, y + h - bh + 8, bx + 13, y + h - bh + 16], fill=GOLD)
    cx, cy = x + w // 2, y + 44
    for a in range(0, 360, 30):
        import math
        d.line([(cx, cy), (cx + 30 * math.cos(math.radians(a)), cy + 22 * math.sin(math.radians(a)))], fill=(255, 190, 70), width=4)
    d.line([(x + 30, y + h - 14), (cx - 8, cy + 6)], fill=(150, 200, 255), width=4)

def scene_asteroid(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 12, 34))
    for i in range(30):
        sx = x + 8 + (i * 47) % (w - 16); sy = y + 6 + (i * 29) % (h - 12)
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    ax, ay = x + w // 2, y + h - 34
    d.ellipse([ax - 66, ay - 26, ax + 66, ay + 26], fill=(150, 130, 110))
    d.ellipse([ax - 30, ay - 12, ax - 6, ay + 6], fill=(120, 102, 86))
    d.ellipse([ax + 16, ay - 6, ax + 38, ay + 10], fill=(120, 102, 86))
    d.rectangle([ax - 26, y + 16, ax + 26, y + 44], fill=(210, 200, 170))
    d.rectangle([ax - 86, y + 22, ax - 26, y + 38], fill=(60, 110, 190))
    d.rectangle([ax + 26, y + 22, ax + 86, y + 38], fill=(60, 110, 190))
    d.line([(ax, y + 44), (ax, ay - 24)], fill=(210, 200, 170), width=4)
    f = F(SANS_B, 20)
    d.text((x + w - 118, y + 8), "03:59 UTC", font=f, fill=GOLD)

def scene_markets(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 40, 70))
    pts = [(x + 20, y + 30), (x + w * 0.3, y + 44), (x + w * 0.52, y + 38), (x + w * 0.74, y + 72), (x + w - 24, y + h - 22)]
    d.line(pts, fill=(240, 90, 80), width=6)
    for px, py in pts:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(255, 255, 255))
    f = F(SANS_B, 26)
    d.text((x + 14, y + h - 36), "-1.47%", font=f, fill=(255, 170, 160))
    d.text((x + w - 120, y + 10), "BTC <$50K", font=F(SANS_B, 22), fill=GOLD)

def scene_hormuz(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(36, 70, 110))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(20, 90, 130))
    for i in range(6):
        d.arc([x + 16 + i * 58, y + h - 30, x + 56 + i * 58, y + h - 10], 0, 180, fill=(180, 220, 250), width=3)
    jx, jy = x + w // 2 - 20, y + 30
    d.polygon([(jx - 70, jy + 18), (jx + 10, jy), (jx + 70, jy + 18), (jx + 14, jy + 26), (jx + 26, jy + 40), (jx - 8, jy + 28)], fill=(220, 225, 235))
    d.rectangle([x + w // 2 - 44, y + h - 26, x + w // 2 + 44, y + h - 12], fill=(240, 240, 240))
    f = F(SANS_B, 19)
    d.text((x + w - 168, y + 8), "FELL FRI 4 DEC", font=f, fill=(255, 230, 160))

def scene_plane(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 222, 240))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(110, 110, 115))
    px, py = x + w // 2, y + h - 62
    d.polygon([(px - 110, py + 16), (px + 60, py), (px + 110, py + 10), (px + 60, py + 22), (px - 60, py + 22)], fill=(240, 120, 40))
    d.polygon([(px - 100, py + 14), (px - 126, py - 14), (px - 96, py - 10), (px - 78, py + 10)], fill=(200, 60, 50))
    d.ellipse([px + 118, py - 16, px + 152, py + 18], fill=RED)
    d.line([(px + 124, py - 10), (px + 146, py + 12)], fill=(255, 255, 255), width=5)
    f = F(SANS_B, 20)
    d.text((x + w - 172, y + 10), "5-10 DEC PAUSE", font=f, fill=NAVY)

def scene_doha(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 232, 190))
    d.ellipse([x + w - 110, y + 12, x + w - 44, y + 78], fill=GOLD)
    cx = x + w // 2
    d.polygon([(cx - 120, y + h - 20), (cx, y + 26), (cx + 120, y + h - 20)], fill=(150, 100, 60))
    d.rectangle([cx - 120, y + h - 20, cx + 120, y + h - 6], fill=(110, 72, 40))
    d.rectangle([cx - 16, y + h - 52, cx + 16, y + h - 20], fill=(70, 45, 25))
    f = F(SANS_B, 21)
    d.text((x + 62, y + 10), "126 NATIONS", font=f, fill=NAVY)

def scene_strikes(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 32, 48))
    for i in range(7):
        bx = x + 14 + i * (w - 28) // 7
        bh = 30 + (i * 31) % 34
        d.rectangle([bx, y + h - bh, bx + 32, y + h], fill=(52, 56, 76))
        d.rectangle([bx + 7, y + h - bh + 8, bx + 14, y + h - bh + 16], fill=GOLD)
    d.polygon([(x + w // 2 - 30, y + h - 6), (x + w // 2, y + h - 52), (x + w // 2 + 30, y + h - 6)], fill=(240, 130, 40))
    d.polygon([(x + w // 2 - 14, y + h - 6), (x + w // 2, y + h - 30), (x + w // 2 + 14, y + h - 6)], fill=(250, 205, 90))
    d.line([(x + 40, y + 10), (x + w // 2 - 6, y + h - 40)], fill=(255, 200, 120), width=4)
    d.line([(x + w - 50, y + 8), (x + w // 2 + 10, y + h - 42)], fill=(255, 200, 120), width=4)

def scene_bitcoin(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 22, 40))
    pts = [(x + 18, y + 18), (x + w * 0.3, y + 30), (x + w * 0.5, y + 26), (x + w * 0.68, y + 58), (x + w * 0.82, y + h - 16), (x + w - 20, y + h - 30)]
    d.line(pts, fill=(240, 90, 80), width=6)
    for px, py in pts:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 255, 255))
    cx, cy = x + w - 52, y + 26
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(245, 165, 30))
    d.text((cx - 8, cy - 15), "B", font=F(SANS_B, 28), fill=(255, 255, 255))
    d.text((x + 12, y + h - 32), "LOWEST SINCE JAN 2024", font=F(SANS_B, 19), fill=(255, 170, 160))

def scene_tankers(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 160, 190))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(30, 90, 130))
    for i, sx in enumerate([x + 40, x + w // 2 - 60, x + w - 150]):
        d.polygon([(sx, y + h - 32), (sx + 110, y + h - 32), (sx + 96, y + h - 14), (sx + 14, y + h - 14)], fill=(70, 60, 55))
        d.rectangle([sx + 70, y + h - 52, sx + 92, y + h - 32], fill=(90, 80, 70))
    d.polygon([(x + w // 2 - 16, y + h - 34), (x + w // 2, y + h - 72), (x + w // 2 + 16, y + h - 34)], fill=(240, 130, 40))
    d.polygon([(x + w // 2 - 7, y + h - 34), (x + w // 2, y + h - 54), (x + w // 2 + 7, y + h - 34)], fill=(250, 205, 90))
    d.text((x + 64, y + 10), "UNVERIFIED", font=F(SANS_B, 18), fill=(255, 240, 200))

def scene_f1(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 52))
    for i in range(20):
        sx = x + 10 + (i * 53) % (w - 20); sy = y + 8 + (i * 13) % 26
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(40, 40, 46))
    d.line([(x, y + h - 24), (x + w, y + h - 24)], fill=(255, 255, 255), width=3)
    cx, cy = x + w // 2, y + h - 44
    d.polygon([(cx - 120, cy + 12), (cx - 40, cy - 2), (cx + 30, cy - 6), (cx + 120, cy + 10), (cx + 60, cy + 16), (cx - 60, cy + 16)], fill=(30, 60, 160))
    d.polygon([(cx - 118, cy + 10), (cx - 140, cy - 16), (cx - 104, cy - 12), (cx - 92, cy + 8)], fill=(200, 40, 40))
    d.ellipse([cx - 84, cy + 8, cx - 52, cy + 30], fill=(15, 15, 15))
    d.ellipse([cx + 52, cy + 8, cx + 84, cy + 30], fill=(15, 15, 15))
    d.text((x + w // 2 - text_w("1:23.956", F(SANS_B, 22)) / 2, y + 10), "1:23.956", font=F(SANS_B, 22), fill=GOLD)

def scene_gaza(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 170, 185))
    for i in range(16):
        rx = x + 10 + (i * 41) % (w - 20)
        d.line([(rx, y + 6), (rx - 8, y + 30)], fill=(220, 235, 250), width=3)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 110, 140))
    for i in range(5):
        tx = x + 18 + i * (w - 36) // 5
        d.polygon([(tx, y + h - 24), (tx + 26, y + h - 58), (tx + 52, y + h - 24)], fill=(225, 220, 205))
        d.polygon([(tx + 20, y + h - 24), (tx + 26, y + h - 40), (tx + 32, y + h - 24)], fill=(120, 110, 95))

def scene_chess(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 200))
    bx, by, cell = x + w // 2 - 84, y + 8, 19
    for r in range(4):
        for c in range(8):
            col = (60, 45, 35) if (r + c) % 2 else (250, 246, 230)
            d.rectangle([bx + c * cell, by + r * cell, bx + (c + 1) * cell, by + (r + 1) * cell], fill=col)
    f = F(SANS_B, 30)
    d.text((x + w // 2 - text_w("5.5 - 3.5", f) / 2, y + h - 38), "5.5 - 3.5", font=f, fill=NAVY)

# ---------------------------------------------------------------- masthead
d.rectangle([0, 0, S, 232], fill=NAVY)
d.text((36, 18), "THE WORLD IN ONE DAY", font=F(SANS_B, 30), fill=GOLD)
rt = "29 DATED STORIES · SUNDAY-MORNING EDITION · UTC"
d.text((S - 36 - text_w(rt, F(SANS_B, 28)), 20), rt, font=F(SANS_B, 28), fill=(200, 214, 235))
title = "Saturday 5 December 2026"
tf = F(SERIF_B, 116)
d.text((S // 2 - text_w(title, tf) / 2, 52), title, font=tf, fill=(255, 255, 255))
strap = "SATURDAY, SETTLED — Chelsea 3-0 FINAL · 12 killed in Ukraine · Bitcoin $40,833 low · Fort Hood execution carried out"
sf = F(SANS_B, 31)
d.text((S // 2 - text_w(strap, sf) / 2, 182), strap, font=sf, fill=GOLD)

# KPI strip
KPIS = [("3-0", "Chelsea beat Liverpool, FT"), ("1,146,474", "Gambia voters registered"),
        ("1961", "previous US execution"), ("12", "killed in Ukraine strikes"),
        ("26", "Fujian toll confirmed Sat"), ("$40,833", "Bitcoin Sat low, Jan-24 low"),
        ("7,297.07", "S&P 500 FRI CLOSE -1.47%")]
ky, kh = 232, 118
d.rectangle([0, ky, S, ky + kh], fill=PAPER)
cw = S // 7
for i, (big, small) in enumerate(KPIS):
    x = i * cw
    if i: d.line([(x, ky + 10), (x, ky + kh - 10)], fill=LINE, width=2)
    bf = F(SERIF_B, 50)
    col = RED if i in (0, 3, 4) else NAVY
    d.text((x + cw // 2 - text_w(big, bf) / 2, ky + 10), big, font=bf, fill=col)
    ref = str([1, 2, 3, 4, 6, 9, 9][i])
    rf = F(SANS_B, 17)
    rx, ry = x + cw - 34, ky + 12
    d.ellipse([rx - 12, ry - 3, rx + 12, ry + 21], fill=RED)
    d.text((rx - text_w(ref, rf) / 2, ry), ref, font=rf, fill=(255, 255, 255))
    smf = F(SANS, 20)
    d.text((x + cw // 2 - text_w(small, smf) / 2, ky + 80), small, font=smf, fill=(70, 70, 70))

# timeline
ty = ky + kh
d.rectangle([0, ty, S, ty + 48], fill=(250, 232, 170))
tl = "SATURDAY IN UTC — 03:59 Tianwen-2 samples · 04:56 tanker hit off Fujairah · 08:00 polls open · 12:30 kick-off · 13:09 BTC low · FT 3-0 · 17:00 polls close · 19:17 Hasan dead"
tlf = F(SANS_B, 23)
d.text((S // 2 - text_w(tl, tlf) / 2, ty + 11), tl, font=tlf, fill=NAVY)

# ---------------------------------------------------------------- leads
LEADS = [
    dict(n=1, scene=scene_stadium, kicker="ENGLAND · FOOTBALL", chip="FINAL",
         head="Chelsea 3-0 Liverpool: rout by full time",
         body="Caicedo 17', Barcola red 60', Emegha 82', Estevao 87'. Biggest Chelsea league win over Liverpool since 2005.",
         why="Alonso beats his old club, and the title race tilts.",
         stat="Shots 23-9 · On target 10-2 · Possession 54-46",
         src="Liverpool FC · Opta · Sky Sports"),
    dict(n=2, scene=scene_gambia, kicker="THE GAMBIA · ELECTION", chip="COUNTING",
         head="Marbles in: Gambia counts through the night",
         body="Polls closed 17:00 GMT; 1,146,474 registered. Result due Sunday night; Nov survey 37.9-24.2 is not a result.",
         why="Ten years after Jammeh fell, is a third term still a choice?",
         stat="1,773 stations · 7 candidates · first woman runs (Touray)",
         src="AP · Reuters · IEC"),
    dict(n=3, scene=scene_forthood, kicker="UNITED STATES · JUSTICE", chip="CONFIRMED",
         head="Fort Hood execution carried out",
         body="Nidal Hasan, who killed 13 in 2009, was executed at 13:00 CT, pronounced dead 13:17. First since 1961.",
         why="A 17-year case closes where the attack happened.",
         stat="13 killed in 2009 · ~55 witnesses · first firing squad since 1945",
         src="AP · Reuters · US Army"),
]
ly = ty + 48
lh = 612
colw = (S - 72 - 32) // 3
for i, L in enumerate(LEADS):
    x = 36 + i * (colw + 16)
    d.rectangle([x, ly, x + colw, ly + lh], fill=PAPER, outline=LINE, width=2)
    L["scene"](x + 4, ly + 4, colw - 8, 262)
    badge(x + 14, ly + 14, L["n"])
    scene_tag(x + 4, ly + 4, colw - 8, ["FINAL 3-0", "COUNTING", "13:17 CT"][i])
    y = ly + 280
    d.text((x + 18, y), L["kicker"], font=F(SANS_B, 24), fill=RED)
    chip(x + colw - 18 - (text_w(L["chip"], F(SANS_B, 21)) + 22), y - 2, L["chip"], CHIP_COLORS[L["chip"]])
    y += 34
    y = draw_wrap(x + 18, y, L["head"], F(SERIF_B, 45), colw - 36, INK, leading=51, max_lines=2)
    y += 4
    y = draw_wrap(x + 18, y, L["body"], F(SANS, 25), colw - 36, (45, 45, 45), leading=32, max_lines=3)
    sy = ly + lh - 158
    d.rectangle([x + 18, sy, x + colw - 18, sy + 30], fill=(238, 230, 205))
    d.text((x + 26, sy + 5), L["stat"], font=F(SANS_B, 20), fill=NAVY)
    wy = ly + lh - 122
    d.line([(x + 18, wy - 8), (x + colw - 18, wy - 8)], fill=LINE, width=2)
    d.text((x + 18, wy), "WHY IT MATTERS", font=F(SANS_B, 22), fill=RED)
    draw_wrap(x + 18, wy + 28, L["why"], F(SERIF_I, 24), colw - 36, (45, 45, 45), leading=29, max_lines=2)
    d.text((x + 18, ly + lh - 32), L["src"], font=F(SANS, 21), fill=GREY)

# ---------------------------------------------------------------- grid
GRID = [
    dict(n=4, scene=scene_strikes, kicker="UKRAINE · WAR", chip="CONFIRMED", tag="12 KILLED",
         head="Strikes kill 12; Kaniv dam hit",
         body="123 drones, 25 missiles overnight; Kyiv + Kaniv hit.",
         why="All-day outage clock across most regions.", src="Reuters · Al Jazeera"),
    dict(n=5, scene=scene_mine, kicker="PAKISTAN · SECURITY", chip="CONFIRMED", tag="SIEGE ENDED",
         head="Reko Diq siege ends Saturday night",
         body="7 gunmen killed, 8 hostages murdered.",
         why="1,000+ evacuated from the mine site.", src="AP · Balochistan govt"),
    dict(n=6, scene=scene_tunnel, kicker="CHINA · DISASTER", chip="SAT UPDATE", tag="26 DEAD",
         head="Fujian toll confirmed Saturday: 26",
         body="Fri 23:50 fire trapped a bus; Sat: 5 detained.",
         why="State Council team leads the probe.", src="CCTV · Reuters"),
    dict(n=7, scene=scene_missile, kicker="SAUDI · YEMEN WAR", chip="CONFIRMED", tag="PIER HIT",
         head="Houthi missile hits port; strikes back",
         body="Riyadh missile + drones downed; Farasan pier hit.",
         why="Coalition strikes Sanaa Sat night.", src="Reuters · AP"),
    dict(n=8, scene=scene_asteroid, kicker="SPACE · CHINA", chip="OFFICIAL", tag="03:59 UTC",
         head="Tianwen-2 grabs first asteroid samples",
         body="Contact 03:59 UTC Sat; smallest body sampled.",
         why="Third nation to sample an asteroid.", src="CNSA · SpaceNews"),
    dict(n=9, scene=scene_bitcoin, kicker="MARKETS · CRYPTO", chip="CONFIRMED", tag="$40,833 LOW",
         head="Bitcoin crashes to $40,833",
         body="Sat 13:09 UTC low; $3.8B liquidated in 24h.",
         why="Quantum-crypto fears spark the sell-off.", src="Reuters · CoinGlass"),
    dict(n=10, scene=scene_tankers, kicker="HORMUZ · GULF WAR", chip="CLAIM", tag="5 TANKERS?",
         head="Iran claims five tankers ablaze",
         body="IRGC claim unverified; UKMTO: Sat hit off Fujairah.",
         why="F-16 fell Fri; cause still disputed.", src="AP · UKMTO"),
    dict(n=11, scene=scene_f1, kicker="UAE · F1", chip="CONFIRMED", tag="POLE",
         head="Hadjar takes maiden F1 pole",
         body="1:23.956 in Q3; Antonelli +0.117, Verstappen 4th.",
         why="Race Sunday 17:00 local in Abu Dhabi.", src="F1 · FIA"),
    dict(n=12, scene=scene_doha, kicker="QATAR · DIPLOMACY", chip="TODAY", tag="OPENS SAT",
         head="Doha Forum opens on 'global trust'",
         body="6,750 participants, 126 countries; Guterres honoured.",
         why="Mediation diplomacy tests itself.", src="QNA · AP"),
    dict(n=13, scene=scene_gaza, kicker="GAZA · HUMANITARIAN", chip="REPORTED", tag="12 CAMPS",
         head="Storms flood 12 tent camps",
         body="Overnight rain floods camps, hits 4,000+ people.",
         why="WHO counts 570 meningitis cases.", src="Al Jazeera · WHO"),
]
gy = ly + lh
gh = 306
gw = (S - 72 - 64) // 5
for i, G in enumerate(GRID):
    row, col = divmod(i, 5)
    x = 36 + col * (gw + 16); y0 = gy + row * gh
    d.rectangle([x, y0, x + gw, y0 + gh], fill=PAPER, outline=LINE, width=2)
    G["scene"](x + 4, y0 + 4, gw - 8, 90)
    badge(x + 10, y0 + 10, G["n"], r=21)
    scene_tag(x + 4, y0 + 4, gw - 8, G["tag"])
    y = y0 + 98
    d.text((x + 12, y), G["kicker"], font=F(SANS_B, 19), fill=RED)
    y += 22
    y = draw_wrap(x + 12, y, G["head"], F(SERIF_B, 28), gw - 24, INK, leading=30, max_lines=2)
    y += 2
    draw_wrap(x + 12, y, G["body"], F(SANS, 19), gw - 24, (45, 45, 45), leading=22, max_lines=2)
    draw_wrap(x + 12, y0 + gh - 74, "WHY: " + G["why"], F(SERIF_I, 19), gw - 24, (60, 60, 60), leading=22, max_lines=2)
    d.text((x + 12, y0 + gh - 28), G["src"], font=F(SANS, 18), fill=GREY)
    chip(x + gw - 12 - (text_w(G["chip"], F(SANS_B, 21)) + 22), y0 + gh - 38, G["chip"], CHIP_COLORS[G["chip"]])

# ---------------------------------------------------------------- bottom
by = gy + 2 * gh
bh = 260
mw = 660
d.rectangle([36, by, 36 + mw, by + bh], fill=NAVY2)
d.text((52, by + 10), "WHERE IT HAPPENED — pins match stories 1-13", font=F(SANS_B, 23), fill=(255, 255, 255))
mx, my, mwid, mhei = 52, by + 48, mw - 32, bh - 62
continents = [
    [(0.06, 0.30), (0.20, 0.16), (0.30, 0.26), (0.26, 0.46), (0.16, 0.44), (0.08, 0.40)],
    [(0.20, 0.52), (0.28, 0.50), (0.31, 0.68), (0.25, 0.86), (0.20, 0.66)],
    [(0.44, 0.22), (0.52, 0.18), (0.54, 0.30), (0.47, 0.34)],
    [(0.46, 0.40), (0.56, 0.38), (0.58, 0.60), (0.51, 0.76), (0.46, 0.58)],
    [(0.56, 0.20), (0.80, 0.14), (0.88, 0.34), (0.74, 0.44), (0.60, 0.36)],
    [(0.78, 0.62), (0.90, 0.60), (0.92, 0.76), (0.80, 0.78)],
]
for poly in continents:
    d.polygon([(mx + px * mwid, my + py * mhei) for px, py in poly], fill=(196, 178, 130))
PINS = {1: (0.475, 0.27), 2: (0.425, 0.46), 3: (0.17, 0.34), 4: (0.565, 0.24), 5: (0.655, 0.36),
        6: (0.80, 0.36), 7: (0.60, 0.43), 8: (0.86, 0.22), 9: (0.21, 0.30), 10: (0.64, 0.36),
        11: (0.66, 0.49), 12: (0.62, 0.45), 13: (0.545, 0.33)}
for n, (px, py) in PINS.items():
    cx, cy = mx + px * mwid, my + py * mhei
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED, outline=(255, 255, 255), width=2)
    f = F(SANS_B, 16)
    d.text((cx - text_w(str(n), f) / 2, cy - 9), str(n), font=f, fill=(255, 255, 255))

ax = 36 + mw + 16
aw = S - 36 - ax
d.rectangle([ax, by, S - 36, by + bh], fill=PAPER, outline=LINE, width=2)
d.text((ax + 16, by + 10), "ALSO ON SATURDAY 5 DECEMBER", font=F(SANS_B, 26), fill=NAVY)
d.text((S - 36 - 16 - text_w("16 MORE", F(SANS_B, 22)), by + 12), "16 MORE", font=F(SANS_B, 22), fill=GREY)
ALSO = [
    ("14 VENEZUELA —", "Machado convoy stoned, unhurt (Reuters)"),
    ("15 GREECE —", "Tax portal offline Sat; cyberattack (BBC)"),
    ("16 NAURU —", "HIV-test rule; WHO pushes back (AFP)"),
    ("17 INDIA —", "SpiceJet pause starts; back 11 Dec (Reuters)"),
    ("18 CHESS —", "Sindarov 5.5-3.5 up; rest day (FIDE)"),
    ("19 UAE —", "Mitsotakis hosted in Abu Dhabi (Reuters)"),
    ("20 UKRAINE —", "Kyiv: N. Pokrovsk held (mil. briefing)"),
    ("21 LEBANON —", "Grenade wounds 3 soldiers (Al Jazeera)"),
    ("22 UN —", "$2.8bn Horn famine appeal (UN · AP)"),
    ("23 FAITH —", "Hanukkah 2nd candle at sundown"),
    ("24 UK —", "King + tech chiefs: AI principles (BBC)"),
    ("25 UKRAINE —", "Stavropol plant hit claim (Gen Staff)"),
    ("26 AUSTRALIA —", "WBBL final: Sixers v Scorchers (CA)"),
    ("27 PHILIPPINES —", "Duterte defence rests (MCT)"),
    ("28 HORMUZ —", "F-16 pilot stable; cause disputed"),
    ("29 WORLD —", "Soil Day + Volunteer Day"),
]
half = (aw - 48) // 2
for i, (k, v) in enumerate(ALSO):
    col = 0 if i < 8 else 1
    yy = by + 48 + (i % 8) * 26
    xx = ax + 16 + col * (half + 16)
    draw_wrap(xx, yy, k + " " + v, F(SANS, 19), half, (40, 40, 40), leading=23, max_lines=1)

# ---------------------------------------------------------------- footers
fy = by + bh
d.rectangle([36, fy, S - 36, fy + 96], fill=(255, 243, 240), outline=RED, width=3)
dc1 = "DATE CHECK — NOT 5 DEC: F-16 fell Fri (story 10) · Fujian fire Fri 23:50 (story 6) · Delhi pacts Fri · Sarov Fri · Bolton Fri · Cuba leaflets Fri · payrolls Fri · RBI Fri · Sydney 41C peak Fri"
dc2 = "EXCLUDED (OLDER): Mauritania boat 1 Dec · children returned 3 Dec · Malang developments 1-2 Dec · lenacapavir 25 Nov · Nauru rule effective 1 Dec · Greece attack detected Thu/Fri"
draw_wrap(52, fy + 10, dc1, F(SANS_B, 20), S - 104, (120, 30, 30), leading=25, max_lines=2)
d.line([(52, fy + 58), (S - 52, fy + 58)], fill=(220, 160, 150), width=2)
draw_wrap(52, fy + 64, dc2, F(SANS_B, 20), S - 104, (120, 30, 30), leading=25, max_lines=1)
fy2 = fy + 96
d.text((36, fy2 + 8), "Every story above happened, was set for, or was first confirmed on Sat 5 Dec 2026 — or is labelled with its real date. Scenes are illustrations, not photos.",
       font=F(SANS, 21), fill=(60, 60, 60))
hs = "HOW SURE: FINAL result known · COUNTING pending · CONFIRMED 2+ outlets · OFFICIAL govt/agency · REPORTED single-source · CLAIM unverified · TODAY set for 5 Dec · SAT UPDATE Sat development"
d.text((36, fy2 + 36), hs, font=F(SANS_B, 20), fill=NAVY)

out = img.resize((1024, 1024), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("entry.png written:", out.size)
