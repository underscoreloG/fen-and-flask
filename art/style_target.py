# Style target for the shop interior (M3 art direction study). Not shipped with the game.
# Run with a Python that has Pillow: python art/style_target.py
# Every pass used here has a cheap Phaser equivalent: a multiply light texture, additive
# glow sprites, shadow blobs under objects, particles and a vignette.
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

T = 16
COLS, ROWS = 22, 12
W, H = COLS * T, ROWS * T
HERE = Path(__file__).parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
rnd = random.Random(7)


def c(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


C = {k: c(v) for k, v in dict(
    ink='1b1f2a', out='241a22', top='15121a',
    w0='241715', w1='3d2620', w2='5a3a28', w3='7a5230', w4='9a6b3a', w5='b98a4c', w6='d9b06a', w7='f0d595',
    f1='6b4428', f2='86592f', f3='8f6238', f4='9a6c40', f5='a27444',
    s0='1c2029', s1='2a303c', s2='3b4352', s3='515a6a', s4='6d7686', s5='8f97a3',
    p0='5c4a3c', p1='7d6850', p2='a08a66', p3='bfa87c', p4='d8c69a',
    g0='1e3328', g1='2f5137', g2='3e6b3a', g3='5f8f3e', g4='8fb84e', g5='c2dd7a',
    t0='16303a', t1='22484f', t2='2f5d62', t3='4f8a7b', t4='7fd6a0', t5='7df0e6', t6='d2fff6',
    r0='4a1f2b', r1='7a2e3a', r2='a8403f', r3='e0524d',
    o1='b5532c', o2='f0803c', o3='ffd166', o4='fff3c4',
    u0='3a2440', u1='5e3a62', u2='8e5a8a', u3='c08fbd',
    bone='f3ecd8', boneS='cdbfa0', skin='e8b88a', skinS='c4875e',
    n0='141a33', n1='202a52', n2='3a4a8a', n3='6a7fc0',
    gold='f2c94c', goldS='b8892e',
).items()}


def R(d, x, y, w, h, col):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=C[col] if isinstance(col, str) else col)


def spr(im, rows, pal, x, y):
    width = len(rows[0])
    for j, row in enumerate(rows):
        assert len(row) == width, (rows, j, len(row))
        for i, ch in enumerate(row):
            if ch in pal and 0 <= x + i < im.width and 0 <= y + j < im.height:
                col = pal[ch]
                im.putpixel((x + i, y + j), (C[col] if isinstance(col, str) else col) + (255,))


# ---------------------------------------------------------------- floors and walls

def planks(d, x0, y0, x1, y1):
    y = y0
    while y < y1:
        x = x0 - rnd.randint(0, 24)
        yb = min(y + 7, y1 - 1)
        while x < x1:
            L = rnd.choice((24, 32, 40, 56))
            xa, xb = max(x, x0), min(x + L, x1)
            if xb > xa:
                d.rectangle([xa, y, xb - 1, yb], fill=C[rnd.choice(('f3', 'f3', 'f3', 'f2', 'f4'))])
                for _ in range(rnd.randint(0, 2)):
                    gx = rnd.randint(xa, max(xa, xb - 6))
                    gy = rnd.randint(y + 1, y + 5)
                    d.line([gx, gy, min(gx + rnd.randint(3, 9), xb - 2), gy], fill=C[rnd.choice(('f2', 'f5'))])
                d.line([xa, yb, xb - 1, yb], fill=C['f1'])
                if x0 <= x + L - 1 < x1:
                    d.line([x + L - 1, y, x + L - 1, yb], fill=C['w2'])
                if xb - xa > 6:
                    d.point([xa + 1, y + 3], fill=C['w2'])
            x += L
        y += 8


def flagstones(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=C['s0'])
    y = y0
    while y < y1:
        hh = rnd.choice((10, 12, 12, 14))
        x = x0 - rnd.randint(0, 10)
        while x < x1:
            ww = rnd.choice((14, 18, 22, 26))
            xa, xb, yb = max(x + 1, x0), min(x + ww - 1, x1 - 1), min(y + hh - 1, y1 - 1)
            if xb - xa >= 2 and yb - y >= 2:
                d.rectangle([xa, y + 1, xb, yb], fill=C[rnd.choice(('s2', 's2', 's1', 's3'))])
                d.line([xa, y + 1, xb - 1, y + 1], fill=C['s3'])
                d.line([xa, yb, xb, yb], fill=C['s1'])
                if rnd.random() < 0.35:
                    mx = rnd.randint(xa, xb)
                    d.point([mx, yb], fill=C['g1'])
                    d.point([min(mx + 1, xb), yb], fill=C['g2'])
                if rnd.random() < 0.25 and xb - xa > 8:
                    cx = rnd.randint(xa + 2, xb - 4)
                    cy = rnd.randint(y + 3, max(y + 3, yb - 3))
                    d.line([cx, cy, cx + 3, cy + 1], fill=C['s1'])
            x += ww
        y += hh


