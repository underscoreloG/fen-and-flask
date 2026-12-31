"""Builds the drawn art: python art/build.py --palette P --out DIR [--preview DIR]. Run it through
`npm run art`, which finds the Python and exports the palette first (art/README.md)."""
import argparse
import io
import json
from pathlib import Path

from lib import palette
from lib.pack import pack
from lib.preview import sheet
from sprites import characters, interior, outdoor

MODULES = [interior, characters, outdoor]


def fail(message):
    raise SystemExit(f'art: {message}')


def check_pixels(name, im):
    known = set(palette.COLOURS.values())
    for i, (r, g, b, a) in enumerate(im.get_flattened_data()):
        at = f'{name} at {i % im.width},{i // im.width}'
        if a not in (0, 255):
            fail(f'{at}: alpha {a} is neither 0 nor 255')
        if a == 255 and (r, g, b) not in known:
            fail(f'{at}: colour #{r:02x}{g:02x}{b:02x} is not in the palette')


def check_characters(frames):
    """The rules of specs/wp/WP15 on who may be plum and which frames must differ."""
    plum = {palette.rgba(t) for t in ('plum0', 'plum1', 'plum', 'plumlight')}
    for name, im in frames.items():
        if name.startswith(('customer_', 'face_', 'toad_')) and plum & set(im.get_flattened_data()):
            fail(f'{name} is plum: only creatures are')
        if name.endswith('_0') and f'{name[:-1]}1' in frames and im.tobytes() == frames[f'{name[:-1]}1'].tobytes():
            fail(f'{name} and {name[:-1]}1 are the same')
        if name.endswith('_swing_copper'):
            plain = frames[name.removesuffix('_copper')]
            if im.tobytes() == plain.tobytes() or im.getchannel('A').tobytes() != plain.getchannel('A').tobytes():
                fail(f'{name} must have the shape of the plain swing in other colours')


def check_ground(frames):
    """A dark pixel on the rim of a repeating tile draws the grid (specs/wp/WP16)."""
    dark = {palette.rgba(t) for t in ('outline', 'ink', 'walltop')}
    for name in ('grass_0', 'grass_1', 'grass_2', 'road_0', 'road_1', 'water_0', 'water_1'):
        im = frames[name]
        for y in range(im.height):
            for x in range(im.width):
                if (x in (0, im.width - 1) or y in (0, im.height - 1)) and im.getpixel((x, y)) in dark:
                    fail(f'{name} at {x},{y}: a dark pixel on the rim of a ground tile')


def png(im):
    out = io.BytesIO()
    im.save(out, 'PNG', optimize=True)
    return out.getvalue()


def draw():
    """Every frame and whole-screen picture, checked."""
    frames, screens = {}, {}
    for module in MODULES:
        family = module.family
        missing = sorted(set(module.EXPECTED) - set(family.frames))
        extra = sorted(set(family.frames) - set(module.EXPECTED))
        if missing or extra:
            fail(f'{module.__name__}: missing frames {missing}, frames not in EXPECTED {extra}')
        for into, drawn in ((frames, family.frames), (screens, family.screens)):
            for name, render in drawn.items():
                if name in frames or name in screens:
                    fail(f'the name {name} is used by two modules')
                into[name] = render()
                check_pixels(name, into[name])
    return frames, screens


def files(frames, screens):
    atlas, rects = pack(frames)
    out = {f'{name}.png': png(im) for name, im in screens.items()}
    out['atlas.png'] = png(atlas)
    out['atlas.json'] = (json.dumps({'frames': rects}, indent=1) + '\n').encode()
    return out


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--palette', required=True)
    args.add_argument('--out', type=Path, required=True)
    args.add_argument('--preview', type=Path)
    args = args.parse_args()
    palette.load(args.palette)

    frames, screens = draw()
    check_characters(frames)
    check_ground(frames)
    built = files(frames, screens)
    if files(*draw()) != built:
        fail('building twice gave different files: use random.Random with a fixed seed, no clock')
    args.out.mkdir(parents=True, exist_ok=True)
    for name, data in built.items():
        (args.out / name).write_bytes(data)
    print(f'art: {len(frames)} frames, {len(screens)} whole pictures, {sum(map(len, built.values()))} bytes')

    if args.preview:
        args.preview.mkdir(parents=True, exist_ok=True)
        for module in MODULES:
            short = module.__name__.split('.')[-1]
            sheet({n: frames[n] for n in module.EXPECTED}).save(args.preview / f'{short}_sheet.png')
            for name, im in module.previews(frames, screens).items():
                if isinstance(im, tuple):  # (pictures, ms for each)
                    steps, ms = im
                    steps[0].save(args.preview / f'{name}.gif', save_all=True, append_images=steps[1:], duration=ms, loop=0)
                else:
                    im.save(args.preview / f'{name}.png')


if __name__ == '__main__':
    main()
