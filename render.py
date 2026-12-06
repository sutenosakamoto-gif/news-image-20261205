# render.py — build-time renderer for THE DAY'S WORLD (news-image-20261205,
# stage 2). Draws the finished page with PIL + real TTF fonts from the
# structured content in content.py, and runs the named QA suite.
# Skeleton: v3b + Phase 2 parts + Phase 3 scene library (three-layer
# scenes, light presets), per the production playbook.
# Deterministic: two runs produce byte-identical page.png.

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "page.png")

W, H = 1024, 1024
MARGIN = 20
INNER = W - 2 * MARGIN  # 984

PAPER = (246, 240, 224)
CARD_BG = (253, 250, 241)
INK = (26, 26, 30)
NAVY = (17, 31, 53)
NAVY2 = (24, 44, 74)
RED = (176, 32, 38)
GREY = (108, 103, 92)
LGREY = (196, 188, 168)
WHITE_DIAG = (255, 253, 246)

PILL = {
    "CONFIRMED": (33, 118, 62),
    "OFFICIAL": (30, 78, 158),
    "REPORTED": (203, 118, 28),
    "CLAIM": (178, 38, 38),
}

FONTDIR = "/usr/share/fonts/truetype/noto"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTDIR, name), size)


def F(kind, size):
    return {
        "masthead": font("NotoSerifDisplay-Bold.ttf", size),
        "serif_b": font("NotoSerif-Bold.ttf", size),
        "serif": font("NotoSerif-Regular.ttf", size),
        "serif_i": font("NotoSerifDisplay-Italic.ttf", size),
        "sans_b": font("NotoSans-Bold.ttf", size),
        "sans": font("NotoSans-Regular.ttf", size),
        "sans_cb": font("NotoSans-CondensedBold.ttf", size),
        "sans_c": font("NotoSans-Condensed.ttf", size),
    }[kind]


# ---------------------------------------------------------------- QA state
QA_FAIL = []
QA_WARN = []
QA_LOG = []


def qa_fail(item, detail):
    if not SUPPRESS[0]:
        QA_FAIL.append(f"{item}: {detail}")


def qa_warn(item, detail):
    if not SUPPRESS[0]:
        QA_WARN.append(f"{item}: {detail}")


