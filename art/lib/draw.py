"""Drawing on small RGBA images, in palette tokens. Everything clips at the image's edge."""
from .palette import rgba

CLEAR = (0, 0, 0, 0)

# 4x4 ordered dither: the threshold (0 to 1) of a pixel.
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def threshold(x, y):
    return (BAYER[y & 3][x & 3] + 0.5) / 16


def rect(im, x, y, w, h, token):
    im.paste(rgba(token), (x, y, x + w, y + h))


def px(im, token, *points):
    for x, y in points:
        rect(im, x, y, 1, 1, token)


def spr(im, x, y, rows, legend):
    """A pixel map: one string per row, each character a token of the legend, '.' clear."""
    for j, row in enumerate(rows):
        assert len(row) == len(rows[0]), f'row {j} of a pixel map is {len(row)} wide, not {len(rows[0])}'
        for i, ch in enumerate(row):
            if ch != '.':
                px(im, legend[ch], (x + i, y + j))


def outline(im, token='outline'):
    """Paints every clear pixel that touches an opaque one (4 neighbours): leave a 1 px margin."""
    src = im.copy()

    def solid(x, y):
        return 0 <= x < im.width and 0 <= y < im.height and src.getpixel((x, y))[3] > 0

    for y in range(im.height):
        for x in range(im.width):
            if not solid(x, y) and (solid(x - 1, y) or solid(x + 1, y) or solid(x, y - 1) or solid(x, y + 1)):
                px(im, token, (x, y))
