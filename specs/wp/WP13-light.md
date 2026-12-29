# WP13 - Light and atmosphere (v0.4.0)

Goal: the game is lit: a dim ambient colour over the scene, warm pools around lanterns and fires, small glows on hot spots, drifting motes and steam, a vignette. Same sprites as v0.3.4, no rule change.
Read first: SPEC.md (sections 2 "M3", 4, 5, 7), `specs/design.md` section "Look v2" (rules, light model, palette v2), `art/out/shop_lit.png` and `art/out/compare.png` (open them), `art/style_target.py` functions `light()` and `particles()` (the reference maths), `src/render/scenes/GameScene.ts`, `src/render/scenes/UIScene.ts`, `src/render/fx.ts`, `src/render/sprites/interior.ts` (`BACK_WALL`), `specs/wp/WP12-look-loop.md`.
Depends on: WP12 (`npm run shot`, `__game.snap`, `__game.fps`, `__game.renderer`, `--param`).
Owns (creates): `src/data/lighting.ts`, `src/render/lightPlan.ts`, `src/render/lightPlan.test.ts`, `src/render/light.ts`, `src/render/light.test.ts`, `src/render/ambient.ts`. Edits as far as this feature needs: `src/data/palette.ts` (the eight light and ambient tokens of palette v2), `src/render/scenes/GameScene.ts`, `src/render/scenes/UIScene.ts`, `src/debug/debug.ts` and `src/main.ts` (the `light` param), `src/save/save.ts` and its test, `scripts/shot/scenarios/*.mjs` (measurements), `package.json` (version 0.4.0), `CHANGELOG.md`. Anything else needs a CCR.

## Facts about the code you will touch

- Renderer: `Phaser.AUTO` on a 480x270 canvas scaled by CSS. No blend mode, render texture or post effect is used anywhere yet.
- Phaser 3.90.0 WebGL blend functions (`node_modules/phaser/src/renderer/webgl/WebGLRenderer.js`, about line 791): ADD = `[ONE, DST_ALPHA]`, MULTIPLY = `[DST_COLOR, ONE_MINUS_SRC_ALPHA]`. So a multiply layer must be fully opaque, and additive stamps into an opaque texture simply add.
- `RenderTexture` has `fill`, `clear`, `draw`, `beginDraw`, `batchDraw`, `endDraw`.
- The world and the shop live in one coordinate space, both built once. Shop origin in world pixels: (0, 384); shop size 352x192; indoors the camera is fixed with the room at screen x 64..416, y 39..231. Outdoors the camera follows the player.
- Depth: standing things use their feet y; `DEPTH.top` is the highest game depth today. The HUD and panels are another scene (UIScene) and are always above GameScene.
- The evening tint is a full-screen `ember` rectangle in UIScene (alpha `fx.eveningTintAlpha` 0.14, shown whenever `phase === 'evening'`, indoors too).
- Particles in `fx.ts` are hand-rolled Images, not Phaser emitters. Do the same.
- `BACK_WALL` (22 wall pieces, one per shop column): `wall_lantern` at columns 3 and 11, `wallb_lantern` at column 19, `wall_window` at columns 8 and 12.

## Deliverables

- `src/data/lighting.ts`: every number and colour token of this WP (`LIGHTING`). No light number lives in `src/render/**`.
- `src/render/lightPlan.ts`: pure, no Phaser. `planLights(state, enabled): LightPlan` with `LightPlan = { on: boolean; ambient: Token; lights: Light[]; shafts: Shaft[]; glows: Glow[] }`, all positions in world pixels. `Light = { x, y, radius, colour: Token, intensity, flicker: boolean }`, `Shaft = { x, y, colour: Token, intensity }`, `Glow = { x, y, radius, colour: Token, alpha }`. It may import from `src/core`, `src/data` and `BACK_WALL`.
- `src/render/light.ts`: `lightAlpha(radius, dx, dy): number` (pure, exported for tests), the boot-time texture generation, and `createLightLayer(scene)` returning `{ update(plan, timeMs): void; destroy(): void }`.
- `src/render/ambient.ts`: motes, steam, embers, fireflies.
- `window.__game` is unchanged; a new query param `light` (see Switches).

## Behaviour and numbers

### The layer
- One `RenderTexture` of 480x270, origin (0,0), `setScrollFactor(0)`, depth `DEPTH.top + 10`, blend mode MULTIPLY. Each render frame while `plan.on`: fill it with the ambient colour (opaque), then stamp every light and shaft into it with ADD blend, at `world position - camera scroll`, rounded to whole pixels.
- When `plan.on` is false the layer, the vignette, the glows and the ambient particles are invisible and cost nothing.
- Vignette: a generated 480x270 texture drawn with MULTIPLY right above the layer (depth `DEPTH.top + 11`), same factor as `light()` in `art/style_target.py`: with `v = max(0, hypot(nx, ny) - 0.9)` where `nx`, `ny` run from -1 to 1 across the view, factor `1 - min(0.3, floor(v x 11 + t) / 5 x 0.4)`, `t` the dither threshold below.
- Glows: Images with ADD blend at depth `DEPTH.top + 12`.
- Ambient particles: depth `DEPTH.top + 12`.
- Readable overlays move above everything else in GameScene, depth `DEPTH.top + 13`: reaction bubbles and the wait bubble with its patience bar, station progress bars, stock pips. They must look the same as in v0.3.4.