# ------------------------------------------------------- tracked text draw
class TD:
    """ImageDraw wrapper that records every text bbox per zone so the
    collision QA can check text-vs-text overlaps afterwards."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)
        self.boxes = []  # (zone, text, (x0, y0, x1, y1))

    def text(self, xy, s, fnt, fill, zone, anchor="la", **kw):
        self.d.text(xy, s, font=fnt, fill=fill, anchor=anchor, **kw)
        bb = self.d.textbbox(xy, s, font=fnt, anchor=anchor, **kw)
        self.boxes.append((zone, s, bb))
        return bb

    def __getattr__(self, name):
        return getattr(self.d, name)


def wrap(text, fnt, width, draw):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(td, x, y, text, fnt, fill, width, zone, max_lines, lh, item):
    """Wrap and draw a block; record a QA failure if it overflows its
    line budget (truncation detection with the painter's geometry)."""
    lines = wrap(text, fnt, width, td.d)
    if len(lines) > max_lines:
        qa_fail("truncation", f"{item}: needs {len(lines)} lines, budget {max_lines}: {text[:60]}...")
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        td.text((x, y + i * lh), ln, fnt, fill, zone)
    return len(lines) * lh


# ---------------------------------------------------------------- helpers
def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / (steps - 1) if steps > 1 else 0
        col = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def ridge(draw, w, h, base_y, colour, seed, amp=8):
    pts = [(0, h)]
    x = 0
    n = seed
    while x < w:
        n = (n * 1103515245 + 12345) % (2 ** 31)
        step = 14 + n % 22
        n = (n * 1103515245 + 12345) % (2 ** 31)
        y = base_y - (n % amp)
        pts.append((min(x + step, w), y))
        x += step
    pts.append((w, h))
    draw.polygon(pts, fill=colour)


def skyline(draw, w, base_y, colour, seed, hmin=8, hmax=22):
    x = 0
    n = seed
    while x < w:
        n = (n * 1103515245 + 12345) % (2 ** 31)
        bw = 10 + n % 16
        n = (n * 1103515245 + 12345) % (2 ** 31)
        bh = hmin + n % (hmax - hmin)
        draw.rectangle([x, base_y - bh, x + bw, base_y], fill=colour)
        x += bw + 2


def waves(draw, w, y0, y1, colour, gap=7):
    for yy in range(y0, y1, gap):
        off = 6 if (yy // gap) % 2 else 0
        for xx in range(-6 + off, w, 18):
            draw.arc([xx, yy, xx + 12, yy + 6], 180, 360, fill=colour)


def smoke(draw, cx, cy, colour, n=5, r0=7, dx=7, dy=-6):
    for i in range(n):
        r = r0 + i * 3
        draw.ellipse([cx + i * dx - r, cy + i * dy - r, cx + i * dx + r, cy + i * dy + r], fill=colour)


def dashed(draw, pts, fill, dash=5, gap=4, width=1):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dist = math.hypot(bx - ax, by - ay)
        if dist == 0:
            continue
        steps = int(dist // (dash + gap)) + 1
        for i in range(steps):
            t0 = i * (dash + gap) / dist
            t1 = min(1.0, (i * (dash + gap) + dash) / dist)
            draw.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0),
                       (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=fill, width=width)


def lum(col):
    return (0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]) / 255.0


def seg_label_col(col):
    return INK if lum(col) > 0.60 else (255, 255, 255)


# ------------------------------------------------------------- scenes
# Every scene is painted on its own layer and pasted clipped to the
# card's picture box (renderer-enforced clipping). Layers: far
# environment silhouette, accented subject, foreground element.

def sc_blast(d, w, h, s):
    vgrad(d, (0, 0, w, h), (250, 226, 178), (238, 205, 150))
    d.ellipse([w - 42, 8, w - 18, 32], fill=(244, 178, 84))  # sun
    ridge(d, w, h, int(h * 0.72), (196, 152, 96), 7, 6)
    # mine headframe (subject)
    fx, fy = int(w * 0.16), int(h * 0.70)
    d.polygon([(fx, fy), (fx + 14, fy - 44), (fx + 28, fy)], fill=(74, 54, 36))
    d.line([(fx + 14, fy - 44), (fx + 44, fy - 20)], fill=(74, 54, 36), width=3)
    d.rectangle([fx + 38, fy - 22, fx + 48, fy - 12], outline=(74, 54, 36), width=2)
    # camp huts
    for i, hx in enumerate((int(w * 0.52), int(w * 0.64), int(w * 0.76))):
        d.rectangle([hx, fy - 10, hx + 26, fy + 2], fill=(110, 82, 52))
        d.polygon([(hx - 2, fy - 10), (hx + 13, fy - 18), (hx + 28, fy - 10)], fill=(88, 62, 38))
    # smoke plume (event)
    smoke(d, int(w * 0.60), int(h * 0.52), (120, 108, 96), n=6, r0=6, dx=8, dy=-5)
    ridge(d, w, h, h, (168, 124, 72), 21, 4)


def sc_air(d, w, h, s):
    vgrad(d, (0, 0, w, int(h * 0.68)), (168, 205, 235), (216, 233, 246))
    vgrad(d, (0, int(h * 0.68), w, h), (84, 138, 178), (58, 108, 152))
    waves(d, w, int(h * 0.72), h - 2, (140, 180, 210), gap=6)
    # jet silhouette (subject)
    jx, jy = int(w * 0.10), int(h * 0.20)
    d.polygon([(jx, jy), (jx + 44, jy + 6), (jx + 58, jy + 14), (jx + 40, jy + 15),
               (jx + 30, jy + 22), (jx + 26, jy + 14), (jx + 6, jy + 12)], fill=(38, 48, 62))
    d.polygon([(jx + 2, jy - 6), (jx + 12, jy + 1), (jx + 2, jy + 1)], fill=(38, 48, 62))
    dashed(d, [(jx + 52, jy + 16), (int(w * 0.52), int(h * 0.40)), (int(w * 0.66), int(h * 0.58))],
           (90, 100, 110), dash=4, gap=4)
    # parachute (event): orange canopy, lines, pilot
    px, py = int(w * 0.70), int(h * 0.30)
    d.pieslice([px - 24, py - 12, px + 24, py + 14], 180, 360, fill=(232, 110, 40))
    d.line([(px - 22, py + 1), (px, py + 26)], fill=(60, 60, 60))
    d.line([(px + 22, py + 1), (px, py + 26)], fill=(60, 60, 60))
    d.line([(px, py), (px, py + 26)], fill=(60, 60, 60))
    d.ellipse([px - 3, py + 25, px + 3, py + 31], fill=(40, 40, 44))
    d.line([(px, py + 31), (px, py + 40)], fill=(40, 40, 44), width=2)


def sc_fort(d, w, h, s):
    vgrad(d, (0, 0, w, h), (52, 56, 88), (196, 116, 66))
    d.ellipse([int(w * 0.78), int(h * 0.52), int(w * 0.78) + 16, int(h * 0.52) + 16], fill=(232, 168, 96))
    # fort wall silhouette
    wy = int(h * 0.74)
    d.rectangle([0, wy, w, h], fill=(30, 26, 30))
    for bx in range(6, w - 10, 26):
        d.rectangle([bx, wy - 7, bx + 12, wy], fill=(30, 26, 30))
    # flagpole + flag at the wall's centre
    cx = w // 2
    d.line([(cx, wy - 46), (cx, wy)], fill=(16, 14, 16), width=2)
    d.polygon([(cx, wy - 46), (cx + 24, wy - 40), (cx, wy - 33)], fill=(150, 44, 48))
    # ground shadow band
    d.rectangle([0, h - 5, w, h], fill=(20, 17, 20))


def sc_nightdam(d, w, h, s):
    vgrad(d, (0, 0, w, h), (14, 22, 44), (30, 44, 74))
    for i, (sx, sy) in enumerate(((20, 10), (70, 6), (130, 14), (210, 8), (260, 16))):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(210, 218, 235))
    ridge(d, w, h, int(h * 0.62), (10, 16, 30), 11, 7)
    # dam wall across the river
    dy = int(h * 0.66)
    d.polygon([(0, dy + 16), (int(w * 0.5), dy), (w, dy + 16), (w, h), (0, h)], fill=(52, 62, 84))
    for wx in range(14, w - 8, 26):  # lit windows on the dam
        d.rectangle([wx, dy + 12, wx + 4, dy + 16], fill=(240, 200, 110))
    vgrad(d, (0, int(h * 0.86), w, h), (24, 40, 70), (16, 28, 52))
    # drones + interception arcs (event)
    for dx, dyy in ((int(w * 0.22), int(h * 0.24)), (int(w * 0.62), int(h * 0.16))):
        d.polygon([(dx, dyy), (dx + 16, dyy + 3), (dx + 8, dyy + 8)], fill=(150, 164, 190))
        dashed(d, [(dx + 8, dyy + 8), (dx + 26, int(h * 0.52)), (dx + 40, dy + 4)],
               (240, 190, 90), dash=4, gap=3)
        d.polygon([(dx + 38, dy), (dx + 42, dy + 6), (dx + 46, dy), (dx + 42, dy - 4)],
                  fill=(250, 214, 120))


