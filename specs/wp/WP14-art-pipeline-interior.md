# WP14 - Art pipeline and the shop interior (v0.4.1)

Goal: art comes from Pillow scripts, ships as PNG, and replaces code sprites by name at boot; the shop interior is the first family redrawn, so the shop in the game looks like `art/out/shop_lit.png`.
Read first: SPEC.md (sections 2 "M3", 4, 6, 7), `specs/design.md` section "Look v2" (all of it), `art/out/shop_lit.png`, `art/out/shop_flat.png` and `art/out/compare.png` (open them), `art/style_target.py` (the drawing code you start from), `src/render/sprites/{format,generate,index,interior,structures,catalog,toads}.ts`, `src/render/scenes/BootScene.ts`, `src/render/scenes/GameScene.ts` (`drawInterior`, `syncShop`), `src/audio/audio.ts` (how a `public/` file is loaded with `import.meta.env.BASE_URL`), `src/data/lighting.ts`.
Depends on: WP13 (the light pass is on; the shop is judged lit), WP12 (`npm run shot`).
Owns (creates): `art/build.py`, `art/requirements.txt`, `art/README.md`, `art/palette.json`, `art/lib/**`, `art/sprites/__init__.py`, `art/sprites/interior.py`, `scripts/export-palette.mjs`, `scripts/art.mjs`, `public/art/atlas.png`, `public/art/atlas.json`, `public/art/shop_bg.png`, `src/render/sprites/art.ts`, `src/render/sprites/art.test.ts`, `src/render/shelfIcons.ts`, `src/render/shelfIcons.test.ts`. Edits as far as this feature needs: `src/data/palette.ts` (the rest of palette v2), `src/data/data.test.ts`, `src/data/tuning.ts` (the three shelf icon numbers), `src/render/sprites/generate.ts`, `src/render/scenes/BootScene.ts`, `src/render/scenes/GameScene.ts`, `src/debug/debug.ts` and `src/main.ts` (the `art` param), `scripts/shot/scenarios/*.mjs`, `package.json` and `package-lock.json` (script `art`, version 0.4.1), `.gitignore`, `CHANGELOG.md`, `README.md`. Read-only: `art/style_target.py`, `art/ref/`, and `art/out/` except the new folder `art/out/preview/`. Anything else needs a CCR.

## Facts about the code you will touch

- All sprites are frames of one canvas texture whose key is `atlas`, packed at boot by `buildAtlas` in `generate.ts` from `SPRITES` (`index.ts`): 186 frames, of which 30 are `<name>_hl` highlight variants. Phaser refuses to create a canvas texture under a key that is taken, so nothing you load may use the key `atlas`.
- Render code refers to frames by name and never to pixel data, except: `font.ts` imports `writePixels`, `GameScene.ts` reads `SPRITES.counter.h`, and `BACK_WALL` and `TILL_KEYS_AT` are imported from the sprite modules.
- `index.ts` builds three kinds of entry: `plain()`, `outlined()` (an `ink` outline is painted at boot on the clear pixels next to opaque ones) and `targetable()` (the same, plus `<name>_hl` with that outline in `bone`).
- BootScene's `preload` loads audio only; `create` calls `buildAtlas` and `buildFont`. A file that fails to load raises a load-error event and loading carries on.
- The shop is drawn tile by tile in `drawInterior` (one Image per tile: floor variants, the `BACK_WALL` row of 16x32 wall pieces, side and front walls, partition, threshold), plus flats (`rug`, `doormat`, `hearth_glow`).
- A table's stock is drawn in `syncShop` as one `icon_<item>` Image plus pips.
- `scripts/check-size.mjs` counts only `dist/**/*.js`.
- `art/style_target.py` writes the approved target pictures into `art/out/` when run as a script. Never run it. Copy the functions you need into `art/lib/`.
- `src/data/data.test.ts` pins the number of `PALETTE` keys (33 after WP13).

## Deliverables

