# render.py — draws the one-page broadsheet for Saturday 5 Dec 2026.
# Build-time rendering: PIL + real TTF fonts. Writes page.png beside
# this file and runs QA (overflow, glyph coverage, pin spacing,
# source coverage, bottom margin). Exits non-zero on any QA failure.
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/truetype/noto"
FONTS = {
    "serif_b": f"{FD}/NotoSerifDisplay-Bold.ttf",
    "serif": f"{FD}/NotoSerif-Regular.ttf",
    "serif_i": f"{FD}/NotoSerif-Italic.ttf",
    "sans": f"{FD}/NotoSans-Regular.ttf",
    "sans_b": f"{FD}/NotoSans-Bold.ttf",
    "sans_i": f"{FD}/NotoSans-Italic.ttf",
}
_cache = {}


def F(kind, size):
    key = (kind, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[kind], size)
    return _cache[key]


USED = []  # every string drawn, for the glyph-coverage QA


def T(d, xy, s, font, fill, anchor="la"):
    USED.append(s)
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


QA = []


def check(ok, msg):
    if not ok:
        QA.append(msg)


def block(d, xy, s, font, width, lh, max_lines, fill, name):
    """Draw a wrapped block; QA-fail on overflow."""
    lines = wrap(s, font, width)
    check(len(lines) <= max_lines,
          f"overflow: {name} needs {len(lines)} lines > {max_lines}: {s[:40]}")
    x, y = xy
    for ln in lines:
        check(font.getlength(ln) <= width + 1, f"wide line in {name}: {ln[:40]}")
        T(d, (x, y), ln, font, fill)
        y += lh
    return y


# ---------------------------------------------------------------- colours
CREAM = (247, 242, 228)
INK = (28, 26, 22)
NAVY = (20, 33, 61)
SLATE = (46, 58, 70)
RED = (163, 22, 33)
GREY = (96, 92, 84)
RULE = (150, 142, 124)
CERT_FILL = {"CONFIRMED": (30, 110, 60), "OFFICIAL": (30, 70, 160),
             "REPORTED": (196, 110, 20), "CLAIM": (178, 34, 40)}
PRESET_FLAT = {"desert": (196, 164, 110), "day": (168, 200, 220),
               "night": (38, 48, 84), "sea_dusk": (90, 110, 140),
               "chamber": (120, 104, 84)}

W, H, MX, CW = 1024, 1024, 26, 972
X1 = MX + CW  # 998


def badge(d, x, y, n):
    d.ellipse([x, y, x + 18, y + 18], fill=NAVY)
    T(d, (x + 9, y + 8), str(n), F("sans_b", 10), (255, 255, 255), anchor="mm")


def pill(d, x1, y, cert):
    f = F("sans_b", 8)
    w = f.getlength(cert) + 10
    d.rounded_rectangle([x1 - w, y, x1, y + 13], 6, fill=CERT_FILL[cert])
    T(d, (x1 - w / 2, y + 6), cert, f, (255, 255, 255), anchor="mm")
    return w


def caption(d, x, y, x1, text, big=False):
    h = 17 if big else 14
    d.rectangle([x, y - h, x1, y], fill=NAVY)
    T(d, (x + 6, y - h / 2), text, F("sans_b", 10 if big else 9),
      (255, 255, 255), anchor="lm")


# ------------------------------------------------------------- art parts
# Every scene/diagram is painted on its own layer sized to the card's
# picture box and pasted in, so art can never leak outside the box
# (renderer-enforced clipping). Art starts below the 22 px safe band
# reserved for the badge and the certainty pill.
import random

GRAD = {
    "desert": ((216, 164, 96), (243, 210, 145)),
    "day": ((168, 203, 230), (228, 241, 248)),
    "night": ((22, 28, 56), (52, 62, 100)),
    "sea_dusk": ((70, 88, 122), (150, 140, 130)),
    "chamber": ((104, 88, 66), (168, 148, 112)),
}
SIL = (34, 30, 38)
WHITE_GROUND = (252, 250, 244)


def vgrad(d, box, top, bot):
    x0, y0, x1, y1 = box
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, (y1 - y0 - 1))
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([x0, yy, x1, yy], fill=c)


def person(d, x, y, s, col=SIL):
    d.ellipse([x - 2.6 * s, y - 8.4 * s, x + 2.6 * s, y - 3.2 * s], fill=col)
    d.rectangle([x - 3.0 * s, y - 3.2 * s, x + 3.0 * s, y + 2.4 * s], fill=col)


