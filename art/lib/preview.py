"""Pictures for our own eyes (art/out/preview/, not committed, exempt from the palette check)."""
import math

from PIL import Image, ImageDraw

from .draw import threshold
from .palette import COLOURS


def enlarge(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(frames, k=4, width=900):
    """Every frame enlarged on mid grey, with its name."""
    out = Image.new('RGB', (width, 2000), (110, 110, 110))
    d = ImageDraw.Draw(out)
    x, y, row = 10, 10, 0
    for name, im in frames.items():
        big = enlarge(im, k)
        cell = max(big.width, int(d.textlength(name))) + 14
        if x + cell > width:
            x, y, row = 10, y + row + 26, 0
        out.paste(big, (x, y), big)
        d.text((x, y + big.height + 3), name, fill=(255, 255, 255))
        x += cell
        row = max(row, big.height)
    return out.crop((0, 0, width, y + row + 26))


def light(base, ambient, lights=(), shafts=(), glows=()):
    """The game's light pass (src/render/light.ts) on a still picture.

    lights: (x, y, radius, token, intensity); shafts: (x, y, token, intensity), falling down-left
    from a window; glows: (x, y, radius, token, alpha).
    """
    def unit(token):
        return [v / 255 for v in COLOURS[token]]

    base = base.convert('RGB')
    src, out = base.load(), Image.new('RGB', base.size)
    dst = out.load()
    pools = [(x, y, r, unit(t), i) for x, y, r, t, i in lights]
    falls = [(x, y, unit(t), i) for x, y, t, i in shafts]
    spots = [(x, y, r, COLOURS[t], a) for x, y, r, t, a in glows]
    for y in range(base.height):
        for x in range(base.width):
            th, sum_, add = threshold(x, y), unit(ambient), [0.0, 0.0, 0.0]
            for lx, ly, r, colour, intensity in pools:
                f = 1 - math.hypot(x - lx, (y - ly) * 1.2) / r
                if f > 0:
                    q = math.floor(f * f * (3 - 2 * f) * 6 + th) / 6 * intensity
                    sum_ = [s + c * q for s, c in zip(sum_, colour)]
            for lx, ly, colour, intensity in falls:
                t = (y - ly) / 60
                if 0 <= t < 1 and -8 - 28 * t <= x - lx < 8 - 12 * t:
                    q = math.floor((1 - (y - ly) / 66) * 4 + th) / 4 * intensity
                    sum_ = [s + c * q for s, c in zip(sum_, colour)]
            for gx, gy, r, colour, alpha in spots:
                f = 1 - math.hypot(x - gx, y - gy) / r
                if f > 0:
                    q = math.floor(f * f * 5 + th) / 5 * alpha
                    add = [a + c * q for a, c in zip(add, colour)]
            dst[x, y] = tuple(min(255, int(p * min(s, 1) + a)) for p, s, a in zip(src[x, y], sum_, add))
    return out
