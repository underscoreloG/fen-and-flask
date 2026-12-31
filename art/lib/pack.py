"""Packs frames into one atlas image."""
from PIL import Image

MAX_WIDTH = 512
PAD = 1


def pack(frames):
    """{ name: Image } -> (atlas image, { name: {x, y, w, h} }), tallest frames first, in rows."""
    order = sorted(frames, key=lambda n: (-frames[n].height, n))
    rects, x, y, row, right = {}, PAD, PAD, 0, 0
    for name in order:
        w, h = frames[name].size
        if x + w + PAD > MAX_WIDTH:
            x, y, row = PAD, y + row + PAD, 0
        rects[name] = dict(x=x, y=y, w=w, h=h)
        x += w + PAD
        row, right = max(row, h), max(right, x)
    atlas = Image.new('RGBA', (right, y + row + PAD), (0, 0, 0, 0))
    for name, r in rects.items():
        atlas.paste(frames[name], (r['x'], r['y']))
    return atlas, {name: rects[name] for name in sorted(rects)}