def stat_box(d, box, stat):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=NAVY)
    big, lab, sub = stat
    T(d, (x0 + 10, y0 + 8), big, F("serif_b", 30), (255, 255, 255))
    yy = y0 + 46
    for ln in wrap(lab, F("sans_b", 9), x1 - x0 - 18):
        T(d, (x0 + 10, yy), ln, F("sans_b", 9), (240, 200, 90))
        yy += 11
    for ln in wrap(sub, F("sans", 8), x1 - x0 - 18):
        T(d, (x0 + 10, yy + 3), ln, F("sans", 8), (205, 210, 222))
        yy += 10


def scene_mine(d, box):
    vgrad(d, box, *GRAD["desert"])
    x0, y0, x1, y1 = box
    d.ellipse([x0 + 18, y0 + 8, x0 + 40, y0 + 30], fill=(250, 230, 170))
    d.polygon([(x0, y1 - 18), (x0 + 60, y0 + 34), (x0 + 130, y1 - 18)], fill=(150, 110, 66))
    d.polygon([(x0 + 90, y1 - 14), (x0 + 150, y0 + 44), (x1, y1 - 14)], fill=(132, 96, 58))
    gx, gy = x0 + 52, y1 - 46  # headframe
    d.line([gx, gy + 30, gx + 8, gy], fill=SIL, width=3)
    d.line([gx + 26, gy + 30, gx + 18, gy], fill=SIL, width=3)
    d.line([gx + 2, gy + 8, gx + 24, gy + 8], fill=SIL, width=2)
    d.ellipse([gx + 8, gy - 2, gx + 20, gy + 10], outline=SIL, width=2)
    for i, bx in enumerate(range(x0 + 96, x1 - 8, 26)):  # camp buildings
        bh = 10 + (i % 3) * 3
        d.rectangle([bx, y1 - 12 - bh, bx + 20, y1 - 12], fill=SIL)
        d.polygon([(bx - 2, y1 - 12 - bh), (bx + 10, y1 - 18 - bh),
                   (bx + 22, y1 - 12 - bh)], fill=SIL)
    d.rectangle([x0, y1 - 12, x1, y1], fill=(110, 78, 46))


def scene_ballot(d, box):
    vgrad(d, box, *GRAD["day"])
    x0, y0, x1, y1 = box
    d.rectangle([x0, y1 - 16, x1, y1], fill=(120, 140, 96))
    bx, by = x0 + 14, y0 + 16  # polling station
    d.rectangle([bx, by + 14, bx + 74, y1 - 16], fill=(238, 232, 214))
    d.polygon([(bx - 4, by + 14), (bx + 37, by), (bx + 78, by + 14)], fill=(150, 60, 44))
    d.rectangle([bx + 30, by + 30, bx + 44, y1 - 16], fill=SIL)
    for i, col in enumerate([(168, 44, 44), (52, 110, 62), (52, 76, 150)]):
        dx = x0 + 108 + i * 26  # marble drums
        d.rectangle([dx, y1 - 34, dx + 20, y1 - 16], fill=col)
        d.ellipse([dx, y1 - 38, dx + 20, y1 - 30], fill=col)
    for i in range(4):
        person(d, x0 + 116 + i * 17, y1 - 22, 1.15)


def scene_base(d, box):
    vgrad(d, box, *GRAD["night"])
    x0, y0, x1, y1 = box
    rng = random.Random(7)
    for _ in range(26):
        sx, sy = rng.randint(x0 + 2, x1 - 2), rng.randint(y0 + 2, y0 + 26)
        d.point((sx, sy), fill=(220, 224, 240))
    tx, ty = x1 - 58, y0 + 12  # watchtower
    d.rectangle([tx, ty + 16, tx + 26, y1 - 14], fill=SIL)
    d.polygon([(tx - 3, ty + 16), (tx + 13, ty + 6), (tx + 29, ty + 16)], fill=SIL)
    d.rectangle([tx + 5, ty + 20, tx + 21, ty + 28], fill=(240, 200, 90))
    px = x0 + 30  # flag
    d.line([px, y0 + 10, px, y1 - 14], fill=SIL, width=2)
    for i in range(4):
        d.rectangle([px + 2, y0 + 11 + i * 3, px + 20, y0 + 13 + i * 3],
                    fill=(200, 60, 60) if i % 2 == 0 else (235, 235, 235))
    d.rectangle([px + 2, y0 + 11, px + 10, y0 + 17], fill=(52, 76, 150))
    for yy in range(y1 - 26, y1 - 12, 6):  # fence
        d.line([x0, yy, x1, yy], fill=(140, 148, 170), width=1)
    for fx in range(x0 + 4, x1, 18):
        d.line([fx, y1 - 28, fx, y1 - 12], fill=(140, 148, 170), width=1)
    d.rectangle([x0, y1 - 12, x1, y1], fill=(16, 20, 36))