def wall_wood(d, x0, x1):
    R(d, x0, 0, x1 - x0, 3, 'w0')
    R(d, x0, 3, x1 - x0, 18, 'p2')
    for _ in range((x1 - x0) // 3):
        mx, my = rnd.randint(x0, x1 - 4), rnd.randint(6, 19)
        d.line([mx, my, mx + rnd.randint(1, 3), my], fill=C[rnd.choice(('p1', 'p3', 'p3'))])
    d.line([x0, 3, x1 - 1, 3], fill=C['p0'])
    d.line([x0, 4, x1 - 1, 4], fill=C['p1'])
    for px in range(x0, x1 - 3, 52):
        R(d, px, 3, 4, 18, 'w2')
        d.line([px, 3, px, 20], fill=C['w3'])
        d.line([px + 3, 3, px + 3, 20], fill=C['w1'])
    R(d, x0, 21, x1 - x0, 8, 'w3')
    d.line([x0, 21, x1 - 1, 21], fill=C['w5'])
    d.line([x0, 22, x1 - 1, 22], fill=C['w2'])
    for vx in range(x0 + 5, x1, 6):
        d.line([vx, 23, vx, 28], fill=C['w2'])
    R(d, x0, 29, x1 - x0, 3, 'w1')
    d.line([x0, 29, x1 - 1, 29], fill=C['w0'])


def wall_stone(d, x0, x1):
    R(d, x0, 0, x1 - x0, 32, 's0')
    for row, y in enumerate(range(3, 30, 6)):
        x = x0 - (6 if row % 2 else 0)
        while x < x1:
            xa, xb = max(x, x0), min(x + 11, x1 - 1)
            if xb - xa >= 1:
                d.rectangle([xa, y, xb, y + 4], fill=C[rnd.choice(('s2', 's2', 's3', 's1'))])
                d.line([xa, y, xb, y], fill=C['s3'])
            x += 13
    R(d, x0, 0, x1 - x0, 3, 'top')
    d.line([x0, 3, x1 - 1, 3], fill=C['s0'])
    R(d, x0, 30, x1 - x0, 2, 's0')


def wall_top_v(d, x, y0, y1):
    R(d, x, y0, 16, y1 - y0, 'top')
    d.line([x + 1, y0, x + 1, y1 - 1], fill=C['w1'])
    d.line([x + 14, y0, x + 14, y1 - 1], fill=C['w1'])
    for y in range(y0 + 6, y1, 14):
        d.line([x + 2, y, x + 13, y], fill=C['w0'])


def window(d, x, y):
    R(d, x, y, 20, 21, 'w1')
    R(d, x + 1, y + 1, 18, 19, 'w4')
    R(d, x + 2, y + 2, 16, 17, 'n0')
    R(d, x + 2, y + 2, 16, 8, 'n1')
    R(d, x + 2, y + 2, 16, 3, 'n2')
    for sx, sy in ((4, 4), (9, 3), (15, 7), (6, 9)):
        d.point([x + sx, y + sy], fill=C['bone'])
    R(d, x + 12, y + 4, 4, 4, 'bone')
    d.point([x + 12, y + 4], fill=C['n2'])
    d.point([x + 15, y + 7], fill=C['n2'])
    for rx, rh in ((3, 6), (5, 9), (8, 5), (11, 7), (14, 10), (16, 6)):
        d.line([x + rx, y + 18 - rh, x + rx, y + 18], fill=C['t0'])
        d.point([x + rx, y + 17 - rh], fill=C['t1'])
    d.line([x + 9, y + 2, x + 9, y + 18], fill=C['w3'])
    d.line([x + 10, y + 2, x + 10, y + 18], fill=C['w2'])
    d.line([x + 2, y + 10, x + 17, y + 10], fill=C['w3'])
    R(d, x - 1, y + 20, 22, 2, 'w5')
    d.line([x - 1, y + 21, x + 20, y + 21], fill=C['w2'])


JAR = ["....", ".kk.", "oLLo", "oLho", "oDDo", ".oo."]
JAR_KINDS = (('t4', 't3', 't6'), ('u3', 'u2', 'bone'), ('o2', 'o1', 'o3'), ('t5', 't3', 't6'), ('g4', 'g3', 'g5'), ('r3', 'r2', 'o3'))


def wall_shelf(im, d, x, y, n):
    for i in range(n):
        L, D, h = JAR_KINDS[rnd.randrange(len(JAR_KINDS))]
        spr(im, JAR, dict(k='w5', o='out', L=L, D=D, h=h), x + 1 + i * 5, y - 6)
    R(d, x, y, n * 5 + 1, 2, 'w5')
    d.line([x, y + 1, x + n * 5, y + 1], fill=C['w2'])
    d.point([x + 1, y + 2], fill=C['w1'])
    d.point([x + n * 5 - 1, y + 2], fill=C['w1'])


def herbs(d, x, y, col=('g2', 'g3', 'g4')):
    d.line([x + 2, y, x + 2, y + 2], fill=C['w5'])
    for j in range(8):
        half = (1, 2, 2, 3, 3, 2, 2, 1)[j]
        for i in range(-half, half + 1):
            d.point([x + 2 + i, y + 3 + j], fill=C[col[(i + j) % 3]])
    d.point([x + 2, y + 11], fill=C[col[0]])


def lantern(d, x, y):
    d.line([x + 3, y, x + 3, y + 2], fill=C['s1'])
    d.line([x + 1, y, x + 5, y], fill=C['s1'])
    R(d, x + 1, y + 3, 5, 1, 's1')
    R(d, x + 1, y + 4, 5, 6, 'o2')
    R(d, x + 2, y + 4, 3, 6, 'o3')
    R(d, x + 3, y + 5, 1, 4, 'o4')
    d.line([x, y + 4, x, y + 9], fill=C['s1'])
    d.line([x + 6, y + 4, x + 6, y + 9], fill=C['s1'])
    R(d, x, y + 10, 7, 1, 's1')
    R(d, x + 2, y + 11, 3, 1, 's2')


def order_board(d, x, y):
    R(d, x, y, 22, 17, 'w1')
    R(d, x + 1, y + 1, 20, 15, 'w4')
    R(d, x + 2, y + 2, 18, 13, 'w5')
    for (px, py, pw, ph) in ((3, 3, 7, 8), (12, 4, 7, 6), (5, 12, 6, 2)):
        R(d, x + px, y + py, pw, ph, 'bone')
        d.line([x + px, y + py + ph - 1, x + px + pw - 1, y + py + ph - 1], fill=C['boneS'])
        for ly in range(py + 2, py + ph - 1, 2):
            d.line([x + px + 1, y + ly, x + px + pw - 2, y + ly], fill=C['p1'])
        d.point([x + px + pw // 2, y + py], fill=C['r3'])
    R(d, x + 13, y + 11, 5, 3, 'gold')
    d.point([x + 15, y + 12], fill=C['goldS'])


# ---------------------------------------------------------------- props

BOTTLE = ["..k..", ".ono.", ".ono.", "oLLLo", "oLhLo", "oLLLo", "oDDDo", ".ooo."]
LEAF = [".....", "..l..", ".lMl.", "lMlMl", ".lMl.", "..l..", ".kkk.", ".kkk."]
ITEMS = dict(
    tonic=(BOTTLE, dict(k='w5', o='out', n='bone', L='t4', h='t6', D='t3')),
    salve=(BOTTLE, dict(k='w5', o='out', n='bone', L='u3', h='bone', D='u2')),
    glow=(BOTTLE, dict(k='w5', o='out', n='t6', L='t5', h='t6', D='t3')),
    ember=(BOTTLE, dict(k='w5', o='out', n='bone', L='o2', h='o3', D='o1')),
    mint=(LEAF, dict(l='g3', M='g5', k='w5')),
)


def table(im, x, y, item, cloth):
    d = ImageDraw.Draw(im)
    R(d, x + 1, y + 10, 2, 6, 'w1')
    R(d, x + 13, y + 10, 2, 6, 'w1')
    R(d, x, y + 6, 16, 5, 'w3')
    d.line([x, y + 10, x + 15, y + 10], fill=C['w1'])
    d.line([x, y + 6, x + 15, y + 6], fill=C['w2'])
    R(d, x, y - 2, 16, 8, 'w6')
    d.line([x, y - 2, x + 15, y - 2], fill=C['w7'])
    d.line([x, y - 2, x, y + 5], fill=C['w5'])
    d.line([x + 15, y - 2, x + 15, y + 5], fill=C['w4'])
    d.line([x, y + 5, x + 15, y + 5], fill=C['w4'])
    lo, mid, hi = cloth
    R(d, x + 4, y - 2, 8, 11, mid)
    d.line([x + 4, y - 2, x + 11, y - 2], fill=C[hi])
    d.line([x + 4, y + 5, x + 11, y + 5], fill=C[lo])
    d.line([x + 4, y + 9, x + 11, y + 9], fill=C[lo])
    for i in (5, 7, 9, 11):
        d.point([x + i, y + 9], fill=C['w3'])
    d.point([x + 7, y + 7], fill=C[hi])
    d.point([x + 8, y + 7], fill=C[hi])
    rows, pal = ITEMS[item]
    for i in range(3):
        spr(im, rows, pal, x + i * 5 + (0 if i < 2 else 1), y - 7 + (1 if i == 1 else 0))
    R(d, x + 12, y + 7, 3, 3, 'bone')
    d.point([x + 13, y + 8], fill=C['goldS'])


def counter(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x, y + 6, 48, 10, 'w3')
    for vx in range(x + 7, x + 48, 8):
        d.line([vx, y + 8, vx, y + 14], fill=C['w2'])
    d.line([x, y + 15, x + 47, y + 15], fill=C['w1'])
    d.line([x, y + 6, x + 47, y + 6], fill=C['w2'])
    d.line([x, y + 7, x + 47, y + 7], fill=C['w4'])
    R(d, x + 21, y + 9, 6, 5, 'w2')
    R(d, x + 22, y + 10, 4, 3, 'gold')
    d.point([x + 23, y + 11], fill=C['goldS'])
    R(d, x - 1, y - 4, 50, 10, 'w6')
    d.line([x - 1, y - 4, x + 48, y - 4], fill=C['w7'])
    d.line([x - 1, y + 5, x + 48, y + 5], fill=C['w4'])
    for vx in (x + 11, x + 30):
        d.line([vx, y - 3, vx, y + 4], fill=C['w5'])
    # till
    R(d, x + 33, y - 9, 11, 9, 'out')
    R(d, x + 34, y - 8, 9, 7, 'goldS')
    R(d, x + 34, y - 8, 9, 2, 'gold')
    R(d, x + 35, y - 5, 7, 2, 'n0')
    d.point([x + 36, y - 5], fill=C['t5'])
    d.point([x + 38, y - 5], fill=C['t5'])
    d.point([x + 40, y - 5], fill=C['t5'])
    R(d, x + 34, y - 2, 9, 2, 'w2')
    d.point([x + 38, y - 1], fill=C['gold'])
    # candle
    R(d, x + 26, y - 5, 3, 5, 'bone')
    d.line([x + 28, y - 5, x + 28, y - 1], fill=C['boneS'])
    R(d, x + 25, y, 5, 1, 'goldS')
    d.point([x + 27, y - 6], fill=C['ink'])
    d.point([x + 27, y - 7], fill=C['o3'])
    d.point([x + 27, y - 8], fill=C['o4'])
    # coins
    d.point([x + 19, y], fill=C['gold'])
    d.point([x + 20, y + 1], fill=C['goldS'])
    d.point([x + 21, y], fill=C['gold'])


def rug(d, x, y, w, h):
    R(d, x, y, w, h, 'r1')
    R(d, x + 2, y + 2, w - 4, h - 4, 'r2')
    d.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=C['gold'])
    for i in range(x + 9, x + w - 8, 8):
        cy = y + h // 2
        for k in range(4):
            d.line([i - k, cy - 3 + k, i + k, cy - 3 + k], fill=C['o2'])
            d.line([i - k, cy + 3 - k, i + k, cy + 3 - k], fill=C['o2'])
        d.point([i, cy], fill=C['o3'])
    for yy in range(y + 1, y + h - 1, 2):
        d.point([x - 1, yy], fill=C['boneS'])
        d.point([x + w, yy], fill=C['boneS'])


def barrel(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x + 1, y + 3, 10, 12, 'w3')
    for vx in (x + 3, x + 6, x + 9):
        d.line([vx, y + 4, vx, y + 14], fill=C['w2'])
    d.line([x + 1, y + 3, x + 1, y + 14], fill=C['w1'])
    d.line([x + 10, y + 3, x + 10, y + 14], fill=C['w1'])
    d.line([x + 2, y + 4, x + 2, y + 13], fill=C['w4'])
    R(d, x + 1, y + 6, 10, 1, 's3')
    R(d, x + 1, y + 12, 10, 1, 's3')
    R(d, x + 2, y + 15, 8, 1, 'w1')
    R(d, x + 1, y + 1, 10, 3, 'w5')
    R(d, x + 2, y, 8, 1, 'w5')
    d.line([x + 2, y + 3, x + 9, y + 3], fill=C['w2'])
    d.line([x + 3, y + 1, x + 8, y + 1], fill=C['w6'])


def crate(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x, y, 14, 13, 'w2')
    R(d, x + 1, y + 1, 12, 4, 'w5')
    R(d, x + 1, y + 6, 12, 6, 'w4')
    d.line([x + 1, y + 1, x + 12, y + 1], fill=C['w6'])
    d.line([x + 2, y + 7, x + 11, y + 11], fill=C['w2'])
    d.line([x + 4, y + 2, x + 4, y + 4], fill=C['w3'])
    d.line([x + 9, y + 2, x + 9, y + 4], fill=C['w3'])
    for i, col in enumerate(('g3', 'g5', 'g3', 'g4')):
        d.point([x + 3 + i * 2, y - 1], fill=C[col])
        d.point([x + 4 + i * 2, y], fill=C['g2'])


def plant(im, x, y, glow=False):
    d = ImageDraw.Draw(im)
    R(d, x + 1, y + 10, 8, 5, 'o1')
    R(d, x, y + 9, 10, 2, 'o2')
    d.line([x + 1, y + 14, x + 8, y + 14], fill=C['r1'])
    d.line([x + 8, y + 11, x + 8, y + 13], fill=C['r1'])
    for (sx, top, col) in ((1, 3, 'g2'), (3, 0, 'g3'), (5, 2, 'g4'), (7, 4, 'g3'), (8, 6, 'g2')):
        d.line([x + sx, y + top, x + sx, y + 8], fill=C[col])
        d.point([x + sx - 1 if sx > 4 else x + sx + 1, y + top + 1], fill=C[col])
    d.point([x + 3, y], fill=C['g5'])
    d.point([x + 5, y + 2], fill=C['g5'])
    if glow:
        R(d, x + 4, y + 5, 3, 2, 't5')
        d.point([x + 5, y + 5], fill=C['t6'])
        d.point([x + 5, y + 7], fill=C['bone'])


def signboard(im, x, y):
    d = ImageDraw.Draw(im)
    d.line([x, y + 17, x + 2, y + 2], fill=C['w2'])
    d.line([x + 11, y + 17, x + 9, y + 2], fill=C['w2'])
    R(d, x + 1, y, 10, 13, 'w3')
    R(d, x + 2, y + 1, 8, 11, 'ink')
    R(d, x + 4, y + 3, 4, 4, 'bone')
    R(d, x + 5, y + 3, 3, 3, 'ink')
    d.line([x + 3, y + 9, x + 8, y + 9], fill=C['t4'])
    d.line([x + 1, y, x + 10, y], fill=C['w5'])


def lectern(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x + 5, y + 7, 3, 9, 'w3')
    d.line([x + 7, y + 7, x + 7, y + 15], fill=C['w1'])
    R(d, x + 2, y + 16, 9, 2, 'w2')
    R(d, x, y + 2, 13, 5, 'w4')
    d.line([x, y + 6, x + 12, y + 6], fill=C['w2'])
    R(d, x + 1, y, 5, 5, 'bone')
    R(d, x + 7, y, 5, 5, 'bone')
    d.line([x + 6, y, x + 6, y + 4], fill=C['boneS'])
    for ly in (1, 3):
        d.line([x + 2, y + ly, x + 4, y + ly], fill=C['p1'])
        d.line([x + 8, y + ly, x + 10, y + ly], fill=C['p1'])
    d.point([x + 9, y + 3], fill=C['r3'])


def cauldron(im, x, y, liquid):
    d = ImageDraw.Draw(im)
    lo, mid, hi = liquid
    for i, col in enumerate(('w2', 'w3', 'w2')):
        R(d, x + 1 + i * 5, y + 15, 5, 2, col)
    for fx, fh in ((2, 3), (4, 5), (7, 6), (10, 4), (12, 3)):
        d.line([x + fx, y + 15 - fh, x + fx, y + 15], fill=C['o2'])
        d.line([x + fx + 1, y + 16 - fh, x + fx + 1, y + 15], fill=C['o3'])
    d.point([x + 8, y + 12], fill=C['o4'])
    R(d, x + 1, y + 4, 14, 9, 's1')
    R(d, x + 2, y + 13, 12, 1, 's0')
    d.line([x + 1, y + 4, x + 1, y + 11], fill=C['s0'])
    d.line([x + 3, y + 6, x + 3, y + 10], fill=C['s3'])
    d.point([x + 4, y + 6], fill=C['s4'])
    d.line([x + 14, y + 5, x + 14, y + 11], fill=C['s0'])
    R(d, x, y + 1, 16, 4, 's2')
    d.line([x, y + 1, x + 15, y + 1], fill=C['s4'])
    d.line([x, y + 4, x + 15, y + 4], fill=C['s0'])
    R(d, x + 2, y + 2, 12, 2, mid)
    d.line([x + 3, y + 2, x + 8, y + 2], fill=C[hi])
    d.point([x + 11, y + 3], fill=C[lo])
    d.point([x + 5, y + 3], fill=C['bone'])
    d.point([x + 10, y + 2], fill=C['bone'])


def workbench(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x + 1, y + 9, 2, 7, 'w1')
    R(d, x + 13, y + 9, 2, 7, 'w1')
    R(d, x, y + 5, 16, 5, 'w3')
    d.line([x, y + 9, x + 15, y + 9], fill=C['w1'])
    R(d, x, y - 2, 16, 7, 'w5')
    d.line([x, y - 2, x + 15, y - 2], fill=C['w6'])
    R(d, x + 3, y - 4, 8, 5, 's3')
    R(d, x + 4, y + 1, 6, 1, 's1')
    d.line([x + 3, y - 4, x + 10, y - 4], fill=C['s5'])
    R(d, x + 4, y - 3, 6, 1, 'g3')
    d.line([x + 9, y - 8, x + 6, y - 3], fill=C['bone'])
    d.point([x + 10, y - 9], fill=C['boneS'])
    d.point([x + 13, y], fill=C['g4'])
    d.point([x + 12, y + 1], fill=C['g3'])
    d.point([x + 1, y], fill=C['t5'])


def cot(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x, y + 4, 32, 14, 'w2')
    R(d, x + 1, y + 5, 30, 10, 'bone')
    R(d, x + 9, y + 5, 22, 10, 't2')
    d.line([x + 9, y + 5, x + 30, y + 5], fill=C['t3'])
    for sx in range(x + 12, x + 30, 5):
        d.line([sx, y + 6, sx, y + 14], fill=C['t1'])
        d.point([sx + 2, y + 9], fill=C['t4'])
    d.line([x + 9, y + 5, x + 9, y + 14], fill=C['t4'])
    R(d, x + 2, y + 6, 6, 8, 'p4')
    d.line([x + 2, y + 13, x + 7, y + 13], fill=C['boneS'])
    R(d, x, y, 2, 18, 'w3')
    R(d, x + 30, y + 2, 2, 16, 'w3')
    d.line([x, y + 17, x + 31, y + 17], fill=C['w1'])
    R(d, x + 1, y + 18, 2, 2, 'w1')
    R(d, x + 29, y + 18, 2, 2, 'w1')


def sacks(im, x, y):
    d = ImageDraw.Draw(im)
    for (sx, sy, col, sh) in ((0, 3, 'p3', 'p1'), (8, 5, 'p2', 'p0')):
        R(d, x + sx + 1, y + sy + 2, 8, 8, col)
        R(d, x + sx, y + sy + 4, 10, 5, col)
        d.line([x + sx + 1, y + sy + 9, x + sx + 8, y + sy + 9], fill=C[sh])
        d.line([x + sx + 9, y + sy + 4, x + sx + 9, y + sy + 8], fill=C[sh])
        R(d, x + sx + 3, y + sy, 4, 2, col)
        d.line([x + sx + 3, y + sy + 2, x + sx + 6, y + sy + 2], fill=C['w3'])


def logs(im, x, y):
    d = ImageDraw.Draw(im)
    for row, n in ((0, 2), (1, 3)):
        for i in range(n):
            lx = x + i * 6 + (3 if row == 0 else 0)
            ly = y + row * 5
            R(d, lx, ly, 6, 5, 'w0')
            R(d, lx + 1, ly + 1, 4, 3, 'w3')
            R(d, lx + 2, ly + 2, 2, 1, 'w2')
            d.point([lx + 1, ly + 1], fill=C['w4'])


def stool_candle(im, x, y):
    d = ImageDraw.Draw(im)
    R(d, x, y + 4, 8, 2, 'w5')
    d.line([x, y + 5, x + 7, y + 5], fill=C['w2'])
    R(d, x + 1, y + 6, 1, 4, 'w1')
    R(d, x + 6, y + 6, 1, 4, 'w1')
    R(d, x + 3, y, 2, 4, 'bone')
    d.point([x + 3, y - 1], fill=C['o3'])
    d.point([x + 3, y - 2], fill=C['o4'])


# ---------------------------------------------------------------- characters

FRONT = [
    "................",
    ".....oooooo.....",
    "....ohhhhhho....",
    "...ohHHhhhhho...",
    "...ohhhhhhhho...",
    "...ohssssssho...",
    "...osesssseso...",
    "...osssssssso...",
    "....oSssssSo....",
    "...ooccccccoo...",
    "..oCccaaaaccdo..",
    "..oscccaacccso..",
    "..oscccccccdso..",
    "...occcccccdo...",
    "...ocdccccddo...",
    "...oddooooddo...",
    "...obbo..obbo...",
    "...oooo..oooo...",
]
BACK = [
    "................",
    "......oooo......",
    ".....oyYYyo.....",
    "....oyYYYYyo....",
    "..ooyyyyyyyyoo..",
    ".oyYYyyyyyyyyyo.",
    ".oyyyyyyyyyyyyo.",
    "..oohhhhhhhhoo..",
    "...ohhhhhhhho...",
    "...oohhhhhhoo...",
    "..occcccccccco..",
    ".occCcccccadcco.",
    ".oscCccccacdcso.",
    ".oscCcccaccdcso.",
    "..occccacccdco..",
    "..occcccccddco..",
    "...ocdccccddo...",
    "...oddooooddo...",
    "...obbo..obbo...",
    "...oooo..oooo...",
]
BASEPAL = dict(o='out', s='skin', S='skinS', e='ink', b='w1')
PEOPLE = dict(
    traveller=dict(h='w3', H='w5', c='g2', C='g3', d='g1', a='bone'),
    courier=dict(h='r2', H='r3', c='n2', C='n3', d='n1', a='gold'),
    haggler=dict(h='u1', H='u2', c='u2', C='u3', d='u1', a='gold'),
    herbalist=dict(h='o1', H='o2', c='t3', C='t4', d='t2', a='g5'),
)
TOAD = [
    "..oo....oo..",
    ".oyeooooyeo.",
    "oggggGGggggo",
    "ogGggggggGgo",
    "oggllllllggo",
    ".ogllllllgo.",
    "oogoo..oogoo",
]


def person(im, kind, x, y):
    spr(im, FRONT, {**BASEPAL, **PEOPLE[kind]}, x, y)


def player_back(im, x, y):
    spr(im, BACK, {**BASEPAL, 'y': c('c9b458'), 'Y': c('e6d48a'), 'h': 'w2', 'c': 't2', 'C': 't3', 'd': 't1', 'a': 'w5'}, x, y)


def toad(im, x, y):
    spr(im, TOAD, dict(o='out', y='gold', e='ink', g='g3', G='g4', l='g5'), x, y)


def bubble(im, x, y, item):
    d = ImageDraw.Draw(im)
    R(d, x + 1, y, 13, 14, 'out')
    R(d, x, y + 1, 15, 12, 'out')
    R(d, x + 1, y + 1, 13, 12, 'bone')
    d.line([x + 2, y + 12, x + 12, y + 12], fill=C['boneS'])
    R(d, x + 5, y + 14, 4, 1, 'out')
    R(d, x + 6, y + 14, 2, 1, 'bone')
    R(d, x + 6, y + 15, 2, 1, 'out')
    rows, pal = ITEMS[item]
    spr(im, rows, pal, x + 2, y + 3)
    d.point([x + 9, y + 5], fill=C['g2'])
    d.point([x + 12, y + 5], fill=C['g2'])
    d.line([x + 9, y + 8, x + 12, y + 8], fill=C['g2'])
    d.point([x + 8, y + 7], fill=C['g2'])
    d.point([x + 13, y + 7], fill=C['g2'])


# ---------------------------------------------------------------- scene

def build():
    im = Image.new('RGBA', (W, H), C['top'] + (255,))
    d = ImageDraw.Draw(im)
    planks(d, 16, 32, 224, 176)
    flagstones(d, 240, 32, 336, 176)
    wall_wood(d, 16, 224)
    wall_stone(d, 240, 336)
    wall_top_v(d, 0, 0, H)
    wall_top_v(d, 336, 0, H)
    wall_top_v(d, 224, 0, 96)
    wall_top_v(d, 224, 112, 176)
    R(d, 224, 84, 16, 12, 'w3')
    for vx in (228, 233):
        d.line([vx, 85, vx, 95], fill=C['w2'])
    d.line([224, 84, 239, 84], fill=C['w5'])
    d.line([224, 95, 239, 95], fill=C['w1'])
    R(d, 224, 96, 16, 16, 'w2')
    for yy in (99, 104, 109):
        d.line([224, yy, 239, yy], fill=C['w1'])
    # front wall and door
    R(d, 0, 176, W, 16, 'top')
    d.line([16, 176, 335, 176], fill=C['w3'])
    d.line([16, 177, 335, 177], fill=C['w1'])
    R(d, 112, 176, 16, 16, 'n0')
    R(d, 112, 176, 16, 5, 'w2')
    d.line([112, 176, 127, 176], fill=C['w4'])
    for gx in (114, 118, 121, 125):
        d.line([gx, 186, gx, 191], fill=C['g1'])
        d.point([gx, 185], fill=C['g2'])
    R(d, 110, 176, 2, 16, 'w1')
    R(d, 128, 176, 2, 16, 'w1')
    R(d, 113, 168, 14, 7, 'p1')
    d.rectangle([113, 168, 126, 174], outline=C['p0'])
    # wall decor, front room
    wall_shelf(im, d, 22, 14, 5)
    herbs(d, 52, 3)
    lantern(d, 62, 5)
    order_board(d, 76, 4)
    herbs(d, 104, 3, ('g1', 'g2', 'g3'))
    herbs(d, 110, 3, ('u1', 'u2', 'u3'))
    window(d, 122, 2)
    wall_shelf(im, d, 148, 12, 3)
    lantern(d, 170, 5)
    window(d, 184, 2)
    herbs(d, 210, 3)
    # wall decor, back room
    wall_shelf(im, d, 246, 14, 4)
    lantern(d, 274, 6)
    herbs(d, 288, 4)
    herbs(d, 295, 4, ('o1', 'o2', 'o3'))
    wall_shelf(im, d, 306, 13, 5)
    # ambient occlusion under walls
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for i, a in enumerate((110, 70, 35)):
        sd.line([16, 32 + i, 223, 32 + i], fill=(20, 12, 24, a))
        sd.line([240, 32 + i, 335, 32 + i], fill=(20, 12, 24, a))
        sd.line([16 + i, 32, 16 + i, 175], fill=(20, 12, 24, a))
        sd.line([240 + i, 32, 240 + i, 175], fill=(20, 12, 24, a))
        sd.line([223 - i, 32, 223 - i, 83], fill=(20, 12, 24, a // 2))
    rug(d, 28, 146, 58, 26)
    # contact shadows
    def shadow(cx, cy, rx, ry=3, a=95):
        sd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(18, 10, 26, a))
    for tx in (3, 6, 9, 12):
        shadow(tx * 16 + 8, 80, 10)
    for tx in (9, 12):
        shadow(tx * 16 + 8, 128, 10)
    sd.rectangle([30, 143, 81, 147], fill=(18, 10, 26, 95))
    for (cx, cy, rx) in ((56, 127, 6), (72, 127, 6), (56, 161, 7), (26, 46, 7), (214, 46, 6), (150, 173, 7),
                         (198, 173, 7), (103, 174, 8), (213, 172, 7), (264, 64, 9), (296, 66, 10), (328, 66, 10),
                         (320, 165, 17), (250, 170, 9), (254, 62, 0), (140, 110, 6), (311, 96, 9)):
        if rx:
            shadow(cx, cy, rx)
    im.alpha_composite(sh)
    # y-sorted objects
    objs = []
    cloths = (('g1', 'g2', 'g3'), ('u1', 'u2', 'u3'), ('t1', 't2', 't3'), ('r1', 'r2', 'r3'))
    for i, (tx, item) in enumerate(((3, 'tonic'), (6, 'salve'), (9, 'glow'), (12, 'mint'))):
        objs.append((80, lambda im, tx=tx, item=item, i=i: table(im, tx * 16, 64, item, cloths[i])))
    for i, (tx, item) in enumerate(((9, 'ember'), (12, 'tonic'))):
        objs.append((128, lambda im, tx=tx, item=item, i=i: table(im, tx * 16, 112, item, cloths[3 - i])))
    objs.append((40, lambda im: plant(im, 21, 33, True)))
    objs.append((41, lambda im: barrel(im, 208, 32)))
    objs.append((126, lambda im: person(im, 'courier', 48, 109)))
    objs.append((127, lambda im: person(im, 'herbalist', 65, 110)))
    objs.append((111, lambda im: person(im, 'haggler', 132, 93)))
    objs.append((144, lambda im: counter(im, 32, 128)))
    objs.append((145, lambda im: toad(im, 33, 120)))
    objs.append((162, lambda im: player_back(im, 48, 142)))
    objs.append((174, lambda im: signboard(im, 144, 156)))
    objs.append((174, lambda im: lectern(im, 192, 156)))
    objs.append((174, lambda im: crate(im, 96, 161)))
    objs.append((173, lambda im: barrel(im, 207, 157)))
    objs.append((64, lambda im: workbench(im, 256, 48)))
    objs.append((66, lambda im: cauldron(im, 288, 49, ('t3', 't5', 't6'))))
    objs.append((66, lambda im: cauldron(im, 320, 49, ('u1', 'u3', 'bone'))))
    objs.append((166, lambda im: cot(im, 304, 146)))
    objs.append((171, lambda im: sacks(im, 242, 157)))
    objs.append((97, lambda im: logs(im, 303, 86)))
    objs.append((160, lambda im: stool_candle(im, 290, 150)))
    for _, fn in sorted(objs, key=lambda o: o[0]):
        fn(im)
    return im


BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
FRONT_ROOM, BACK_ROOM = (0, 232), (232, W)
WARM, FIRE, MOON = (1.0, 0.72, 0.38), (1.0, 0.5, 0.2), (0.42, 0.56, 0.95)
LIGHTS = [
    (65, 30, 86, WARM, 0.7, FRONT_ROOM),
    (173, 30, 86, WARM, 0.7, FRONT_ROOM),
    (59, 124, 40, WARM, 0.45, FRONT_ROOM),
    (154, 62, 20, (0.3, 0.95, 0.9), 0.5, FRONT_ROOM),
    (26, 40, 18, (0.3, 0.95, 0.9), 0.4, FRONT_ROOM),
    (120, 182, 52, MOON, 0.6, FRONT_ROOM),
    (277, 30, 60, WARM, 0.7, BACK_ROOM),
    (296, 66, 78, FIRE, 0.8, BACK_ROOM),
    (328, 66, 70, FIRE, 0.7, BACK_ROOM),
    (294, 152, 42, WARM, 0.6, BACK_ROOM),
    (296, 52, 20, (0.3, 0.95, 0.9), 0.5, BACK_ROOM),
    (328, 52, 20, (0.85, 0.5, 0.9), 0.5, BACK_ROOM),
    (236, 104, 30, FIRE, 0.35, None),
]
SHAFTS = [((124, 32), (140, 32), (128, 92), (96, 92)), ((186, 32), (202, 32), (190, 92), (158, 92))]
AMBIENT = (0.52, 0.52, 0.70)
GLOWS = [
    (65, 12, 9, (255, 190, 90), 0.55), (173, 12, 9, (255, 190, 90), 0.55), (277, 13, 8, (255, 190, 90), 0.5),
    (59, 121, 5, (255, 220, 140), 0.5), (293, 149, 5, (255, 220, 140), 0.5), (296, 62, 9, (255, 140, 50), 0.6), (328, 62, 9, (255, 140, 50), 0.6),
    (296, 51, 8, (90, 240, 225), 0.5), (328, 51, 8, (210, 130, 220), 0.45), (152, 61, 7, (90, 240, 225), 0.5),
    (26, 39, 5, (90, 240, 225), 0.6), (132, 12, 11, (110, 140, 230), 0.3), (194, 12, 11, (110, 140, 230), 0.3),
]


def light(base, bands=6):
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    for poly in SHAFTS:
        md.polygon(poly, fill=255)
    mp, bp = mask.load(), base.load()
    out = Image.new('RGB', (W, H))
    op = out.load()
    for y in range(H):
        for x in range(W):
            lr, lg, lb = AMBIENT
            th = (BAYER[y & 3][x & 3] + 0.5) / 16
            for (lx, ly, r, col, inten, clip) in LIGHTS:
                if clip and not clip[0] <= x < clip[1]:
                    continue
                dx, dy = x - lx, (y - ly) * 1.2
                d2 = dx * dx + dy * dy
                if d2 >= r * r:
                    continue
                f = 1 - math.sqrt(d2) / r
                f = f * f * (3 - 2 * f)
                q = math.floor(f * bands + th) / bands * inten
                lr += col[0] * q
                lg += col[1] * q
                lb += col[2] * q
            if mp[x, y]:
                fade = max(0.0, 1 - (y - 32) / 66)
                q = math.floor(fade * 4 + th) / 4 * 0.3
                lr += MOON[0] * q
                lg += MOON[1] * q
                lb += MOON[2] * q
            # vignette
            vx, vy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            v = max(0.0, math.sqrt(vx * vx + vy * vy) - 0.9)
            k = 1 - min(0.3, math.floor(v * 2.2 * 5 + th) / 5 * 0.4)
            p = bp[x, y]
            ar, ag, ab = 0.0, 0.0, 0.0
            for (gx, gy, gr, gc, gi) in GLOWS:
                gd2 = (x - gx) ** 2 + (y - gy) ** 2
                if gd2 < gr * gr:
                    g = (1 - math.sqrt(gd2) / gr) ** 2 * gi
                    g = math.floor(g * 5 + th) / 5
                    ar += gc[0] * g
                    ag += gc[1] * g
                    ab += gc[2] * g
            op[x, y] = (
                min(255, int(p[0] * min(lr, 1.15) * k + ar)),
                min(255, int(p[1] * min(lg, 1.15) * k + ag)),
                min(255, int(p[2] * min(lb, 1.15) * k + ab)),
            )
    return out


def particles(im):
    d = ImageDraw.Draw(im)
    pr = random.Random(3)
    for poly in SHAFTS:
        x0 = poly[3][0]
        for _ in range(7):
            d.point([x0 + pr.randint(8, 40), pr.randint(36, 88)], fill=(190, 205, 240))
    for (cx, col) in ((296, (200, 250, 240)), (328, (235, 200, 240))):
        for i in range(6):
            d.point([cx - 4 + pr.randint(0, 8), 46 - i * 4 - pr.randint(0, 2)], fill=col)
    for (fx, fy) in ((30, 38), (22, 52), (36, 60), (200, 150), (216, 140), (246, 150)):
        d.point([fx, fy], fill=(210, 255, 170))
        d.point([fx + 1, fy], fill=(120, 200, 110))
        d.point([fx, fy + 1], fill=(120, 200, 110))
    for (ex, ey) in ((292, 60), (300, 57), (325, 59), (333, 56)):
        d.point([ex, ey], fill=(255, 210, 120))


def up(im, k=3):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def compare(flat, lit):
    from PIL import ImageFont
    font = ImageFont.load_default(size=22)
    ref = Image.open(HERE / 'ref' / 'shop_v034.png').convert('RGB')
    ref = ref.resize((W, round(ref.height * W / ref.width)), Image.NEAREST)
    panels = (('NOW - v0.3.4, code-drawn sprites, flat light', up(ref)),
              ('TARGET, step 1 - new sprites, still flat light', up(flat)),
              ('TARGET, step 2 - same sprites plus light, shadow and glow passes', up(lit)))
    pad, bar = 16, 40
    sheet = Image.new('RGB', (W * 3 + pad * 2, sum(im.height + bar for _, im in panels) + pad), C['ink'])
    d = ImageDraw.Draw(sheet)
    y = 0
    for label, im in panels:
        d.text((pad, y + 8), label, fill=C['bone'], font=font)
        sheet.paste(im, (pad, y + bar))
        y += bar + im.height
    sheet.save(OUT / 'compare.png')


def main():
    base = build()
    flat = base.convert('RGB')
    lit = light(base)
    particles(lit)
    ui = lit.convert('RGBA')
    bubble(ui, 49, 92, 'tonic')
    lit = ui.convert('RGB')
    flat.save(OUT / 'shop_flat.png')
    lit.save(OUT / 'shop_lit.png')
    up(flat).save(OUT / 'shop_flat_x3.png')
    up(lit).save(OUT / 'shop_lit_x3.png')
    compare(flat, lit)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