### Light textures (generated at boot, white with alpha)
- Falloff for a light of radius `r` at offset `(dx, dy)` from its centre: `d = hypot(dx, dy x 1.2)`; outside `r` the alpha is 0; else `f = 1 - d / r`, `f = f x f x (3 - 2 x f)`, `alpha = floor(f x 6 + t) / 6`, where `t = (BAYER[y & 3][x & 3] + 0.5) / 16` with `BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]` and `x`, `y` the pixel's position inside the texture. That is `lightAlpha`.
- One texture per radius in use: `light_20`, `light_24`, `light_40`, `light_52`, `light_60`, `light_64`, `light_78`, `light_80`, `light_86`, each `2r` wide and `ceil(2r / 1.2)` tall. A light is stamped with its colour token as tint and its intensity as alpha.
- `shaft`: 48 wide, 60 tall. A parallelogram whose top edge spans x 28..44 at y 0 and whose bottom edge spans x 0..32 at y 59 (light falling down and to the left). Alpha inside it: `floor(fade x 4 + t) / 4` with `fade = 1 - y / 66`. Stamped with its top-left at `(shaft.x - 36, shaft.y)`.
- `glow_6` and `glow_10`: round, alpha `floor(((1 - d / r) ^ 2) x 5 + t) / 5`.
- Flicker: every 120 ms each flickering light gets a new intensity factor drawn uniformly from 0.92 to 1.08 (render-side randomness is fine here).

### Switches
- `?light=0` turns the whole pass off. It works without `?debug=1`.
- The pass is also off when the renderer is Canvas.
- When the pass is on, UIScene's `ember` evening rectangle stays hidden. When it is off, the game looks exactly like v0.3.4.

### The plan (what `planLights` returns)
Shop-local pixel (sx, sy) is world (sx, 384 + sy). `col` is a `BACK_WALL` column index.

| Area, phase | on | ambient | 
|---|---|---|
| world, day | false | - |
| world, evening | true | `ambdusk` |
| shop, day | true | `ambshop` |
| shop, evening | true | `ambnight` |

The title screen has no light pass.

Lights in the shop:

| Source | Position (shop-local) | Evening: radius, colour, intensity | Day: radius, colour, intensity | Flicker |
|---|---|---|---|---|
| each `wall_lantern` col | (col x 16 + 8, 30) | 86, `lightwarm`, 0.7 | 40, `lightwarm`, 0.25 | yes |
| each `wallb_lantern` col | (col x 16 + 8, 30) | 60, `lightwarm`, 0.7 | 40, `lightwarm`, 0.25 | yes |
| counter lamp | (56, 124) | 40, `lightwarm`, 0.45 | none | yes |
| door | (120, 182) | 52, `lightmoon`, 0.6 | 60, `lightsun`, 0.5 | no |
| each cauldron that exists, idle | (tile x 16 + 8, tile y 16 + 14) | 40, `lightfire`, 0.4 | same | yes |
| each cauldron with a job running | same | 78, `lightfire`, 0.8, plus a second light 10 px higher: 20, `lightglow`, 0.5 | same | yes |
| each table holding glowdraught (`count > 0`) | (tile x 16 + 8, tile y 16 - 2) | 20, `lightglow`, 0.5 | 20, `lightglow`, 0.3 | no |

Cauldron tiles: (18,3), and (20,3) once the second cauldron is owned. Table tiles are the shelf tiles of `specs/content.md`. Read both from the core or data tables; do not retype them.

Shafts in the shop: one per `wall_window` col at (col x 16 + 8, 32): evening `lightmoon` 0.3, day `lightsun` 0.35.

Lights outdoors, evening only:

| Source | Position | Radius, colour, intensity | Flicker |
|---|---|---|---|
| hut door | centre of the tile in front of the door | 64, `lightwarm`, 0.7 | yes |
| lantern sign, once owned | the lantern's pixel in the `hut_lantern` sprite (find it, store the offset in `lighting.ts`) | 80, `lightwarm`, 0.8 | yes |
| each glowcaps node that is standing | node centre | 24, `lightglow`, 0.45 | no |

Glows (additive, on top):