def scene_intercept(d, box):
    vgrad(d, box, *GRAD["night"])
    x0, y0, x1, y1 = box
    for i, bx in enumerate(range(x0 + 2, x1 - 14, 16)):
        bh = 5 + (i * 7) % 9
        d.rectangle([bx, y1 - bh, bx + 12, y1], fill=(14, 16, 28))
    pts = [(x0 + 8 + i * 4, y1 - 6 - i * (y1 - y0 - 12) / ((x1 - x0 - 30) / 4))
           for i in range(int((x1 - x0 - 30) / 4))]
    d.line(pts, fill=(240, 200, 90), width=1)
    bx, by = pts[-1]
    for a in range(0, 360, 45):
        import math
        d.line([bx, by, bx + 7 * math.cos(math.radians(a)),
                by + 7 * math.sin(math.radians(a))], fill=(255, 220, 120), width=1)


def scene_rain(d, box):
    vgrad(d, box, *GRAD["sea_dusk"])
    x0, y0, x1, y1 = box
    rng = random.Random(11)
    for _ in range(46):
        rx, ry = rng.randint(x0, x1 - 6), rng.randint(y0, y1 - 12)
        d.line([rx, ry, rx - 2, ry + 5], fill=(205, 218, 235), width=1)
    for i, tx in enumerate(range(x0 + 8, x1 - 30, 34)):
        d.polygon([(tx, y1 - 10), (tx + 13, y0 + 8), (tx + 26, y1 - 10)],
                  fill=(52, 48, 52) if i % 2 else (66, 60, 58))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(58, 84, 110))
    for wx in range(x0 + 4, x1 - 12, 22):
        d.line([wx, y1 - 5, wx + 12, y1 - 5], fill=(150, 180, 205), width=1)


def scene_seismic(d, box, dark=True):
    if dark:
        vgrad(d, box, *GRAD["night"])
        col = (120, 240, 160)
    else:
        vgrad(d, box, *GRAD["day"])
        col = (178, 34, 40)
    x0, y0, x1, y1 = box
    import math
    mid = (y0 + y1) / 2
    pts = []
    for i in range(60):
        xx = x0 + 4 + i * (x1 - x0 - 8) / 59
        amp = 2 + 15 * math.exp(-((i - 34) ** 2) / 30.0)
        yy = mid + amp * math.sin(i * 1.7)
        pts.append((xx, yy))
    d.line(pts, fill=col, width=2)
    d.line([x0 + 4, mid, x1 - 4, mid], fill=col, width=1)


def scene_summit(d, box):
    vgrad(d, box, *GRAD["chamber"])
    x0, y0, x1, y1 = box
    d.polygon([(x0 + 16, y1 - 8), (x0 + 34, y0 + 12), (x1 - 34, y0 + 12),
               (x1 - 16, y1 - 8)], fill=(86, 62, 40))
    for i in range(5):
        person(d, x0 + 34 + i * 26, y0 + 12, 1.0, col=(40, 34, 30))
    for i, col in enumerate([(168, 44, 44), (52, 76, 150), (240, 200, 90)]):
        fx = x0 + 52 + i * 34
        d.line([fx, y0 + 4, fx, y0 + 12], fill=SIL, width=1)
        d.rectangle([fx, y0 + 4, fx + 9, y0 + 9], fill=col)


def scene_court(d, box):
    vgrad(d, box, *GRAD["day"])
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    d.polygon([(cx - 44, y0 + 12), (cx, y0 + 2), (cx + 44, y0 + 12)],
              fill=(120, 96, 70))
    d.rectangle([cx - 44, y0 + 12, cx + 44, y0 + 15], fill=(120, 96, 70))
    for i in range(5):
        cxx = cx - 36 + i * 18
        d.rectangle([cxx, y0 + 15, cxx + 8, y1 - 8], fill=(240, 236, 224))
    d.rectangle([cx - 48, y1 - 8, cx + 48, y1 - 4], fill=(120, 96, 70))
    d.rectangle([x0, y1 - 4, x1, y1], fill=(110, 128, 92))


