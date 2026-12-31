# Drawn art

Python scripts draw the sprites with Pillow. The built files in `public/art/` are committed, so the game, `npm run verify` and CI never need Python. At boot a frame replaces the code sprite of the same name and size; `?art=0` shows the code sprites.

## Set up, once per checkout

```bash
py -3.12 -m venv art/.venv                                        # Windows
art/.venv/Scripts/python -m pip install -r art/requirements.txt

python3.12 -m venv art/.venv                                      # macOS, Linux
art/.venv/bin/python -m pip install -r art/requirements.txt
```

Or set `ART_PYTHON` to the path of another Python that has the same Pillow.

## Build

- `npm run art` writes `art/palette.json` (from `src/data/palette.ts`, the only place a colour is typed), `public/art/` and the previews in `art/out/preview/` (not committed). Commit the first two with the sources.
- `npm run art -- --check` builds into a temp folder and fails if a committed file differs.
- Then look: `art/out/preview/<family>_sheet.png` for the frames, `npm run shot -- shop-evening` for the game. The shot must build (no `--no-build`) after a change of art, because `dist/` holds a copy.

The build fails on a half-clear pixel, a colour outside the palette, a name used twice, a frame missing from or not in `EXPECTED`, and when two builds differ.

## Where things are

| File | What |
|---|---|
| `sprites/<family>.py` | One family: `EXPECTED` (its frame names), `family` (what it draws), `previews(frames, screens)` (extra pictures for our eyes, `{}` if none; a `(pictures, ms)` pair is saved as a gif) |
| `lib/draw.py` | `rect`, `px`, `spr` (pixel map), `outline`, `threshold` (4x4 dither) |
| `lib/materials.py` | Planks, flagstones, walls |
| `lib/preview.py` | Enlarging, the labelled sheet, the game's light pass on a still picture |
| `lib/family.py`, `lib/pack.py`, `lib/palette.py`, `build.py` | Registering, packing, colours, checks |
| `style_target.py`, `out/`, `ref/` | The study the look came from. Never run it: it overwrites the approved pictures |

## Add a sprite

```python
EXPECTED = [..., 'stool']

@family.frame('stool', 16, 16)    # the size of the code sprite of that name
def stool(im):                    # im is clear; colours are palette tokens
    rect(im, 3, 6, 10, 3, 'wood5')
    ...
    outline(im)
```

Stack the decorator to draw several frames with one function; extra arguments go to the function (see `cauldron`). `@family.screen` makes a whole picture with its own file. Random detail comes from `random.Random('<name>')`, so that nothing else changes when a frame is added. A new family is a module listed in `MODULES` in `build.py`. A frame without a code sprite also needs render code, and its name in `NEW_FRAMES` of `src/render/sprites/art.test.ts`.

## Rules that came out of the look loop

- Paint things at their fully lit brightness: the game's light only darkens.
- End with `outline(im)` and keep a 1 px clear margin. The game turns that outer ring bone when the thing is the target, so a part needs at least one pixel inside its outline to stay readable. Flat things (rugs, light on the floor) have no outline.
- Do not paint a shadow under a thing: the game draws it.
- At 16 px, a table is a pale top, a dark front and legs with a gap between them. A cloth that covers the whole front reads as an armchair.
- Dither between neighbours on a ramp. Bright dots on a dark floor read as a screen door.
- Check where the game draws over a sprite (goods, count pips, till flash, glows) before placing detail there.
- `waterlight` is as bright as `grass`: use it for damp ground.
- A mark on a ground variant ends inside its tile, because the neighbour may be another variant or mirrored.