| Source | Position | Texture, colour, alpha |
|---|---|---|
| each wall lantern | (col x 16 + 8, 12) shop-local | `glow_10`, `lightwarm`, 0.5 |
| counter lamp, evening | (56, 121) | `glow_6`, `lightwarm`, 0.5 |
| brewing cauldron fire | light position | `glow_10`, `lightfire`, 0.6 |
| brewing cauldron brew | 10 px higher | `glow_10`, `lightglow`, 0.5 |
| table holding glowdraught | light position | `glow_6`, `lightglow`, 0.5 |
| glowcaps node, evening | node centre | `glow_6`, `lightglow`, 0.5 |

### Ambient particles (only while the pass is on)
- Motes: 6 per shaft, each a 1x1 px Image in the shaft's colour at alpha 0.6, spawned at a random point inside the shaft, drifting 4 px/s down and to the left, fading in and out over a 4 s life, then respawned.
- Steam: over each brewing cauldron one 2x2 `bone` puff every 300 ms at alpha 0.5, rising 10 px/s from 4 px above the pot with up to 3 px of sideways jitter, life 1.2 s, fading out.
- Embers: over each brewing cauldron one 1x1 `emberhot` spark every 500 ms, rising 20 px/s, life 0.8 s.
- Fireflies: outdoors in the evening, 8 of them, each a 2x2 `grasslight` Image that wanders at 6 px/s inside the owned plots and blinks on a 1.5 s cycle (visible half of the cycle).

All of these numbers go in `LIGHTING`.

### Saves
v0.4.0 must load a v0.3.x save: M3 changes no state. In `src/save/save.ts` a save loads when its major equals the game's major and its minor is at least 3 and not above the game's minor; `fillDefaults` runs as today. Update the comment that states the rule.

### Release
`package.json` version 0.4.0. `CHANGELOG.md`: one entry, plain words (lit shop, glows, steam and motes, `?light=0`).

## Acceptance tests

- [ ] `npm run verify` -> green; no existing test removed.
- [ ] `lightPlan.test.ts`: world by day -> `on: false`; shop in the evening -> `ambient: 'ambnight'`, exactly 3 lantern lights at shop-local x 56, 184, 312, one door light, one counter lamp, 2 shafts; shop by day -> `ambient: 'ambshop'`, no counter lamp; an idle cauldron -> one light of radius 40; a running job -> radius 78 plus the brew light and two glows; a table holding glowdraught adds one light and one glow, a table holding tonic adds none; `enabled: false` -> `on: false` in every area and phase; world in the evening with 2 standing glowcaps -> 2 node lights.
- [ ] `light.test.ts`: `lightAlpha(40, 0, 0)` is 1; it is 0 at distance 40 and beyond; over a full texture it takes at most 7 distinct values; `lightAlpha(40, 0, 20)` is lower than `lightAlpha(40, 20, 0)` (the 1.2 squash).
- [ ] Save test: a file written as 0.3.4 loads under 0.4.0; one written as 0.2.1 returns null; one written as 0.5.0 returns null under 0.4.0.
- [ ] `npm run shot -- shop-evening` and `npm run shot -- shop-evening --param light=0`, with these `snap` measurements written to the report. A = (240, 71, 16, 16), the floor under the lantern of column 11. B = (272, 183, 16, 16), the floor at tile (13,9). Luminance = 0.299 r + 0.587 g + 0.114 b. Lit: lum(A) >= 1.5 x lum(B). Unlit: lum(A) and lum(B) differ by at most 15%. lum(B) lit <= 0.75 x lum(B) unlit. lum(A) lit >= 0.85 x lum(A) unlit. If a table or a customer covers A or B in your staged scene, move the measured tile along the same row and say so.
- [ ] `npm run shot -- world-day` with and without `--param light=0`: `snap(0, 0, 480, 270)` equal within 1 per channel.
- [ ] `npm run shot -- world-evening` with and without `--param light=0`: the lit whole-frame luminance is below 0.9 x the unlit one.
- [ ] `npm run shot -- all` -> every scenario ok, `consoleErrors` empty, `leftover headless processes: 0`.
- [ ] Look loop, at least two rounds: open `art/shots/shop-evening.png` next to `art/out/shop_lit.png`. Report in words what matches and what does not (pool size and warmth, how dark the corners are, whether bubbles and bars are still readable, whether the back room reads). Fix what is fixable inside this WP's numbers and say which numbers you changed and why.
- [ ] Browser (brain, after merge): in the visible pane, `shop-evening` staged by hand, `__game.fps()` at least 55 after 5 s; `?light=0` looks like v0.3.4.

## Allowed deferrals

None.

## Out of scope

New sprites or any change to existing sprite pixels (WP14 on). Light blocked by walls. Normal maps, Phaser's Light2D pipeline, bloom or blur post effects. A lights toggle in the pause menu. Day-to-evening colour transitions outdoors. Any change in `src/core/**`.