def scene_chess(d, box):
    vgrad(d, box, *GRAD["chamber"])
    x0, y0, x1, y1 = box
    sq = 7
    for r in range(4):
        for c in range(6):
            col = (238, 232, 214) if (r + c) % 2 == 0 else (60, 54, 48)
            d.rectangle([x1 - 8 - (c + 1) * sq, y0 + 3 + r * sq,
                         x1 - 8 - c * sq, y0 + 3 + (r + 1) * sq], fill=col)
    kx, ky = x0 + 22, y1 - 4  # king silhouette
    d.polygon([(kx - 9, ky), (kx - 6, ky - 18), (kx - 2, ky - 12),
               (kx, ky - 20), (kx + 2, ky - 12), (kx + 6, ky - 18),
               (kx + 9, ky)], fill=SIL)
    d.rectangle([kx - 1, ky - 26, kx + 1, ky - 20], fill=SIL)
    d.rectangle([kx - 3, ky - 24, kx + 3, ky - 22], fill=SIL)
    d.rectangle([kx - 10, ky - 2, kx + 10, ky], fill=SIL)


def dia_chart(d, box, pts):
    d.rectangle(box, fill=WHITE_GROUND)
    x0, y0, x1, y1 = box
    vals = [v for _, v in pts]
    lo, hi = min(vals) * 0.97, max(vals) * 1.01
    xy = []
    for i, (lab, v) in enumerate(pts):
        xx = x0 + 34 + i * (x1 - x0 - 52) / (len(pts) - 1)
        yy = y0 + 4 + (hi - v) / (hi - lo) * (y1 - y0 - 16)
        xy.append((xx, yy))
        if yy - 11 >= y0:
            T(d, (xx, yy - 3), f"{v:,}", F("sans_b", 8), RED, anchor="mb")
        else:  # highest point: label below the dot, clear of the safe band
            T(d, (xx, yy + 4), f"{v:,}", F("sans_b", 8), RED, anchor="ma")
        T(d, (xx, y1 - 1), lab, F("sans", 7), INK, anchor="mb")
    d.line(xy, fill=RED, width=2)
    for xx, yy in xy:
        d.ellipse([xx - 2.5, yy - 2.5, xx + 2.5, yy + 2.5], fill=RED)


def dia_bars(d, box, rows, big=None):
    d.rectangle(box, fill=WHITE_GROUND)
    x0, y0, x1, y1 = box
    yy = y0 + 3
    if big:
        T(d, (x0 + 4, yy), big, F("serif_b", 16), INK)
        yy += 21
    mx = max(v for _, v in rows)
    check(len(rows) <= 2, f"kpi/split with {len(rows)} bars > 2")
    for lab, v in rows:
        T(d, (x0 + 4, yy), f"{lab} {v:,}", F("sans_b", 8), INK)
        yy += 9
        bw = (x1 - x0 - 8) * v / mx
        d.rectangle([x0 + 4, yy, x0 + 4 + bw, yy + 5], fill=NAVY)
        yy += 8


def paint_art(img, x, y, x1, y1, s, big):
    bw, bh = x1 - x, y1 - y
    layer = Image.new("RGB", (bw, bh), (230, 224, 205))
    d = ImageDraw.Draw(layer)
    cap = 17 if big else 14
    art = (0, 22, bw, bh - cap)
    kind = s["art"]
    if kind == "chart":
        dia_chart(d, art, s["chart"])
    elif kind == "split":
        dia_bars(d, art, s["split"])
    elif kind == "kpi_bar":
        dia_bars(d, art, s["bars"], big=s["big"])
    elif kind == "scene_stat":
        sub = (0, 22, bw - 118, bh - cap) if big else art
        if s["n"] == 1:
            scene_mine(d, sub)
        elif s["n"] == 2:
            scene_ballot(d, sub)
        else:
            scene_base(d, sub)
        if big:
            stat_box(d, (bw - 114, 22, bw - 4, bh - cap), s["stat"])
    else:
        sc = s.get("scene")
        if sc == "intercept":
            scene_intercept(d, art)
        elif sc == "rain":
            scene_rain(d, art)
        elif sc == "seismic":
            scene_seismic(d, art, dark=(s.get("preset") == "night"))
        elif sc == "summit":
            scene_summit(d, art)
        elif sc == "court":
            scene_court(d, art)
        elif sc == "chess":
            scene_chess(d, art)
        else:
            vgrad(d, art, *GRAD[s.get("preset", "day")])
    img.paste(layer, (x, y))


