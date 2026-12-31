"""Large surfaces, drawn from their ramps. rnd is a random.Random with a fixed seed."""
from .draw import px, rect


def planks(im, rnd, x0, y0, x1, y1):
    """A quiet floor: long boards 8 px high, sparse grain."""
    for y in range(y0, y1, 8):
        x = x0 - rnd.randint(0, 24)
        while x < x1:
            length = rnd.choice((24, 32, 40, 56))
            xa, xb = max(x, x0), min(x + length, x1)
            x += length
            if xb <= xa:
                continue
            rect(im, xa, y, xb - xa, 8, rnd.choice(('floor3', 'floor4', 'floor4', 'floor4', 'floor5')))
            for _ in range(rnd.randint(0, 2)):
                gx = rnd.randint(xa, max(xa, xb - 6))
                gw = min(rnd.randint(4, 10), xb - 1 - gx)
                if gw > 0:
                    rect(im, gx, y + rnd.randint(1, 5), gw, 1, rnd.choice(('floor2', 'floor3', 'floor5')))
            rect(im, xa, y + 7, xb - xa, 1, 'floor1')
            if x <= x1:
                rect(im, xb - 1, y, 1, 8, 'floor1')
                px(im, 'wood2', (xb - 1, y + 7))
            if xb - xa > 6:
                px(im, 'wood2', (xa + 1, y + 3))


def flagstones(im, rnd, x0, y0, x1, y1):
    """Cool slabs of uneven width, a light top edge on each, moss in some joints."""
    rect(im, x0, y0, x1 - x0, y1 - y0, 'stone0')
    y = y0
    while y < y1:
        height = rnd.choice((10, 12, 12, 14))
        x = x0 - rnd.randint(0, 10)
        while x < x1:
            width = rnd.choice((14, 18, 22, 26))
            if x1 - (x + width) < 6:
                width = x1 - x  # no sliver at the end of a row
            xa, xb, yb = max(x + 1, x0), min(x + width, x1), min(y + height, y1)
            x += width
            if xb - xa < 3 or yb - y < 3:
                continue
            fill = rnd.choice(('stone2', 'stone3', 'stone3'))
            rect(im, xa, y + 1, xb - xa, yb - y - 1, fill)
            rect(im, xa, y + 1, xb - xa - 1, 1, 'stone3' if fill == 'stone2' else 'stone4')
            rect(im, xa, yb - 1, xb - xa, 1, 'stone1')
            if rnd.random() < 0.35:
                mx = rnd.randint(xa, xb - 2)
                px(im, 'leaf1', (mx, yb - 1))
                px(im, 'moss', (mx + 1, yb - 1))
            if rnd.random() < 0.2 and xb - xa > 12 and yb - y > 7:
                # A crack running in from the top edge.
                cx, cy, step = rnd.randint(xa + 4, xb - 5), y + 2, rnd.choice((-1, 1))
                for i in range(rnd.randint(3, 5)):
                    px(im, 'stone1', (cx + step * (i // 2), cy + i))
        y += height


def wall_plaster(im, rnd, x0, x1, posts):
    """A 32 px back wall: beam, plaster between timber posts (4 px, at the given x), wainscot."""
    w = x1 - x0
    rect(im, x0, 0, w, 3, 'wood0')
    rect(im, x0, 3, w, 18, 'plaster2')
    for _ in range(w // 3):
        length = rnd.randint(2, 4)
        rect(im, rnd.randint(x0, x1 - length), rnd.randint(6, 19), length, 1, rnd.choice(('plaster1', 'plaster3', 'plaster3')))
    rect(im, x0, 3, w, 1, 'plaster0')
    rect(im, x0, 4, w, 1, 'plaster1')
    for x in posts:
        rect(im, x, 3, 4, 18, 'wood2')
        rect(im, x, 3, 1, 18, 'wood')
        rect(im, x + 3, 3, 1, 18, 'wood1')
    rect(im, x0, 21, w, 8, 'wood')
    rect(im, x0, 21, w, 1, 'wood5')
    rect(im, x0, 22, w, 1, 'wood2')
    for x in range(x0 + 5, x1, 6):
        rect(im, x, 23, 1, 6, 'wood2')
    rect(im, x0, 29, w, 3, 'wood1')
    rect(im, x0, 29, w, 1, 'wood0')


def wall_stone(im, rnd, x0, x1):
    """A 32 px back wall of rough stone courses."""
    rect(im, x0, 0, x1 - x0, 32, 'stone0')
    rect(im, x0, 0, x1 - x0, 3, 'walltop')
    for row, y in enumerate(range(3, 30, 6)):
        for x in range(x0 - (6 if row % 2 else 0), x1, 13):
            xa, xb = max(x, x0), min(x + 12, x1)
            if xb - xa < 2:
                continue
            rect(im, xa, y, xb - xa, 5, rnd.choice(('stone1', 'stone2', 'stone2')))
            rect(im, xa, y, xb - xa, 1, 'stone3')


def wall_top(im, x, y0, y1):
    """A 16 px wide wall seen from above, dark, with a wooden edge on both sides."""
    rect(im, x, y0, 16, y1 - y0, 'walltop')
    rect(im, x, y0, 2, y1 - y0, 'wood2')
    rect(im, x + 14, y0, 2, y1 - y0, 'wood2')
    rect(im, x + 2, y0, 1, y1 - y0, 'wood1')
    rect(im, x + 13, y0, 1, y1 - y0, 'wood1')
    for y in range(y0 + 6, y1, 14):
        rect(im, x + 3, y, 10, 1, 'wood0')