def sc_sea(d, w, h, s):
    vgrad(d, (0, 0, w, int(h * 0.55)), (206, 228, 240), (228, 240, 246))
    vgrad(d, (0, int(h * 0.55), w, h), (120, 168, 196), (88, 140, 176))
    waves(d, w, int(h * 0.62), h - 2, (170, 205, 225), gap=6)
    # tanker (subject): hull, deck, superstructure
    hy = int(h * 0.60)
    d.polygon([(int(w * 0.10), hy), (int(w * 0.86), hy), (int(w * 0.80), hy + 13),
               (int(w * 0.16), hy + 13)], fill=(40, 44, 52))
    d.rectangle([int(w * 0.14), hy - 4, int(w * 0.78), hy], fill=(96, 52, 44))
    d.rectangle([int(w * 0.66), hy - 16, int(w * 0.76), hy - 4], fill=(228, 228, 224))
    d.rectangle([int(w * 0.70), hy - 22, int(w * 0.73), hy - 16], fill=(60, 60, 64))
    for px in (0.24, 0.36, 0.48, 0.58):
        d.line([(int(w * px), hy - 4), (int(w * px), hy - 9)], fill=(60, 60, 64), width=2)
    # flame + smoke at the bow (event)
    fx = int(w * 0.80)
    d.polygon([(fx, hy - 2), (fx + 7, hy - 18), (fx + 13, hy - 2)], fill=(238, 120, 36))
    d.polygon([(fx + 3, hy - 2), (fx + 7, hy - 11), (fx + 10, hy - 2)], fill=(250, 190, 70))
    smoke(d, fx + 8, hy - 22, (105, 100, 96), n=5, r0=5, dx=7, dy=-5)