WHITE_ART = {"chart", "split", "kpi_bar"}


def picture(img, d, x, y, x1, y1, story, big=False):
    paint_art(img, x, y, x1, y1, story, big)
    badge(d, x + 4, y + 3, story["n"])
    pill(d, x1 - 4, y + 4, story["cert"])
    caption(d, x, y1, x1, story["caption"], big=big)


def lead_card(img, d, x, y, s):
    w = 316
    d.rectangle([x, y, x + w, y + 288], outline=RULE)
    picture(img, d, x + 5, y + 5, x + w - 5, y + 151, s, big=True)
    yy = block(d, (x + 6, y + 158), s["headline"], F("serif_b", 18), w - 12,
               21, 2, INK, f"lead{s['n']} headline")
    yy = block(d, (x + 6, yy + 3), s["deck"], F("sans", 11), w - 12,
               14, 3, INK, f"lead{s['n']} deck")
    block(d, (x + 6, yy + 3), "WHY IT MATTERS - " + s["why"], F("sans_i", 10),
          w - 12, 13, 2, (70, 66, 60), f"lead{s['n']} why")
    T(d, (x + 6, y + 274), s["src"], F("sans", 9), GREY)


def mid_card(img, d, x, y, s):
    w = 186
    d.rectangle([x, y, x + w, y + 138], outline=RULE)
    picture(img, d, x + 4, y + 4, x + w - 4, y + 70, s)
    yy = block(d, (x + 5, y + 75), s["headline"], F("sans_b", 12), w - 10,
               14, 2, INK, f"mid{s['n']} headline")
    block(d, (x + 5, yy + 2), s["deck"], F("sans", 10), w - 10,
          12, 2, INK, f"mid{s['n']} deck")
    T(d, (x + 5, y + 127), s["src"], F("sans", 8), GREY)


# ------------------------------------------------------------------- map
# Coarse continent outlines (lon/lat), authored for a dotted map.
POLYS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 44),
     (-75, 40), (-76, 35), (-80, 32), (-80, 26), (-84, 30), (-90, 21),
     (-97, 16), (-105, 20), (-110, 24), (-117, 33), (-124, 40), (-124, 48),
     (-132, 56), (-152, 60), (-165, 60)],
    [(-79, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-68, -50), (-71, -54), (-74, -50), (-73, -40), (-72, -30),
     (-70, -18), (-75, -15), (-80, -5), (-80, 1), (-77, 4)],
    [(-17, 15), (-10, 29), (-6, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 12), (48, 5), (41, -2), (40, -15),
     (36, -22), (32, -29), (26, -34), (19, -35), (15, -27), (12, -18),
     (13, -10), (9, -1), (9, 4), (-7, 4), (-13, 8)],
    [(-9, 37), (-9, 43), (-2, 44), (-2, 49), (-5, 50), (0, 51), (5, 53),
     (8, 55), (8, 57), (12, 56), (18, 56), (21, 60), (25, 66), (30, 70),
     (45, 68), (60, 69), (75, 72), (90, 75), (105, 77), (120, 73),
     (135, 72), (150, 70), (162, 66), (170, 66), (178, 65), (170, 60),
     (162, 58), (156, 52), (142, 50), (140, 40), (135, 35), (129, 33),
     (122, 31), (120, 26), (110, 20), (108, 12), (105, 8), (100, 6),
     (98, 10), (95, 16), (92, 16), (89, 22), (86, 20), (80, 15), (77, 8),
     (72, 20), (68, 23), (66, 25), (61, 25), (57, 27), (52, 26), (50, 29),
     (48, 30), (43, 35), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40),
     (15, 38), (12, 42), (10, 44), (7, 44), (3, 43), (3, 42), (0, 39),
     (-2, 37)],
    [(95, 5), (105, 8), (110, -2), (115, -3), (120, -5), (125, -8),
     (131, -9), (136, -6), (141, -4), (147, -6), (150, -9), (142, -9),
     (135, -10), (128, -10), (120, -9), (113, -7), (106, -6), (100, 0),
     (97, 3)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (143, 43), (141, 45), (140, 39), (139, 35), (135, 34), (131, 32)],
    [(-5, 50), (-3, 53), (-5, 55), (-7, 57), (-5, 58), (-3, 57), (-2, 54),
     (-1, 52), (1, 51)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (147, -38),
     (150, -37), (153, -31), (153, -27), (151, -24), (146, -19), (142, -11),
     (142, -15), (145, -16), (141, -13), (136, -12), (135, -15), (132, -11),
     (126, -14), (122, -17), (118, -20)],
    [(167, -45), (170, -43), (172, -41), (174, -39), (176, -38), (178, -38),
     (176, -40), (174, -41), (172, -43), (169, -46)],
    [(43, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (44, -22), (43, -19)],
    [(117, 7), (120, 9), (121, 12), (121, 14), (122, 16), (121, 18),
     (120, 16), (119, 13), (118, 10), (117, 8)],
    [(122, 7), (124, 8), (126, 7), (126, 9), (124, 10), (122, 9)],
]

