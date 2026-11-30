#!/usr/bin/env python3
"""news-image-20261129: one image summing up the world news of Sunday 29 November 2026.

Pure standard library. Draws a 1024x1024 newspaper front page with six verified
stories reported on 29 November 2026, and writes it to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader). No network, no clock,
no system randomness: every pixel is a deterministic function of the fixed
seed, so two runs write identical bytes.
"""

import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
SEED = 20261129
rng = random.Random(SEED)

buf = bytearray(W * H * 3)

# ---------------------------------------------------------------- canvas ----

def _clamp(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def px(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def blend_px(x, y, r, g, b, a):
    if 0 <= x < W and 0 <= y < H and a > 0.0:
        i = (y * W + x) * 3
        buf[i] = _clamp(int(buf[i] * (1.0 - a) + r * a))
        buf[i + 1] = _clamp(int(buf[i + 1] * (1.0 - a) + g * a))
        buf[i + 2] = _clamp(int(buf[i + 2] * (1.0 - a) + b * a))


def rect(x, y, w, h, color):
    r, g, b = color
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes((r, g, b)) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def vgrad(x, y, w, h, top, bottom):
    for yy in range(h):
        t = yy / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        rect(x, y + yy, w, 1, c)


def hgrad(x, y, w, h, left, right):
    for xx in range(w):
        t = xx / max(1, w - 1)
        c = tuple(int(left[k] + (right[k] - left[k]) * t) for k in range(3))
        rect(x + xx, y, 1, h, c)


def circle(cx, cy, rad, color, alpha=1.0):
    r, g, b = color
    for yy in range(cy - rad, cy + rad + 1):
        dy = yy - cy
        dx = int(math.sqrt(max(0, rad * rad - dy * dy)))
        for xx in range(cx - dx, cx + dx + 1):
            if alpha >= 1.0:
                px(xx, yy, r, g, b)
            else:
                blend_px(xx, yy, r, g, b, alpha)


def line(x0, y0, x1, y1, color, thick=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        rect(x - thick // 2, y - thick // 2, thick, thick, color)


def tri(x0, y0, x1, y1, x2, y2, color):
    pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    if ay == cy:
        return
    for yy in range(ay, cy + 1):
        if yy < by:
            t1 = (yy - ay) / max(1, by - ay)
            xa = ax + (bx - ax) * t1
        else:
            t1 = (yy - by) / max(1, cy - by)
            xa = bx + (cx - bx) * t1
        t2 = (yy - ay) / max(1, cy - ay)
        xb = ax + (cx - ax) * t2
        xlo, xhi = int(min(xa, xb)), int(max(xa, xb))
        rect(xlo, yy, xhi - xlo + 1, 1, color)


def ring(cx, cy, rad, color, thick=2):
    for a in range(0, 360, 2):
        th = math.radians(a)
        px(int(cx + rad * math.cos(th)), int(cy + rad * math.sin(th)),
           color[0], color[1], color[2])
        if thick > 1:
            px(int(cx + (rad - 1) * math.cos(th)), int(cy + (rad - 1) * math.sin(th)),
               color[0], color[1], color[2])


# ------------------------------------------------------------------ font ----

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(s, x, y, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def draw_text_center(s, y, scale, color, x0=0, x1=W):
    draw_text(s, x0 + (x1 - x0 - text_w(s, scale)) // 2, y, scale, color)


# ---------------------------------------------------------------- colors ----

NAVY = (14, 30, 58)
NAVY2 = (22, 44, 82)
CREAM = (247, 241, 222)
PAPER = (250, 246, 232)
GOLD = (212, 175, 88)
INK = (18, 24, 36)
WHITE = (255, 255, 255)
BAND = (16, 29, 51)
CAPTION = (207, 214, 228)
RED = (178, 34, 34)
GREEN = (46, 139, 87)

# ------------------------------------------------------------------ sky -----

def dawn_sky(x, y, w, h):
    vgrad(x, y, w, h, (246, 178, 110), (122, 84, 138))
    circle(x + int(w * 0.78), y + 34, 22, (255, 226, 150))
    circle(x + int(w * 0.78), y + 34, 30, (255, 226, 150), 0.25)
    for i in range(5):
        cx = x + 30 + i * 95 + rng.randint(-12, 12)
        cy = y + 22 + rng.randint(0, 30)
        circle(cx, cy, 16, (255, 214, 190), 0.55)
        circle(cx + 18, cy + 4, 12, (255, 214, 190), 0.55)


def night_sky(x, y, w, h):
    vgrad(x, y, w, h, (8, 16, 40), (30, 52, 96))
    for _ in range(70):
        sx = x + rng.randint(0, w - 1)
        sy = y + rng.randint(0, h // 2)
        s = rng.randint(1, 2)
        rect(sx, sy, s, s, (255, 244, 200) if rng.random() < 0.3 else (200, 215, 255))
    circle(x + int(w * 0.84), y + 26, 16, (235, 238, 245))
    circle(x + int(w * 0.84) - 6, y + 22, 14, (30, 52, 96))


def skyline(x, y, w, base_y, color, lit):
    bx = x
    while bx < x + w - 20:
        bw = rng.randint(22, 46)
        bh = rng.randint(28, 78)
        rect(bx, base_y - bh, bw, bh, color)
        for wy in range(base_y - bh + 6, base_y - 6, 12):
            for wx in range(bx + 4, bx + bw - 4, 10):
                if rng.random() < 0.45:
                    rect(wx, wy, 4, 5, lit)
        bx += bw + rng.randint(4, 12)


# ---------------------------------------------------------------- scenes ----

def scene_spain(px0, py0):
    dawn_sky(px0, py0, 500, 168)
    skyline(px0, py0, 500, py0 + 168, (52, 44, 66), (255, 205, 120))
    # Spanish flag waving on a pole
    line(px0 + 36, py0 + 30, px0 + 36, py0 + 96, (40, 32, 48), 3)
    for i in range(3):
        rect(px0 + 38, py0 + 32 + i * 12, 74, 12,
             (178, 34, 34) if i % 2 == 0 else (245, 197, 66))
    # ballot box with a ballot sliding in
    rect(px0 + 300, py0 + 96, 130, 62, (240, 236, 224))
    rect(px0 + 300, py0 + 96, 130, 10, (178, 34, 34))
    rect(px0 + 344, py0 + 92, 42, 6, (18, 24, 36))
    rect(px0 + 348, py0 + 62, 34, 30, (255, 255, 255))
    line(px0 + 352, py0 + 70, px0 + 374, py0 + 70, (178, 34, 34), 2)
    line(px0 + 352, py0 + 76, px0 + 374, py0 + 76, (60, 60, 60), 2)
    line(px0 + 352, py0 + 82, px0 + 366, py0 + 82, (60, 60, 60), 2)
    # voters queue, small silhouettes
    for i in range(4):
        vx = px0 + 130 + i * 34
        vy = py0 + 132
        circle(vx, vy - 22, 7, (30, 28, 44))
        rect(vx - 6, vy - 15, 12, 26, (30, 28, 44) if i % 2 else (96, 40, 44))
    rect(px0, py0 + 158, 500, 10, (60, 52, 58))


def scene_taiwan(px0, py0):
    night_sky(px0, py0, 500, 168)
    # Taipei 101: tapered tower with lit windows, gold-edged so it reads at a glance
    tx = px0 + 330
    for i in range(9):
        ww = 72 - i * 5
        rect(tx - ww // 2, py0 + 20 + i * 13, ww, 12, (44, 70, 122))
        rect(tx - ww // 2, py0 + 20 + i * 13, 2, 12, (212, 175, 88))
        for wx in range(tx - ww // 2 + 4, tx + ww // 2 - 4, 9):
            if rng.random() < 0.5:
                rect(wx, py0 + 24 + i * 13, 4, 5, (255, 214, 130))
    rect(tx - 4, py0 + 8, 8, 12, (24, 40, 74))
    rect(px0 + 40, py0 + 128, 260, 8, (16, 26, 52))
    skyline(px0, py0, 300, py0 + 168, (14, 24, 48), (255, 214, 130))
    # referendum result bars: YES 62 green, NO red
    rect(px0 + 28, py0 + 138, 150, 12, GREEN)
    rect(px0 + 178, py0 + 138, 92, 12, RED)
    draw_text("YES 62%", px0 + 30, py0 + 140, 1, WHITE)
    draw_text("NO", px0 + 182, py0 + 140, 1, WHITE)
    # ballot papers
    for i in range(3):
        rect(px0 + 60 + i * 26, py0 + 108 - i * 4, 22, 28, (245, 244, 238))
        line(px0 + 64 + i * 26, py0 + 116 - i * 4, px0 + 78 + i * 26, py0 + 116 - i * 4, (40, 40, 40), 1)


def scene_israel(px0, py0):
    vgrad(px0, py0, 500, 168, (232, 214, 170), (190, 164, 120))
    circle(px0 + 420, py0 + 30, 20, (255, 232, 170))
    # Knesset-like building with dome
    rect(px0 + 150, py0 + 96, 200, 62, (226, 214, 188))
    circle(px0 + 250, py0 + 96, 34, (226, 214, 188))
    rect(px0 + 150, py0 + 92, 200, 6, (120, 100, 70))
    for i in range(6):
        rect(px0 + 164 + i * 30, py0 + 112, 14, 46, (120, 100, 70))
    # two flags: blue-white with star
    for fx, flip in ((px0 + 70, 0), (px0 + 400, 0)):
        line(fx, py0 + 34, fx, py0 + 108, (60, 52, 44), 3)
        rect(fx + 2, py0 + 36, 62, 40, WHITE)
        rect(fx + 2, py0 + 36, 62, 7, (0, 56, 147))
        rect(fx + 2, py0 + 69, 62, 7, (0, 56, 147))
        tri(fx + 24, py0 + 46, fx + 42, py0 + 46, fx + 33, py0 + 66, (0, 56, 147))
        tri(fx + 24, py0 + 66, fx + 42, py0 + 66, fx + 33, py0 + 46, (0, 56, 147))
    # two figures shaking hands at centre
    for fx, col in ((px0 + 218, (30, 44, 72)), (px0 + 262, (72, 44, 30))):
        circle(fx, py0 + 118, 8, col)
        rect(fx - 8, py0 + 126, 16, 30, col)
    line(px0 + 226, py0 + 138, px0 + 254, py0 + 138, (18, 24, 36), 3)
    rect(px0, py0 + 158, 500, 10, (96, 82, 58))


def scene_kunar(px0, py0):
    vgrad(px0, py0, 500, 168, (168, 186, 208), (120, 138, 162))
    # layered mountains
    tri(px0 - 20, py0 + 168, px0 + 130, py0 + 30, px0 + 280, py0 + 168, (88, 104, 128))
    tri(px0 + 180, py0 + 168, px0 + 330, py0 + 52, px0 + 480, py0 + 168, (70, 86, 110))
    tri(px0 + 330, py0 + 168, px0 + 440, py0 + 78, px0 + 540, py0 + 168, (96, 110, 134))
    circle(px0 + 130, py0 + 34, 8, (240, 244, 248), 0.9)
    circle(px0 + 330, py0 + 56, 6, (240, 244, 248), 0.9)
    # valley floor and schoolhouse
    rect(px0, py0 + 128, 500, 40, (104, 116, 92))
    rect(px0 + 60, py0 + 96, 110, 40, (238, 232, 214))
    tri(px0 + 52, py0 + 96, px0 + 178, py0 + 96, px0 + 115, py0 + 70, (122, 62, 44))
    rect(px0 + 106, py0 + 112, 18, 24, (60, 44, 30))
    for wx in range(70, 160, 22):
        rect(px0 + wx, py0 + 104, 12, 10, (40, 52, 70))
    line(px0 + 178, py0 + 66, px0 + 178, py0 + 96, (60, 52, 44), 2)
    rect(px0 + 180, py0 + 68, 26, 16, (178, 34, 34))
    # ambulance with red cross and light beams
    rect(px0 + 300, py0 + 112, 120, 30, WHITE)
    rect(px0 + 300, py0 + 112, 120, 8, (178, 34, 34))
    rect(px0 + 344, py0 + 122, 8, 18, RED)
    rect(px0 + 338, py0 + 127, 20, 8, RED)
    circle(px0 + 322, py0 + 144, 8, (18, 24, 36))
    circle(px0 + 396, py0 + 144, 8, (18, 24, 36))
    circle(px0 + 360, py0 + 106, 6, (255, 80, 80))
    circle(px0 + 360, py0 + 106, 12, (255, 80, 80), 0.3)
    # dust puffs
    for i in range(6):
        circle(px0 + 220 + i * 14, py0 + 120 + (i % 2) * 8, 9, (200, 196, 182), 0.5)


def scene_quake(px0, py0):
    vgrad(px0, py0, 500, 168, (250, 196, 120), (214, 130, 80))
    circle(px0 + 90, py0 + 36, 24, (255, 240, 190))
    # ocean with wave bands
    vgrad(px0, py0 + 96, 500, 72, (36, 90, 140), (16, 48, 92))
    for r in range(6):
        yy = py0 + 102 + r * 11
        for xx in range(0, 500, 4):
            off = int(3 * math.sin((xx + r * 37) / 26.0))
            rect(px0 + xx, yy + off, 4, 2, (120, 190, 230) if r % 2 == 0 else (90, 160, 210))
    # cliff and cracked road
    tri(px0 + 300, py0 + 168, px0 + 500, py0 + 96, px0 + 500, py0 + 168, (122, 96, 70))
    tri(px0 + 320, py0 + 168, px0 + 500, py0 + 110, px0 + 500, py0 + 168, (96, 76, 56))
    line(px0 + 300, py0 + 120, px0 + 340, py0 + 140, (18, 24, 36), 3)
    line(px0 + 340, py0 + 140, px0 + 372, py0 + 128, (18, 24, 36), 3)
    line(px0 + 372, py0 + 128, px0 + 410, py0 + 150, (18, 24, 36), 3)
    # refinery towers with smoke
    for tx in (px0 + 330, px0 + 366, px0 + 402):
        rect(tx, py0 + 66, 16, 40, (70, 66, 60))
        rect(tx - 2, py0 + 60, 20, 8, (50, 46, 42))
    for i in range(7):
        circle(px0 + 338 + i * 10, py0 + 52 - i * 6, 12 + i, (120, 116, 108), 0.45)
    # seismograph strip
    rect(px0 + 20, py0 + 18, 190, 34, (12, 18, 30))
    lx = px0 + 24
    for s in range(46):
        amp = 2 if s < 30 else (14 if 30 <= s < 38 else 3)
        yy = py0 + 35 + int(amp * math.sin(s * 1.7))
        rect(lx + s * 4, yy, 4, 2, (90, 220, 140))
    draw_text("M 5.0", px0 + 24, py0 + 22, 1, (90, 220, 140))


def scene_davis(px0, py0):
    vgrad(px0, py0, 500, 168, (58, 110, 190), (24, 64, 128))
    # stadium crowd dots
    for _ in range(160):
        sx = px0 + rng.randint(0, 499)
        sy = py0 + rng.randint(6, 44)
        rect(sx, sy, 3, 3, (rng.randint(150, 255), rng.randint(120, 220), rng.randint(100, 200)))
    # tennis court in perspective
    rect(px0 + 40, py0 + 70, 420, 98, (52, 120, 88))
    rect(px0 + 70, py0 + 78, 360, 82, (44, 102, 170))
    line(px0 + 70, py0 + 78, px0 + 430, py0 + 78, WHITE, 2)
    line(px0 + 70, py0 + 160, px0 + 430, py0 + 160, WHITE, 2)
    line(px0 + 250, py0 + 78, px0 + 250, py0 + 160, WHITE, 2)
    line(px0 + 70, py0 + 119, px0 + 430, py0 + 119, WHITE, 2)
    # net
    rect(px0 + 40, py0 + 108, 420, 4, (20, 20, 26))
    for nx in range(px0 + 44, px0 + 456, 8):
        rect(nx, py0 + 112, 1, 8, (200, 200, 200))
    # serving player silhouette
    sx, sy = px0 + 150, py0 + 96
    circle(sx, sy - 26, 9, (16, 20, 30))
    rect(sx - 9, sy - 17, 18, 30, (16, 20, 30))
    line(sx - 8, sy + 12, sx - 16, sy + 34, (16, 20, 30), 5)
    line(sx + 8, sy + 12, sx + 18, sy + 34, (16, 20, 30), 5)
    line(sx + 8, sy - 12, sx + 34, sy - 30, (16, 20, 30), 5)
    line(sx + 34, sy - 30, sx + 44, sy - 44, (16, 20, 30), 3)
    circle(sx + 46, sy - 48, 6, (235, 220, 60))
    # scoreboard
    rect(px0 + 330, py0 + 12, 150, 34, (12, 18, 30))
    rect(px0 + 330, py0 + 12, 150, 3, GOLD)
    draw_text("ESP 2-0 GBR", px0 + 340, py0 + 22, 2, WHITE)


# ------------------------------------------------------------------ page ----

def panel(px0, py0, scene, tag, tag_color, title, cap1, cap2):
    rect(px0, py0, 500, 252, PAPER)
    scene(px0, py0)
    rect(px0, py0 + 168, 500, 84, BAND)
    rect(px0, py0 + 168, 500, 3, GOLD)
    # tag chip
    tw = text_w(tag, 2) + 16
    rect(px0 + 12, py0 + 10, tw, 20, tag_color)
    draw_text(tag, px0 + 20, py0 + 14, 2, WHITE)
    draw_text(title, px0 + 14, py0 + 180, 3, WHITE)
    draw_text(cap1, px0 + 14, py0 + 208, 2, CAPTION)
    draw_text(cap2, px0 + 14, py0 + 228, 2, CAPTION)


def build():
    # paper background
    rect(0, 0, W, H, PAPER)
    # masthead
    vgrad(0, 0, W, 112, NAVY, NAVY2)
    draw_text_center("THE WORLD IN ONE DAY", 16, 5, CREAM)
    draw_text_center("SUNDAY 29 NOVEMBER 2026", 62, 3, GOLD)
    rect(0, 106, W, 3, GOLD)
    rect(0, 111, W, 1, (8, 16, 32))
    # kicker strip
    rect(0, 112, W, 30, CREAM)
    draw_text_center("SIX STORIES THAT DEFINED THE DAY", 120, 2, INK)
    rect(0, 142, W, 2, INK)
    rect(0, 146, W, 1, INK)

    panels = [
        (scene_spain, "EUROPE", (178, 34, 34), "SPAIN VOTES TODAY",
         "SNAP ELECTION: 38.7M VOTERS", "350 SEATS, 176 FOR A MAJORITY"),
        (scene_taiwan, "ASIA", (24, 90, 160), "TAIWAN: KMT WINS LOCALS",
         "NUCLEAR VOTE PASSES, 62% YES", "YES 7.43M - NO 4.56M"),
        (scene_israel, "MIDDLE EAST", (0, 90, 60), "NETANYAHU OFFERS RIVAL",
         "EISENKOT FIRST AS PM IN UNITY DEAL", "ROTATION TALKS OPEN NOV 29"),
        (scene_kunar, "ASIA", (96, 60, 40), "BLAST BY SCHOOL IN KUNAR",
         "10 KILLED, 110 WOUNDED", "MOSTLY CHILDREN IN ASADABAD"),
        (scene_quake, "AMERICAS", (160, 90, 20), "5.0 QUAKE RATTLES L.A.",
         "TREMOR FELT ACROSS THE CITY", "4.5 AFTERSHOCK FOLLOWS"),
        (scene_davis, "SPORT", (30, 110, 60), "SPAIN INTO DAVIS CUP FINAL",
         "ALCARAZ WINS 6-2, 6-1", "SPAIN BEAT BRITAIN 2-0"),
    ]
    xs = [8, 516]
    ys = [150, 414, 678]
    for i, p in enumerate(panels):
        panel(xs[i % 2], ys[i // 2], *p)

    # bottom ticker
    rect(0, 942, W, 82, NAVY)
    rect(0, 942, W, 3, GOLD)
    draw_text_center("ALSO TODAY: CHESS TITLE LEVEL 2-2 AFTER GAME 4", 952, 2, CREAM)
    draw_text_center("MACY'S 100TH PARADE STEPS OFF AFTER STORM DELAY", 972, 2, CAPTION)
    draw_text_center("UK NET MIGRATION LOWEST SINCE 1997", 992, 2, CAPTION)

    # paper grain: deterministic film grain over the whole page
    state = SEED
    for i in range(0, len(buf), 3):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        n = (state >> 16) % 7 - 3
        buf[i] = _clamp(buf[i] + n)
        buf[i + 1] = _clamp(buf[i + 1] + n)
        buf[i + 2] = _clamp(buf[i + 2] + n)
    # vignette
    for yy in range(H):
        dy = (yy - H / 2) / (H / 2)
        for xx in range(0, W, 2):
            dx = (xx - W / 2) / (W / 2)
            d = dx * dx + dy * dy
            if d > 0.72:
                a = min(0.16, (d - 0.72) * 0.5)
                for ox in (0, 1):
                    blend_px(xx + ox, yy, 8, 10, 20, a)


def write_png(path):
    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    size = write_png(os.path.join(outdir, "entry.png"))
    print("wrote %s/entry.png (%d bytes, %dx%d)" % (outdir, size, W, H))


if __name__ == "__main__":
    main()