def sc_pool(d, w, h, s):
    vgrad(d, (0, 0, w, h), (150, 205, 228), (120, 188, 216))
    # lane lines
    for i in range(1, 5):
        yy = int(h * (0.18 + i * 0.17))
        d.line([(0, yy), (w, yy)], fill=(226, 240, 246), width=2)
        for xx in range(4, w, 16):
            d.ellipse([xx, yy - 2, xx + 5, yy + 2], fill=(216, 84, 74) if (xx // 16) % 2 else (240, 240, 240))
    # bunting across the top
    for xx in range(0, w, 18):
        d.polygon([(xx, 2), (xx + 16, 2), (xx + 8, 11)], fill=(216, 84, 74) if (xx // 18) % 2 else (250, 200, 80))
    # swimmer mid-stroke (subject)
    sx, sy = int(w * 0.42), int(h * 0.52)
    d.ellipse([sx, sy - 4, sx + 10, sy + 4], fill=(36, 44, 54))
    d.arc([sx - 8, sy - 14, sx + 16, sy + 8], 300, 60, fill=(36, 44, 54), width=3)
    d.line([(sx + 4, sy + 3), (sx + 20, sy + 10)], fill=(36, 44, 54), width=3)
    for xx in (sx - 14, sx + 24, sx + 34):
        d.arc([xx, sy + 6, xx + 12, sy + 13], 180, 360, fill=(235, 246, 250))


def sc_rain(d, w, h, s):
    vgrad(d, (0, 0, w, h), (86, 100, 116), (64, 78, 94))
    # tents row (subject)
    ty = int(h * 0.66)
    for i, tx in enumerate((int(w * 0.06), int(w * 0.34), int(w * 0.62))):
        tw = int(w * 0.26)
        d.polygon([(tx, ty), (tx + tw // 2, ty - 24), (tx + tw, ty)], fill=(168, 160, 140) if i != 1 else (150, 148, 138))
        d.polygon([(tx + tw // 2 - 5, ty), (tx + tw // 2, ty - 12), (tx + tw // 2 + 5, ty)], fill=(70, 66, 58))
    # rain streaks (event)
    for i in range(46):
        rx = (i * 37) % w
        ry = (i * 23) % int(h * 0.62)
        d.line([(rx, ry), (rx - 3, ry + 8)], fill=(178, 196, 210))
    # flood water foreground
    vgrad(d, (0, ty + 2, w, h), (70, 96, 116), (52, 76, 98))
    waves(d, w, ty + 6, h - 2, (140, 165, 185), gap=6)


def sc_ballot(d, w, h, s):
    vgrad(d, (0, 0, w, h), (246, 238, 218), (238, 226, 198))
    skyline(d, w, int(h * 0.30), (226, 212, 182), 5, 6, 14)
    # ballot box (subject)
    bx, by = int(w * 0.34), int(h * 0.52)
    bw, bh = int(w * 0.34), int(h * 0.36)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(146, 104, 62))
    d.rectangle([bx, by, bx + bw, by + 7], fill=(116, 80, 44))
    d.rectangle([bx + bw // 2 - 16, by + 2, bx + bw // 2 + 16, by + 5], fill=(40, 32, 24))
    # falling ballot paper with a tick (event)
    px, py = bx + bw // 2 - 11, int(h * 0.16)
    d.rectangle([px, py, px + 22, py + 26], fill=(252, 250, 244), outline=(150, 140, 120))
    d.line([(px + 5, py + 13), (px + 10, py + 19), (px + 18, py + 6)], fill=(33, 118, 62), width=2)
    # queue silhouettes
    for qx in (int(w * 0.10), int(w * 0.82)):
        d.ellipse([qx, int(h * 0.56), qx + 8, int(h * 0.56) + 8], fill=(70, 62, 52))
        d.rectangle([qx + 1, int(h * 0.56) + 8, qx + 7, int(h * 0.56) + 22], fill=(70, 62, 52))


def sc_factory(d, w, h, s):
    vgrad(d, (0, 0, w, h), (196, 220, 236), (226, 236, 242))
    skyline(d, w, int(h * 0.34), (170, 190, 205), 9, 6, 16)
    gy = int(h * 0.78)
    # factory block + chimneys (subject)
    d.rectangle([int(w * 0.10), gy - 26, int(w * 0.62), gy], fill=(88, 96, 108))
    for i in range(5):
        wx = int(w * 0.14) + i * 22
        d.rectangle([wx, gy - 18, wx + 10, gy - 8], fill=(240, 205, 120))
    for cx in (int(w * 0.68), int(w * 0.78)):
        d.rectangle([cx, gy - 46, cx + 10, gy], fill=(96, 100, 108))
        d.rectangle([cx - 1, gy - 49, cx + 11, gy - 46], fill=(178, 60, 54))
    smoke(d, int(w * 0.70), gy - 54, (205, 210, 214), n=4, r0=4, dx=6, dy=-4)
    # crane
    d.line([(int(w * 0.88), gy), (int(w * 0.88), gy - 40)], fill=(70, 74, 82), width=2)
    d.line([(int(w * 0.88), gy - 40), (int(w * 0.97), gy - 40)], fill=(70, 74, 82), width=2)
    d.rectangle([0, gy, w, h], fill=(150, 158, 150))


def sc_clinic(d, w, h, s):
    vgrad(d, (0, 0, w, h), (244, 240, 226), (236, 230, 210))
    # hospital facade (subject)
    bx, by = int(w * 0.24), int(h * 0.18)
    bw, bh = int(w * 0.52), int(h * 0.58)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 236, 228), outline=(170, 164, 148))
    for r_ in range(2):
        for c_ in range(3):
            wx = bx + 10 + c_ * (bw - 20) // 3
            wy = by + 8 + r_ * (bh // 2)
            d.rectangle([wx, wy, wx + (bw - 20) // 3 - 8, wy + 12], fill=(168, 198, 214))
    d.rectangle([bx + bw // 2 - 7, by + bh - 16, bx + bw // 2 + 7, by + bh], fill=(120, 110, 96))
    # red-cross medallion (event marker)
    cx, cy, r = int(w * 0.80), int(h * 0.30), 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 250, 244), outline=(178, 38, 38), width=2)
    d.rectangle([cx - 2, cy - 7, cx + 2, cy + 7], fill=(196, 40, 44))
    d.rectangle([cx - 7, cy - 2, cx + 7, cy + 2], fill=(196, 40, 44))
    d.rectangle([0, int(h * 0.80), w, h], fill=(206, 200, 178))


def sc_quake(d, w, h, s):
    vgrad(d, (0, 0, w, h), (58, 52, 66), (96, 74, 62))
    ridge(d, w, h, int(h * 0.52), (40, 36, 44), 17, 8)
    # seismic trace (subject)
    pts = []
    for i in range(41):
        x = int(w * 0.06) + i * (int(w * 0.88) // 40)
        amp = 2 if i < 12 else (13 if 16 <= i <= 22 else 5)
        y = int(h * 0.60) + (amp if i % 2 else -amp)
        pts.append((x, y))
    d.line(pts, fill=(240, 120, 70), width=2)
    # cracked ground (foreground)
    gy = int(h * 0.80)
    d.rectangle([0, gy, w, h], fill=(44, 36, 34))
    for cx0 in (int(w * 0.2), int(w * 0.52), int(w * 0.8)):
        d.line([(cx0, gy), (cx0 + 8, gy + 8), (cx0 + 2, gy + 14), (cx0 + 12, h - 2)],
               fill=(16, 12, 12), width=2)


SCENES = {
    "blast": sc_blast, "air": sc_air, "fort": sc_fort, "nightdam": sc_nightdam,
    "sea": sc_sea, "pool": sc_pool, "rain": sc_rain, "ballot": sc_ballot,
    "factory": sc_factory, "clinic": sc_clinic, "quake": sc_quake,
}


# ------------------------------------------------------------- diagrams
CHART_AUDIT = []   # (story no, value, point_y, label_top_y)
SPLIT_AUDIT = []   # (story no, name, share, width_px, seg_col, label_col)


def dia_chart(d, w, h, s, zone):
    d.rectangle([0, 0, w, h], fill=WHITE_DIAG)
    pts_in = s["chart"]
    vals = [v for _, v in pts_in]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.25 or 1
    lo -= pad
    hi += pad
    x0, x1 = 10, w - 10
    y0, y1 = 20, h - 14  # plot area; labels sit above points
    def X(i):
        return x0 + (x1 - x0) * i / (len(pts_in) - 1)
    def Y(v):
        return y1 - (v - lo) / (hi - lo) * (y1 - y0)
    d.line([(x0, y1), (x1, y1)], fill=(170, 164, 148))
    coords = [(X(i), Y(v)) for i, (_, v) in enumerate(pts_in)]
    d.line(coords, fill=(178, 38, 38), width=2)
    f_lab = F("sans_cb", 10)
    f_val = F("sans_b", 10)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for i, ((lab, v), (cx, cy)) in enumerate(zip(pts_in, coords)):
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(178, 38, 38))
        vtxt = f"{v:,}"
        tw = probe.textlength(vtxt, font=f_val)
        lx = min(max(cx - tw / 2, 2), w - tw - 2)
        d.text((lx, cy - 14), vtxt, font=f_val, fill=INK)
        lw = probe.textlength(lab, font=f_lab)
        lx2 = min(max(cx - lw / 2, 2), w - lw - 2)
        d.text((lx2, h - 11), lab, font=f_lab, fill=GREY)
        CHART_AUDIT.append((s["no"], v, cy, cy - 14))
    d.text((w - 8, 1), s["chart_unit"], font=F("sans_cb", 8), fill=GREY, anchor="ra")


def dia_split(d, w, h, s, zone):
    d.rectangle([0, 0, w, h], fill=WHITE_DIAG)
    segs = s["split"]
    bx0, bx1 = 8, w - 8
    by0, by1 = 6, h - 15
    cols = [(46, 128, 74), (178, 52, 48), (206, 200, 182)]
    total = sum(v for _, v in segs)
    x = bx0
    f_lab = F("sans_cb", 9)
    for i, (name, share) in enumerate(segs):
        wid = (bx1 - bx0) * share / total
        col = cols[i % len(cols)]
        d.rectangle([x, by0, x + wid, by1], fill=col)
        lc = seg_label_col(col)
        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        tw = probe.textlength(name, font=f_lab)
        if tw <= wid - 6:
            d.text((x + (wid - tw) / 2, by0 + (by1 - by0 - 11) / 2), name, font=f_lab, fill=lc)
        SPLIT_AUDIT.append((s["no"], name, share, round(wid, 1), col, lc))
        x += wid
    d.text((8, h - 11), "OTHERS 16.5 - OF 199,126 VOTES COUNTED", font=F("sans_c", 8), fill=GREY)


DIAGRAMS = {"chart": dia_chart, "split": dia_split}
WHITE_KINDS = {"chart", "split", "kpi_bar", "minimap"}

# ------------------------------------------------------------------ map
MAP_COLS, MAP_ROWS_N = 82, 28
PIN_AUDIT = []  # (no, lon, lat, anchor_xy, final_xy, cell_land, offset_px)


def land_cell(lon, lat):
    c = int((lon + 180) / 4.39)
    r = int((82 - lat) / 5)
    if not (0 <= r < MAP_ROWS_N and 0 <= c < MAP_COLS):
        return False
    return any(a <= c <= b for a, b in C.MAP_SPANS.get(r, []))


def draw_map(td, box):
    x0, y0, x1, y1 = box
    td.text((x0, y0), "WHERE IT HAPPENED", F("sans_cb", 10), INK, "map")
    mx0, my0 = x0 + 3, y0 + 15
    mw, mh = (x1 - x0) - 6, 92
    td.d.rectangle([mx0 - 2, my0 - 2, mx0 + mw + 2, my0 + mh + 2], outline=LGREY)
    pitch_x = mw / MAP_COLS
    pitch_y = mh / MAP_ROWS_N
    for r, spans in C.MAP_SPANS.items():
        for a, b in spans:
            for c in range(a, b + 1):
                cx = mx0 + (c + 0.5) * pitch_x
                cy = my0 + (r + 0.5) * pitch_y
                td.d.ellipse([cx - 1.1, cy - 1.1, cx + 1.1, cy + 1.1], fill=(52, 64, 88))
    offsets = {1: (16, -16), 2: (0, -6), 7: (22, 14), 8: (5, -1), 9: (0, 2),
               11: (-8, -6), 10: (-10, 0), 13: (0, -8)}
    finals = {}
    for s in C.FEATURED:
        lon, lat, expect = s["pin"]
        ax = mx0 + (lon + 180) / 360.0 * mw
        ay = my0 + (82 - lat) / 140.0 * mh
        dx, dy = offsets.get(s["no"], (0, 0))
        fx, fy = ax + dx, ay + dy
        finals[s["no"]] = (fx, fy)
        PIN_AUDIT.append((s["no"], lon, lat, (round(ax, 1), round(ay, 1)),
                          (round(fx, 1), round(fy, 1)), land_cell(lon, lat),
                          round(math.hypot(dx, dy), 1), expect))
    for s in C.FEATURED:  # leader lines first, pins last
        fx, fy = finals[s["no"]]
        lon, lat, _ = s["pin"]
        ax = mx0 + (lon + 180) / 360.0 * mw
        ay = my0 + (82 - lat) / 140.0 * mh
        if (fx, fy) != (ax, ay):
            td.d.line([(ax, ay), (fx, fy)], fill=(120, 116, 104), width=1)
    f_pin = F("sans_b", 7)
    for s in C.FEATURED:
        fx, fy = finals[s["no"]]
        r = 5.5
        td.d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=RED, outline=(255, 252, 244), width=1)
        td.text((fx, fy - 3.5), str(s["no"]), f_pin, (255, 255, 255), "map", anchor="ma")
    text_block(td, x0, my0 + mh + 6, C.MAP_PLACES, F("sans_c", 8), GREY,
               x1 - x0, "map", 3, 10, "map places")


# ----------------------------------------------------------------- cards
SAFE = 22  # top safe band: badge + pill only


def pill(td, x_right, y, label):
    f = F("sans_cb", 8)
    tw = td.d.textlength(label, font=f)
    w_ = tw + 10
    td.d.rounded_rectangle([x_right - w_, y, x_right, y + 13], 6, fill=PILL[label])
    td.text((x_right - w_ + 5, y + 2.5), label, f, (255, 255, 255), "pill")
    return w_


def badge(td, x, y, no):
    td.d.ellipse([x, y, x + 19, y + 19], fill=NAVY)
    td.text((x + 9.5, y + 4), str(no), F("sans_b", 9), (255, 255, 255), "badge", anchor="ma")


def draw_card(img, td, s, x, y, w, h, lead):
    td.d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=(178, 170, 150))
    badge(td, x + 5, y + 2, s["no"])
    pill(td, x + w - 5, y + 4, s["certainty"])
    pic_h = 66 if lead else 46
    pic = (x + 5, y + SAFE + 2, x + w - 5, y + SAFE + 2 + pic_h)
    layer = Image.new("RGB", (pic[2] - pic[0], pic[3] - pic[1]), PAPER)
    ld = ImageDraw.Draw(layer)
    zone = f"card{s['no']}"
    if s["scene"] in DIAGRAMS:
        DIAGRAMS[s["scene"]](ld, pic[2] - pic[0], pic[3] - pic[1], s, zone)
    else:
        SCENES[s["scene"]](ld, pic[2] - pic[0], pic[3] - pic[1], s)
    img.paste(layer, (pic[0], pic[1]))  # layer is exactly the box: clipped
    # dark caption banner on the picture's bottom edge (Phase 3 form)
    bh = 13 if lead else 11
    td.d.rectangle([pic[0], pic[3] - bh, pic[2], pic[3]], fill=NAVY)
    td.text((pic[0] + 5, pic[3] - bh + (2 if lead else 1)), s["banner"],
            F("sans_cb", 9 if lead else 8), (255, 246, 224), zone)
    ty = pic[3] + 4
    td.text((x + 6, ty), f"{s['region']} - {s['category']}", F("sans_cb", 7.5), GREY, zone)
    ty += 10
    if lead:
        ty += text_block(td, x + 6, ty, s["headline"], F("serif_b", 15), INK,
                         w - 12, zone, 2, 17.5, f"card{s['no']} headline")
        ty += 3
        ty += text_block(td, x + 6, ty, s["deck"], F("sans", 9), (52, 50, 46),
                         w - 12, zone, 2, 11.5, f"card{s['no']} deck")
        ty += 3
        ty += text_block(td, x + 6, ty, s["why"], F("sans", 8), (84, 72, 52),
                         w - 12, zone, 2, 10, f"card{s['no']} why")
    else:
        ty += text_block(td, x + 6, ty, s["headline"], F("serif_b", 11), INK,
                         w - 12, zone, 2, 13.5, f"card{s['no']} headline")
        ty += 2
        ty += text_block(td, x + 6, ty, s["deck"], F("sans", 8), (52, 50, 46),
                         w - 12, zone, 3, 10.5, f"card{s['no']} deck")
    td.text((x + 6, y + h - 11), s["source"], F("sans_c", 7.5), GREY, zone)
    if ty > y + h - 12:
        qa_fail("card overflow", f"card {s['no']}: text ends {ty}, card bottom {y + h - 12}")


# ------------------------------------------------------------- assembly
def tally_line():
    counts = {}
    for s in C.FEATURED:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for _, reg, *_ in C.BRIEFS:
        counts[reg] = counts.get(reg, 0) + 1
    total = len(C.FEATURED) + len(C.BRIEFS)
    order = ["EUROPE", "ASIA", "MIDDLE EAST", "N. AMERICA", "LATIN AMERICA",
             "AFRICA", "OCEANIA", "WORLD"]
    parts = [f"{total} STORIES"]
    for reg in order:
        if counts.get(reg):
            parts.append(f"{reg} {counts[reg]}")
    return " - ".join(parts), counts, total


def build():
    img = Image.new("RGB", (W, H), PAPER)
    td = TD(img)
    d = td.d

    # masthead (dark band)
    d.rectangle([MARGIN, 10, W - MARGIN, 48], fill=NAVY)
    td.text((MARGIN + 14, 17), C.PAPER_NAME, F("masthead", 24), (250, 244, 226), "masthead")
    td.text((W - MARGIN - 14, 24), "ONE PAGE - ONE DAY", F("sans_cb", 9),
            (196, 188, 168), "masthead", anchor="ra")

    # date (largest type) + red rule + red italic subhead
    td.text((W / 2, 54), C.DATE_LINE, F("masthead", 34), INK, "date", anchor="ma")
    d.rectangle([MARGIN, 92, W - MARGIN, 94], fill=RED)
    text_block(td, MARGIN, 98, C.SUBHEAD, F("serif_i", 13), RED, INNER, "subhead", 2, 15, "subhead")

    # region tally
    tally, counts, total = tally_line()
    td.text((W / 2, 128), tally, F("sans_cb", 10), (70, 66, 58), "tally", anchor="ma")

    # THE DAY IN NUMBERS (dark band, Phase 3 form)
    d.rectangle([MARGIN, 142, W - MARGIN, 186], fill=NAVY)
    td.text((MARGIN + 10, 152), "THE DAY IN", F("sans_cb", 10), (240, 200, 110), "numbers")
    td.text((MARGIN + 10, 165), "NUMBERS", F("sans_cb", 10), (240, 200, 110), "numbers")
    cell_w = (INNER - 104) / 6
    for i, (fig, cap, _no) in enumerate(C.NUMBERS):
        cx = MARGIN + 104 + i * cell_w
        if i:
            d.line([(cx - 6, 150), (cx - 6, 176)], fill=NAVY2)
        td.text((cx, 148), fig, F("serif_b", 17), (250, 244, 226), "numbers")
        text_block(td, cx, 167, cap, F("sans_c", 7), (196, 188, 168),
                   cell_w - 10, "numbers", 2, 8.5, f"numbers caption {fig}")

    # UTC TIMELINE (dark band, one row)
    d.rectangle([MARGIN, 188, W - MARGIN, 212], fill=NAVY2)
    cell_w = INNER / 6
    for i, (tm, txt, _no) in enumerate(C.TIMELINE):
        cx = MARGIN + i * cell_w + 8
        if i:
            d.line([(MARGIN + i * cell_w, 192), (MARGIN + i * cell_w, 208)], fill=NAVY)
        td.text((cx, 191), tm, F("sans_cb", 9), (240, 200, 110), "timeline")
        td.text((cx, 201), txt, F("sans_c", 7.5), (240, 238, 228), "timeline")

    # leads
    lead_w, lead_h, lead_y = 321, 200, 220
    for i, s in enumerate(C.FEATURED[:3]):
        draw_card(img, td, s, MARGIN + i * (lead_w + 10), lead_y, lead_w, lead_h, True)

    # middle tier: 5 x 2
    mid_w, mid_h = 190, 158
    for j, s in enumerate(C.FEATURED[3:]):
        r, c_ = divmod(j, 5)
        draw_card(img, td, s, MARGIN + c_ * (mid_w + 8), 430 + r * (mid_h + 8),
                  mid_w, mid_h, False)

    # bottom zone: map box + legend box (left), ALSO (right)
    draw_map(td, (MARGIN, 762, 266, 912))
    d.rectangle([MARGIN, 920, 266, 982], outline=(178, 170, 150))
    td.text((MARGIN + 8, 926), "READING THE LABELS", F("sans_cb", 9), INK, "legend")
    text_block(td, MARGIN + 8, 940, C.LEGEND, F("sans_c", 8), (70, 66, 58),
               230, "legend", 5, 10, "legend")

    ax = 278
    td.text((ax, 764), f"ALSO ON SATURDAY - {len(C.BRIEFS)} MORE", F("sans_cb", 10), INK, "also")
    d.rectangle([ax, 778, W - MARGIN, 779], fill=LGREY)
    col_w, col_gap = 236, 9
    col_x = [ax, ax + col_w + col_gap, ax + 2 * (col_w + col_gap)]
    col_y = [779, 779, 779]
    col = 0
    f_br = F("sans", 8)
    for (no, _reg, cert, text, src) in C.BRIEFS:
        full = f"{text} - {src}"
        lines = wrap(full, f_br, col_w - 26, d)
        need = len(lines) * 10 + 2
        if col_y[col] + need > 982 and col < 2:
            col += 1
        if col_y[col] + need > 982:
            qa_fail("also overflow", f"brief {no} does not fit")
        x = col_x[col]
        y = col_y[col]
        d.rectangle([x, y + 2, x + 6, y + 8], fill=PILL[cert])
        td.text((x + 9, y), str(no), F("sans_b", 8), NAVY, "also")
        for i, ln in enumerate(lines):
            td.text((x + 26, y + i * 10), ln, f_br, (44, 42, 38), "also")
        col_y[col] = y + need

    # DATE CHECK footer
    fy = 988
    d.rectangle([MARGIN, fy, 108, 1018], fill=RED)
    td.text((64, fy + 10), "DATE CHECK", F("sans_b", 9), (255, 255, 255), "footer", anchor="ma")
    ly = fy + 1
    for label, text in C.DATE_CHECK_LINES:
        td.text((116, ly), label, F("sans_b", 8), RED, "footer")
        lw = d.textlength(label, font=F("sans_b", 8)) + 5
        text_block(td, 116 + lw, ly, text, F("sans", 8), (44, 42, 38),
                   W - MARGIN - 116 - lw, "footer", 1, 10, f"datecheck {label}")
        ly += 10.5

    return img, td, counts, total


# ------------------------------------------------------------------- QA
def run_qa(td, counts, total):
    # masthead string
    if C.PAPER_NAME != "THE DAY'S WORLD":
        qa_fail("masthead", f"PAPER_NAME is {C.PAPER_NAME!r}")
    # header/tally clearance: tally text bbox must not touch the bands
    for zone, s, bb in td.boxes:
        if zone == "tally" and not (126 <= bb[1] and bb[3] <= 140):
            qa_fail("tally clearance", f"tally bbox {bb}")
    # text-BBox collisions per zone (>=2px in both axes fail; 1px graze warns)
    from collections import defaultdict
    zones = defaultdict(list)
    for zone, s, bb in td.boxes:
        zones[zone].append((s, bb))
    for zone, items in zones.items():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (s1, b1), (s2, b2) = items[i], items[j]
                ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
                oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
                if ox >= 2 and oy >= 2:
                    qa_fail("bbox collision", f"{zone}: {s1[:24]!r} x {s2[:24]!r} overlap {ox}x{oy}")
                elif ox >= 1 and oy >= 1:
                    qa_warn("bbox graze", f"{zone}: {s1[:24]!r} x {s2[:24]!r} {ox}x{oy}")
    # sources 100%
    for s in C.FEATURED:
        if not s["source"].strip():
            qa_fail("sources", f"featured {s['no']} blank source")
    for (no, _r, _c, _t, src) in C.BRIEFS:
        if not src.strip():
            qa_fail("sources", f"brief {no} blank source")
    # sign audit: every declared figure appears in its card's own text
    for s in C.FEATURED:
        blob = (s["headline"] + " " + s["deck"] + " " + s["banner"] + " " + (s["why"] or "")).replace(",", "")
        for fig in s["figs"]:
            if fig.replace(",", "") not in blob:
                qa_fail("sign audit", f"card {s['no']}: figure {fig} not in card text")
    for fig, cap, no in C.NUMBERS:
        card_text = [x["headline"] + x["deck"] + x["banner"] + (x["why"] or "") for x in C.FEATURED if x["no"] == no][0]
        if fig.lower() not in cap.lower() and fig.lower() not in card_text.lower():
            qa_fail("sign audit", f"numbers band: {fig} not backed by card {no}")
    # chart-direction audit: value order == point order == label order
    for a in range(len(CHART_AUDIT)):
        for b in range(a + 1, len(CHART_AUDIT)):
            _n1, v1, p1, l1 = CHART_AUDIT[a]
            _n2, v2, p2, l2 = CHART_AUDIT[b]
            if (v1 - v2) * (p1 - p2) > 0:
                qa_fail("chart direction", f"point order contradicts values {v1} vs {v2}")
            if (v1 - v2) * (l1 - l2) > 0:
                qa_fail("chart direction", f"label order contradicts values {v1} vs {v2}")
    # split audit: widths proportional, labels legible by luminance rule
    for (no, name, share, wid, col, lc) in SPLIT_AUDIT:
        expect = (190 - 10 - 16) * share / 100.0
        if abs(wid - expect) > 2.5:
            qa_fail("split audit", f"card {no} {name}: width {wid} vs expected {expect:.1f}")
        if lc != seg_label_col(col):
            qa_fail("split audit", f"card {no} {name}: label colour breaks luminance rule")
    # pin set = featured 13
    pin_nos = sorted(p[0] for p in PIN_AUDIT)
    if pin_nos != [s["no"] for s in C.FEATURED]:
        qa_fail("pin set", f"pins {pin_nos}")
    # pin geography + spacing + inside box
    for (no, lon, lat, anch, fin, land, off, expect) in PIN_AUDIT:
        if expect == "land" and not land:
            qa_fail("pin geography", f"pin {no} ({lon},{lat}) anchor not on land")
        if expect == "sea" and land:
            qa_fail("pin geography", f"pin {no} ({lon},{lat}) should be at sea, anchor on land")
        if not (23 + 5.5 <= fin[0] <= 263 - 5.5 and 777 + 5.5 <= fin[1] <= 869 - 5.5):
            qa_fail("pin geography", f"pin {no} final position {fin} leaves the map box")
    finals = {p[0]: p[4] for p in PIN_AUDIT}
    nos = list(finals)
    for i in range(len(nos)):
        for j in range(i + 1, len(nos)):
            (x1, y1), (x2, y2) = finals[nos[i]], finals[nos[j]]
            dist = math.hypot(x1 - x2, y1 - y2)
            if dist < 12:
                qa_fail("pin spacing", f"pins {nos[i]} and {nos[j]} are {dist:.1f}px apart")
    # timeline <-> page consistency
    on_page = {s["no"] for s in C.FEATURED} | {b[0] for b in C.BRIEFS}
    for tm, txt, no in C.TIMELINE:
        if no not in on_page:
            qa_fail("timeline consistency", f"{tm} {txt} names story {no}, not on page")
    # white-diagram count in the middle tier
    white_mid = sum(1 for s in C.FEATURED[3:] if s["scene"] in WHITE_KINDS)
    if white_mid > 3:
        qa_fail("white diagrams", f"{white_mid} in middle tier (cap 3)")
    white_all = sum(1 for s in C.FEATURED if s["scene"] in WHITE_KINDS)
    QA_LOG.append(f"white diagrams: {white_all} featured, {white_mid} in middle tier")
    # lead treatments
    lead_kinds = [s["scene"] for s in C.FEATURED[:3]]
    if sum(1 for k in lead_kinds if k in WHITE_KINDS) > 1:
        qa_fail("lead treatments", f"leads are {lead_kinds}")
    QA_LOG.append(f"lead treatments: {lead_kinds} (all composite scenes)")
    # middle light:dark
    mid = C.FEATURED[3:]
    lights = sum(1 for s in mid if s["base"] == "light")
    QA_LOG.append(f"middle light:dark = {lights}:{len(mid) - lights}")
    if lights < 4 or lights > 8:
        qa_fail("light/dark", f"middle tier light count {lights} of 10")
    # region floors (macro)
    floor = {"EUROPE": 2, "ASIA": 2, "MIDDLE EAST": 2, "N. AMERICA": 2,
             "LATIN AMERICA": 2, "AFRICA": 2, "OCEANIA": 1}
    for reg, need in floor.items():
        if counts.get(reg, 0) < need:
            qa_fail("region floor", f"{reg} has {counts.get(reg, 0)}, floor {need}")
    outside = sum(1 for s in C.FEATURED if s["region"] not in ("EUROPE", "N. AMERICA", "MIDDLE EAST"))
    if outside < 4:
        qa_fail("region floor", f"featured outside EU/NA/ME = {outside} (need >=4)")
    QA_LOG.append(f"featured outside EU/NA/ME: {outside} of 13; total stories {total}")
    # tofu: every character exists in its font's cmap
    texts = [C.PAPER_NAME, C.DATE_LINE, C.SUBHEAD, C.LEGEND, C.MAP_PLACES]
    for s in C.FEATURED:
        texts += [s["headline"], s["deck"], s["banner"], s["source"], s["region"], s["category"]]
        if s["why"]:
            texts.append(s["why"])
    for (_n, _r, _c, t, src) in C.BRIEFS:
        texts += [t, src]
    for _f, cap, _n in C.NUMBERS:
        texts.append(cap)
    for tm, txt, _n in C.TIMELINE:
        texts += [tm, txt]
    for lab, t in C.DATE_CHECK_LINES:
        texts += [lab, t]
    used = set("".join(texts))
    for name in ("NotoSerifDisplay-Bold.ttf", "NotoSerifDisplay-Italic.ttf",
                 "NotoSerif-Bold.ttf", "NotoSerif-Regular.ttf", "NotoSans-Bold.ttf",
                 "NotoSans-Regular.ttf", "NotoSans-CondensedBold.ttf", "NotoSans-Condensed.ttf"):
        cmap = TTFont(os.path.join(FONTDIR, name)).getBestCmap()
        missing = [ch for ch in used if ord(ch) not in cmap]
        if missing:
            qa_fail("tofu", f"{name} lacks {missing}")


SUPPRESS = [False]


def main():
    img, td, counts, total = build()
    run_qa(td, counts, total)
    img.save(OUT)
    # byte-identical double render (QA collection suppressed on pass 2)
    SUPPRESS[0] = True
    img2, _td2, _c2, _t2 = build()
    SUPPRESS[0] = False
    import hashlib
    h1 = hashlib.sha256(img.tobytes()).hexdigest()
    h2 = hashlib.sha256(img2.tobytes()).hexdigest()
    if h1 != h2:
        qa_fail("double render", "two builds differ")
    QA_LOG.append(f"page.png sha256 (pixels): {h1[:16]}... size {os.path.getsize(OUT)} bytes")
    for line in QA_LOG:
        print("LOG:", line)
    for w_ in QA_WARN:
        print("WARN:", w_)
    if QA_FAIL:
        for f_ in QA_FAIL:
            print("FAIL:", f_)
        print(f"QA: {len(QA_FAIL)} failed")
        sys.exit(1)
    print("QA: all named checks passed")


if __name__ == "__main__":
    main()