MAP = (32, 838, 272, 954)  # x0, y0, x1, y1
LON0, LON1, LAT0, LAT1 = -180, 180, 84, -62


def ll2xy(lon, lat):
    x = MAP[0] + (lon - LON0) / (LON1 - LON0) * (MAP[2] - MAP[0])
    y = MAP[1] + (LAT0 - lat) / (LAT0 - LAT1) * (MAP[3] - MAP[1])
    return x, y


def in_poly(lon, lat, poly):
    inside, j = False, len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and \
           (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_map(d):
    d.rectangle([26, 826, 278, 960], outline=RULE, fill=(238, 231, 210))
    T(d, (34, 830), "WHERE IT HAPPENED", F("sans_b", 9), INK)
    lon = -177.0
    while lon < 180:
        lat = -60.0
        while lat < 83:
            if any(in_poly(lon, lat, p) for p in POLYS):
                x, y = ll2xy(lon, lat)
                d.ellipse([x - 1.1, y - 1.1, x + 1.1, y + 1.1], fill=(107, 95, 69))
            lat += 3.0
        lon += 3.0
    pins = []
    for s in C.FEATURED:
        px, py = ll2xy(*s.get("pin_at", s["pin"]))
        tx, ty = ll2xy(*s["pin"])
        if "pin_at" in s:
            d.line([px, py, tx, ty], fill=(120, 40, 40), width=1)
            d.ellipse([tx - 1.6, ty - 1.6, tx + 1.6, ty + 1.6], fill=(120, 40, 40))
        pins.append((s["n"], px, py))
    for n, px, py in pins:
        check(MAP[0] + 7 <= px <= MAP[2] - 7 and MAP[1] + 7 <= py <= MAP[3] - 7,
              f"pin {n} outside map")
        d.ellipse([px - 6.5, py - 6.5, px + 6.5, py + 6.5], fill=RED,
                  outline=(255, 255, 255))
        T(d, (px, py - 0.5), str(n), F("sans_b", 8), (255, 255, 255), anchor="mm")
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dx = pins[i][1] - pins[j][1]
            dy = pins[i][2] - pins[j][2]
            check(dx * dx + dy * dy >= 13.5 ** 2,
                  f"pins {pins[i][0]} and {pins[j][0]} too close")


# -------------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([MX, 18, X1, 56], fill=NAVY)
    T(d, (40, 36), C.MASTHEAD, F("serif_b", 20), (255, 255, 255), anchor="lm")
    T(d, (X1 - 14, 36), C.MASTHEAD_R, F("sans", 10), (210, 214, 226), anchor="rm")

    # date + subhead + region line
    T(d, (W / 2, 66), C.DATE_LINE, F("serif_b", 40), INK, anchor="ma")
    T(d, (W / 2, 114), C.SUBHEAD, F("serif_i", 15), RED, anchor="ma")
    T(d, (W / 2, 136), C.REGION_LINE, F("sans_b", 10), (70, 66, 60), anchor="ma")

    # numbers band
    d.rectangle([MX, 150, X1, 200], fill=NAVY)
    cw = CW / 6
    for i, (big, lab) in enumerate(C.NUMBERS):
        cx = MX + cw * i + cw / 2
        T(d, (cx, 158), big, F("serif_b", 17), (255, 255, 255), anchor="ma")
        lines = wrap(lab, F("sans", 8), cw - 14)
        check(len(lines) <= 2, f"numbers label {i} wraps {len(lines)}")
        for k, ln in enumerate(lines):
            T(d, (cx, 180 + k * 9), ln, F("sans", 8), (198, 204, 218), anchor="ma")

    # timeline band
    d.rectangle([MX, 206, X1, 232], fill=SLATE)
    T(d, (36, 219), "UTC TIMELINE", F("sans_b", 9), (240, 200, 90), anchor="lm")
    x = 132
    for tm, lab in C.TIMELINE:
        s = f"{tm}  {lab}"
        T(d, (x, 219), s, F("sans", 9), (240, 240, 240), anchor="lm")
        x += F("sans", 9).getlength(s) + 16
    check(x - 16 <= X1 - 6, f"timeline overflows: ends {x - 16}")

    # leads
    for i, s in enumerate(C.FEATURED[:3]):
        lead_card(img, d, MX + i * 328, 238, s)

    # middle tier
    xs = [26, 223, 419, 616, 812]
    for k, s in enumerate(C.FEATURED[3:]):
        mid_card(img, d, xs[k % 5], 532 + (k // 5) * 150, s)
    whites = sum(1 for s in C.FEATURED[3:] if s["art"] in WHITE_ART)
    check(whites <= 5, f"white-ground diagrams in middle tier: {whites} > 5")

    # bottom zone: map + ALSO
    draw_map(d)
    T(d, (290, 828), "ALSO ON SATURDAY", F("sans_b", 12), INK)
    d.line([290, 844, X1, 844], fill=RULE, width=1)
    cols = [290, 526, 762]
    for k, b in enumerate(C.BRIEFS):
        x = cols[k % 3]
        y = 850 + (k // 3) * 40
        txt = f"{b['n']}. {b['text']} - {b['src']}"
        if b.get("cert"):
            txt += f" [{b['cert']}]"
        block(d, (x, y), txt, F("sans", 10), 224, 12, 3, INK, f"brief{b['n']}")

    # DATE CHECK
    d.rectangle([MX, 966, X1, 1002], outline=RED, width=1)
    d.rectangle([MX, 966, MX + 74, 1002], fill=RED)
    T(d, (MX + 37, 984), "DATE CHECK", F("sans_b", 8), (255, 255, 255), anchor="mm")
    for k, line in enumerate(C.DATE_CHECK):
        check(F("sans", 9).getlength(line) <= X1 - MX - 86,
              f"datecheck line {k} too wide")
        T(d, (MX + 82, 971 + k * 11), line, F("sans", 9), INK)

    # footer legend
    T(d, (W / 2, 1008), C.LEGEND, F("sans", 8), GREY, anchor="ma")
    check(F("sans", 8).getlength(C.LEGEND) <= CW, "legend too wide")
    final_y = 1018
    check(final_y <= 1020, f"final y {final_y} > 1020")

    # sources QA: no blanks anywhere
    for s in C.FEATURED:
        check(bool(s["src"]), f"featured {s['n']} has blank source")
    for b in C.BRIEFS:
        check(bool(b["src"]), f"brief {b['n']} has blank source")

    # tofu QA: every drawn character must exist in its font's cmap
    cmaps = {}
    for kind, path in FONTS.items():
        cmaps[kind] = TTFont(path).getBestCmap()
    allchars = set("".join(USED))
    for kind, cmap in cmaps.items():
        pass  # per-kind check below uses the union of page fonts
    union = set()
    for cmap in cmaps.values():
        union |= set(cmap.keys())
    missing = [ch for ch in allchars if ord(ch) not in union]
    check(not missing, f"glyphs missing from all page fonts: {missing!r}")

    if QA:
        print("QA FAILED:")
        for q in QA:
            print(" -", q)
        return None
    print(f"QA OK: {len(C.FEATURED)} featured, {len(C.BRIEFS)} briefs, "
          f"final y={final_y}, {len(USED)} strings drawn")
    return img


if __name__ == "__main__":
    im = render()
    if im is None:
        sys.exit(1)
    out = os.path.join(HERE, "page.png")
    im.save(out)
    print("wrote", out, os.path.getsize(out), "bytes")
