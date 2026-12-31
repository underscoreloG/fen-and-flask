# WP16 - Outdoor marsh (v0.4.3)

Goal: the marsh outside is redrawn in the "Look v2" style: ground, water, shores, gathering nodes, garden beds, the hut and the signpost, as PNG frames that replace the code sprites by name, and the outdoor evening is tuned.
Read first: SPEC.md (sections 2 "M3", 6, 7), `specs/design.md` (the whole file: the first "Look" section holds the outdoor mood and the readability rules; "Look v2" holds the style), `art/out/shop_lit.png` (open it: the outdoors must feel like the same game), `art/README.md`, `art/lib/`, `art/sprites/interior.py`, `src/render/sprites/{tiles,gathering,structures,catalog}.ts`, `src/render/scenes/GameScene.ts` (`drawGround`, `shoreFrame`, the frame lists `GRASS_FRAMES` and `ROAD_FRAMES`), `src/data/lighting.ts`, `src/render/lightPlan.ts`.
Depends on: WP15 (characters are final, so the ground is judged with them on it), WP14 (pipeline), WP13 (light pass).
Owns (creates): `art/sprites/outdoor.py`. Edits: `art/lib/**` (helpers this family needs), `art/build.py` (register the module and add this WP's checks), rebuilt `public/art/atlas.png` and `atlas.json`, `src/data/lighting.ts` (outdoor numbers only), `src/render/lightPlan.test.ts` (the tests that pin those numbers), `scripts/shot/scenarios/*.mjs`, `package.json` and `package-lock.json` (version 0.4.3), `CHANGELOG.md`. Anything else needs a CCR.

Setup: `art/.venv` is git-ignored, so a fresh worktree has none. Create it as `art/README.md` says (it installs `pillow==13.0.0` and nothing else), or set `ART_PYTHON` to an interpreter that already has that package.

## What to draw

Same names and sizes as the code sprites. Count: 31 frames; these names are this module's `EXPECTED`, so the build fails if one is missing.

| Group | Frames | Size |
|---|---|---|
| Ground | `grass_0`, `grass_1`, `grass_2`, `road_0`, `road_1` | 16x16 |
| Water | `water_0`, `water_1` | 16x16 |
| Shores | `shore_top`, `shore_left`, `shore_right`, `shore_corner_tl`, `shore_corner_tr`, `bank_front`, `bank_corner_bl`, `bank_corner_br` | 16x16 |
| Nodes | `node_mintbush`, `node_glowcaps`, `node_reedclump`, `node_stump`, `node_emberplant` | 16x16 |
| Garden | `bed_empty`, `bed_sprout_{mint,glowcap,emberroot}`, `bed_ready_{mint,glowcap,emberroot}` (7) | 16x16 |
| Buildings | `hut`, `hut_board`, `hut_lantern` 48x48, `signpost` 16x24 (4) | as listed |

## Rules

- Tiles repeat: every ground and water tile must tile with itself and with its variants on all four sides with no visible seam or grid. Check it on a 12x8 preview field built with the game's own variant weights (`GRASS_FRAMES`: `grass_0` five times in ten, `grass_1` twice, `grass_2` three times).
- The ground is quiet and has no outline: a base tone, sparse tufts and a few darker blades. `grass_1` and `grass_2` add variety (a flower, a tuft, a puddle edge), never a strong shape that shows the grid. What draws the grid is the same mark repeating every 16 px, not only a dark edge: `grass_0` covers half the field, so keep it almost featureless; put the marks of `grass_1` and `grass_2` at different off-centre places and at low contrast. One water frame covers all the water at a time: few, low-contrast ripples at uneven heights that wrap across the tile edges, very few glints. If the grid still shows in the real screenshot after honest rounds, raise a CCR for hash-based flipping in `drawGround` instead of repainting again.
- Water: `water_0` and `water_1` are two frames of the same ripples, shifted; deep tones from the teal ramp, a few `waterlight` glints. Shore and bank tiles show where land ends: a lit lip on top edges, a dark bank on front edges. The 8 shore and bank tiles are overlays drawn on top of the animated water tile: keep clear every pixel where water must show, as the code sprites do (an opaque shore tile would freeze the water under it).
- Nodes read as things to hit: the `outline` token around them, a clear silhouette per type, and the colour that tells the ingredient (mint green, glowcap teal with `glowhot` caps, reed straw, stump wood, emberplant orange). Their `_hl` variant is generated, so keep a shape whose outer ring can turn `bone`.
- Garden beds: `bed_empty` is tilled soil; `sprout` and `ready` differ at a glance per crop; `ready` shows the ingredient's colour.
- Hut: the same footprint, door position and silhouette idea as the code sprite (the door tile and the lantern position are used by the game and by the light plan). `hut_board` is the hut with the signboard, `hut_lantern` the hut with the signboard and the lantern sign. Thatch from the straw tones, timber from the wood ramp, a warm window.
- By day there is no light pass: the unlit art must look good on its own. In the evening the `ambdusk` ambient and the hut lights apply.

## Light tuning (outdoors only)

After the art is in, look at `world-evening` and adjust only these keys of `src/data/lighting.ts` if the scene reads too dark or too flat: `lights.hutDoor`, `lights.hutLantern`, `lights.glowcaps`, `glows.glowcaps`, `at.hutLantern`, `fireflies`. Every other key is shared with the shop and frozen, and `ambdusk` (in `palette.ts`) is not yours: if the evening stays too dark, report it with a picture. If the lantern moved inside `hut_lantern`, update its stored offset. Report old and new values. Update the `lightPlan` tests that pin those numbers.

## New screenshot scenes

The older outdoor scenes never show 14 of the 31 frames (the ember plant, six bed states, two huts, the right and bottom shores). Add these, and leave `world-day`, `world-evening` and `world-creatures` staged as they are (they are the before-and-after pair):

- `garden-day`: the signboard owned (`hut_board`), the four beds showing a mix of ready and sprout.
- `garden-evening`: the lantern sign owned (`hut_lantern`), the other bed states; it proves that `at.hutLantern` sits on the drawn lantern.
- `east-day`: the east plot bought through the game's own buy command if the core accepts it, the player near the south-east corner next to an ember plant, so the banks and a node's bone highlight are both in view.

Each asserts its staged state. Together with the older scenes, all 31 frames must have been on screen; list which scene shows which frame in the report.

## Previews for your own eyes (git-ignored, `art/out/preview/`)

- `outdoor_sheet.png`: every frame at 4x, labelled.
- `outdoor_field.png`: a 12x8 tile field with grass variants, a road row, a water border with all shore and bank pieces, the hut, the five nodes and the beds, at 3x. `outdoor_field_dusk.png`: the same with the `ambdusk` ambient and a hut light, at 3x.

## Acceptance tests

- [ ] `npm run verify` -> green.
- [ ] `npm run art` -> exit 0; `npm run art -- --check` -> exit 0.
- [ ] `npm run art` prints 109 frames (78 + 31), and `art.test.ts` passes: every frame matches its code sprite's size.
- [ ] A seam check in `art/build.py`: for each of `grass_0`, `grass_1`, `grass_2`, `road_0`, `road_1`, `water_0`, `water_1`, no pixel of the `outline`, `ink` or `walltop` tokens lies on the tile's outer ring (a dark pixel on the ring draws the grid).
- [ ] `npm run shot -- world-day` and `npm run shot -- world-evening` -> ok, `consoleErrors` empty; the WP13 measurements still hold against `--param light=0` (day equal within 1 per channel, evening lit below 0.9 of unlit). `garden-day`, `garden-evening` and `east-day` -> ok.
- [ ] Look loop, at least three rounds: open `outdoor_field.png`, `outdoor_field_dusk.png` and both screenshots. Report whether the grid shows, whether nodes stand out from the ground at the game's size, whether the water reads as water, and what you changed between rounds.
- [ ] Browser (brain, after merge): walk the home plot and the east plot, hit each node type, plant and harvest a bed, evening outdoors with the lantern sign owned.

## Allowed deferrals

None.

## Out of scope

New tile kinds or variants (they need render code), animated grass, weather, a day-to-evening transition, plot fog styling, any change under `src/` other than `src/data/lighting.ts` and `src/render/lightPlan.test.ts`.

## As built (2026-12-31)

CCR 1 applied by the brain in `GameScene.drawGround`: half the grass tiles are mirrored left to right by hash, and the variant weights are now `grass_0` seven in ten, `grass_1` one, `grass_2` two, because the marks still read as a pattern. Light numbers: `lights.hutDoor` radius 84 at 0.85, `lights.glowcaps` radius 30 at 0.5, 12 fireflies.