### Python side
- `art/requirements.txt`: one line, `pillow==13.0.0`.
- `art/README.md`: how to set up (`py -3.12 -m venv art/.venv`, then `art/.venv/Scripts/python -m pip install -r art/requirements.txt`; the POSIX paths too), how to rebuild, how to add a sprite. Installing that one package into `art/.venv` is allowed; install nothing else and nothing outside the venv.
- `scripts/export-palette.mjs`: writes `art/palette.json` (`{ "token": "#rrggbb", ... }`, tokens in file order) from `src/data/palette.ts`. `palette.ts` stays the only place a colour is typed.
- `scripts/art.mjs` behind `npm run art`: runs the palette export, then `art/build.py`. The Python it uses: the path in the env var `ART_PYTHON` if set, else the venv's interpreter under `art/.venv`. If neither exists it prints the two setup commands and exits 2. `npm run art -- --check` builds into a temp folder and exits 1 if any built file differs from the committed one.
- `art/lib/`: palette loading by token name, the drawing helpers (copied from `R`, `spr` and the plank, flagstone and wall functions of `art/style_target.py`), the atlas packer, the preview composer with the study's light maths.
- `art/sprites/interior.py`: one function per frame or frame group, plus `EXPECTED`, the list of frame names this module must produce. `art/build.py` imports each module under `art/sprites/` that is listed in it and collects `{ name: Image }`.
- Build outputs: `public/art/atlas.png` (frames packed with 1 px padding, width at most 512), `public/art/atlas.json` (`{ "frames": { "<name>": { "x": 0, "y": 0, "w": 16, "h": 16 } } }`, keys sorted), `public/art/shop_bg.png` (352x192).
- Build checks, each a hard failure: every pixel's alpha is 0 or 255; every opaque pixel's colour is in `art/palette.json`; no two frames share a name; each module produces exactly the atlas frame names in its `EXPECTED` (a missing or an extra frame fails, so a forgotten frame cannot hide behind its code sprite; whole-screen pictures such as `shop_bg` are returned separately, are not in `EXPECTED` and are not counted in the printed frame count); building twice gives identical bytes (no timestamps, seeded randomness only).
- Previews for your own eyes, git-ignored under `art/out/preview/`: `interior_sheet.png` (every frame of this WP at 4x on a mid-grey background, labelled) and `shop_mock.png` (the room composed from `shop_bg` and the furniture frames at the game's positions, with the study's light pass applied, at 3x). Previews are exempt from the palette check.

### Game side
- `src/render/sprites/art.ts` (Vitest imports it under Node, where a runtime `import Phaser` throws: use `import type` for Phaser types, or keep `highlightPixels` in a Phaser-free file that `art.ts` re-exports):
  - `loadArt(scene, enabled)`: called from BootScene `preload`. When enabled it queues `art/atlas.png` under the key `art_atlas`, `art/atlas.json` under `art_frames` and `art/shop_bg.png` under `shop_bg`, with the same base-URL rule as the audio and `?v=<APP_VERSION>` appended to each URL (a browser must never pair a new JSON with a cached old PNG after a release). When not enabled it queues nothing. A missing file must not stop the boot: the game then runs on code sprites.
  - `artFrames(scene, enabled)`: the usable frames, or none when art is off or either atlas file failed to load.
  - `highlightPixels(rgba, w, h)`: pure. Returns a copy in which every opaque pixel that touches a transparent pixel or the frame edge (4-neighbourhood) is recoloured `bone`.
- `buildAtlas` change: for every name, if the art has a frame of that name **and the same width and height as the code sprite**, the frame's pixels are used instead of the code sprite's. A size mismatch logs one `console.warn` naming the frame and keeps the code sprite. For a name that has a `_hl` variant, the variant is `highlightPixels` of the art frame. The art carries its own outline, so the boot-time `ink` outline is not applied to art frames. Frames in the art that have no code sprite are added under their own name.
- `drawInterior` change: when the `shop_bg` texture is loaded and art is on, draw it as one Image at the shop origin at `DEPTH.ground` and skip the per-tile floor, wall, side wall, front wall, partition and threshold Images. `rug`, `doormat` and `hearth_glow` stay separate flats.
- `src/render/shelfIcons.ts`: pure `shelfIconOffsets(count): { dx: number; dy: number }[]`, in draw order. It returns `min(count, shelfIconMax)` entries; entry `i` of `n` has `dx = (2i - (n - 1)) x shelfIconGap / 2` and `dy = 0`, except that with three entries the middle one has `dy = shelfIconDrop` and comes last (drawn on top). Numbers in `src/data/tuning.ts`: `shelfIconMax` 3, `shelfIconGap` 4, `shelfIconDrop` 1. So 1 -> dx 0; 2 -> dx -2, 2; 3 -> dx -4, 4, then 0 one pixel lower.
- `syncShop` change: a table draws one `icon_<item>` Image per entry of `shelfIconOffsets(count)`, offset from where the single icon sits today. Pips are unchanged. This applies with art on or off.
- Switch: `?art=0` ignores `public/art/` entirely. It works without `?debug=1`.

## Behaviour and numbers

### What to draw
Same names, same sizes, same anchor as the code sprites (read each size from the code; `sprites.test.ts` lists them). These 17 names are this module's `EXPECTED`:

`shelf` 16x16, `counter` 48x25, `order_board` 16x24, `sign_open` 16x24, `sign_closed` 16x24, `cot` 32x20, `rug` 48x32, `doormat` 16x16, `hearth_glow` 48x24, `mortar` 16x16, `mortar_stone` 16x16, `cauldron_0` 16x20, `cauldron_1` 16x20, `cauldron_idle` 16x20, `crate` 16x16, `catalog` 16x24, `till_flash` 10x5.

New: `shop_bg` 352x192, as its own file.

Not redrawn in M3: the 24 floor, wall, partition and threshold tiles (they are used only with `?art=0`, since `shop_bg` replaces them) and the four `shadow_*` frames.

Rules for these frames:
- Follow "Look v2": ramps, a light top edge and a dark bottom edge on everything that stands, the `outline` token around things you can use.
- The study's table, counter and cauldron are taller than these frames: redraw them to fit, do not scale them down.
- The study uses a few colours that are not palette tokens. Use the nearest token.
- A frame that has a `_hl` variant in the code keeps a shape whose outer ring can turn `bone` without losing the read.
- Keep what each thing means: `sign_open` and `sign_closed` must differ at a glance; `cauldron_0` and `cauldron_1` are two bubbling frames and `cauldron_idle` has no fire; `mortar_stone` is the upgraded mortar; `till_flash` is the small flash drawn over the till.
- The counter keeps the till where the code sprite has it, with its keys at `TILL_KEYS_AT` (10 px wide, 5 px tall) drawn lit in `coin` and `emberhot`: the light plan puts the evening till lamp on those keys. Draw no candle on the counter.

### `shop_bg`
One picture of the empty room: plank floor in the front room (columns 1-13), flagstones in the back room (columns 15-20), the 32 px back wall, side walls, the front wall with the door gap at column 7, the partition at column 14 with its doorway at row 6. Start from `build()` of the study and keep these constraints:
- Wall decor sits where `BACK_WALL` says, because the lights and the order board are placed from it: a lantern in columns 3, 11 and 19 with its flame near y 12 of the wall, a window in columns 8 and 12, plain wall in column 5 (the `order_board` sprite hangs there), jars or herbs elsewhere as `BACK_WALL` names them. Each piece of decor stays inside its own 16 px column: the study's windows are 20 px wide and off the grid, redraw them 16 px wide at x 128 and 192.
- Nothing is drawn on a tile the player can walk on except floor: no barrels, plants, sacks or logs on the floor. Decor belongs on the walls.
- A soft dark strip under the back wall (at most 3 px tall) and along the left wall (at most 2 px wide) is part of the picture. Build it from the floor ramp's darker tokens, not from alpha or blended colours.
- No table, counter, rug, doormat, sign, cauldron, mortar, cot or character in it.

### Palette
Add the remaining 45 palette v2 tokens to `src/data/palette.ts` exactly as listed in `specs/design.md` (names and hex; `wood` already exists; the eight light and ambient tokens came with WP13). Do not change an existing token. `src/data/data.test.ts`: the key count becomes 78.

### Budgets
Everything under `public/art/` stays under 400 KB in total.

### Release
`package.json` and `package-lock.json` version 0.4.1. `CHANGELOG.md`: one entry (new shop art, goods shown on tables, `?art=0`).

## Acceptance tests

- [ ] `npm run verify` -> green; no existing test removed.
- [ ] `npm run art` -> exit 0 and prints the frame count (17); `npm run art -- --check` right after -> exit 0.
- [ ] Change one pixel of a frame to a colour outside the palette, run `npm run art` -> it fails naming the frame and the colour. Remove one name's function -> it fails naming the missing frame. Revert both.
- [ ] `art.test.ts`: `public/art/atlas.json` parses; every frame name is either a `SPRITES` name with the same w and h, or in an explicit list of new names (empty in this WP); every frame rectangle lies inside the PNG (read width and height from the PNG header bytes); the files under `public/art/` total under 400 000 bytes; `shop_bg.png` is 352x192; `highlightPixels` on a 4x4 opaque square in a 6x6 frame recolours its 12 border pixels and leaves the 4 inner ones.
- [ ] `shelfIcons.test.ts`: counts 0, 1, 2, 3 and 5 give 0, 1, 2, 3 and 3 entries with the offsets above.
- [ ] `export-palette` round trip: `art/palette.json` has exactly the tokens and values of `palette.ts` (a Vitest test reads both).
- [ ] `npm run shot -- shop-evening` -> ok; `npm run shot -- shop-evening --param art=0` -> ok and it shows the old sprites; `npm run shot -- shop-day` -> ok. `consoleErrors` empty in all three.
- [ ] In `shop-evening` with the new art: the WP13 measurements A, B, C and D still hold, with the baselines WP13 names (A, B and D against `shop-evening --param light=0`, C against `shop-day --param light=0`).
- [ ] Look loop, at least three rounds: open `art/out/preview/shop_mock.png` and `art/shots/shop-evening.png` next to `art/out/shop_lit.png`. Report what matches and what does not, and what you changed between rounds. Say whether each lantern's light sits on its drawn lantern and the till lamp on the till.
- [ ] Browser (brain, after merge): the shop by day and in the evening, interact with every station and the counter, highlight outlines show on the targets, `?art=0` falls back.

## Allowed deferrals

None.

## Out of scope

Characters, icons, outdoor sprites, the UI (WP15 to WP17). New decor objects, new collision, moved furniture. Changing light numbers. Removing the code sprites or their tests. Any change in `src/core/**`.
