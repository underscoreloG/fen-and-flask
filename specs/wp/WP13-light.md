# WP13 - Light and atmosphere (v0.4.0)

Goal: the game is lit: a dim ambient colour over the scene, warm pools around lanterns and fires, small glows on hot spots, drifting motes and steam, a vignette. Same sprites as v0.3.4, no rule change.
Read first: SPEC.md (sections 2 "M3", 4, 5, 7), `specs/design.md` section "Look v2" (rules, light model, palette v2), `art/out/shop_lit.png` and `art/out/compare.png` (open them), `art/style_target.py` functions `light()` and `particles()` (the reference maths; read it, never run it: running it overwrites the approved target pictures), `src/render/scenes/GameScene.ts`, `src/render/scenes/UIScene.ts`, `src/render/fx.ts`, `src/render/sprites/interior.ts` (`BACK_WALL`), `src/render/sprites/toads.ts` (`TILL_KEYS_AT`), `specs/wp/WP12-look-loop.md`.
Depends on: WP12 (`npm run shot`, `__game.snap`, `__game.fps`, `__game.renderer`, `--param`, `measures` in the report).
Owns (creates): `src/data/lighting.ts`, `src/render/lightPlan.ts`, `src/render/lightPlan.test.ts`, `src/render/light.ts`, `src/render/light.test.ts`, `src/render/ambient.ts`. Edits as far as this feature needs: `src/data/palette.ts` (the eight light and ambient tokens of palette v2), `src/data/data.test.ts`, `src/render/scenes/GameScene.ts`, `src/render/scenes/UIScene.ts`, `src/debug/debug.ts` and `src/main.ts` (the `light` param), `src/save/save.ts` and `src/save/save.test.ts`, `scripts/shot/scenarios/*.mjs` (measurements), `package.json` and `package-lock.json` (version 0.4.0), `CHANGELOG.md`. Anything else needs a CCR.

## Facts about the code you will touch

- Renderer: `Phaser.AUTO` on a 480x270 canvas scaled by CSS. No blend mode, render texture or post effect is used anywhere yet.
- Phaser 3.90.0 WebGL blend functions (`node_modules/phaser/src/renderer/webgl/WebGLRenderer.js`, about line 791): ADD = `[ONE, DST_ALPHA]`, MULTIPLY = `[DST_COLOR, ONE_MINUS_SRC_ALPHA]`. A multiply layer must therefore be fully opaque. ADD multiplies what is already there by the destination's alpha, so additive stamps only add up correctly on a destination that is already opaque.
- `RenderTexture.beginDraw` draws into the renderer's own capture target, which starts cleared to transparent, not onto what `fill` put in the texture. `endDraw` then blits that capture onto the texture using the last blend mode that was set. `batchDraw` honours tint, alpha and blend mode for Game Objects, not for a texture key or frame name.
- The world and the shop live in one coordinate space, both built once. Shop origin in world pixels: (0, 384); shop size 352x192; indoors the camera is fixed with the room at screen x 64..416, y 39..231. Outdoors the camera follows the player, and the follow scroll is applied when the camera renders, so a scroll value read in `update()` is one frame old.
- Depth: standing things use their feet y; `DEPTH.top` is the highest game depth today. `DEPTH` is a private const of `GameScene.ts`; `Fx` gets its depth passed in, do the same. The HUD and panels are another scene (UIScene) and are always above GameScene.
- The evening tint is a full-screen `ember` rectangle in UIScene (alpha `fx.eveningTintAlpha` 0.14, shown whenever `phase === 'evening'`, indoors too).
- Particles in `fx.ts` are hand-rolled Images, not Phaser emitters. Do the same.
- `BACK_WALL` (22 wall pieces, one per shop column): `wall_lantern` at columns 3 and 11, `wallb_lantern` at column 19, `wall_window` at columns 8 and 12.
- `scripts/check-boundaries.mjs` rejects the bare word `window` anywhere in `src/data/**`, including as an object key. Call the window light a `shaft`.
- `src/save/save.test.ts` pins `APP_VERSION` to `'0.3.4'` in one test and uses `'0.2.0'` as a loadable version in four others. `src/data/data.test.ts` expects exactly 25 `PALETTE` keys.

## Deliverables

- `src/data/lighting.ts`: every number and colour token of this WP (`LIGHTING`). No light number lives in `src/render/**`.
- `src/render/lightPlan.ts`: pure, no Phaser. `planLights(state, enabled): LightPlan` with `LightPlan = { on: boolean; ambient: Token; lights: Light[]; shafts: Shaft[]; glows: Glow[] }`, all positions in world pixels. `Light = { x, y, radius, colour: Token, intensity, flicker: boolean }`, `Shaft = { x, y, colour: Token, intensity }`, `Glow = { x, y, radius, colour: Token, alpha }`. It may import from `src/core`, `src/data`, and `BACK_WALL`, `TILL_KEYS_AT` and `SPRITES` (for the counter's height) from the sprite modules, which are Phaser-free.
- `src/render/light.ts`: `lightAlpha(radius, px, py): number` (pure, exported for tests), the texture generation (done inside `createLightLayer` the first time it runs, so `BootScene.ts` does not change), and `createLightLayer(scene, topDepth)` returning `{ update(plan, timeMs): void; destroy(): void }`. Vitest imports this file under Node, where a runtime `import Phaser` throws: use `import type` for Phaser types and reach Phaser values through the `scene` argument, or keep `lightAlpha` in a Phaser-free file that `light.ts` re-exports.
- `src/render/ambient.ts`: motes, steam, embers, fireflies.
- A new query param `light` (see Switches).

## Behaviour and numbers

### The layer
- One `RenderTexture` of 480x270, origin (0,0), `setScrollFactor(0)`, depth `topDepth + 10`, blend mode MULTIPLY.
- Each render frame while `plan.on`, in this order: `clear()`; `beginDraw()`; `batchDraw` one opaque 480x270 Image tinted with the ambient token, blend NORMAL (an Image of Phaser's built-in white texture scaled to the view works); `batchDraw` one Image per light and per shaft with `setBlendMode(ADD)`, the light's colour token as tint and its intensity as alpha, placed as "Light textures" says at `world position - camera scroll` rounded to whole pixels; `endDraw()`; then set the WebGL renderer's blend mode back to NORMAL (`renderer.setBlendMode(Phaser.BlendModes.NORMAL)`). The `clear()` matters because `endDraw` blits with the last blend mode used. The reset matters because `endDraw` leaves the renderer on ADD, and the next frame's camera background would then be drawn additively: the dark surround of the room would turn blue. Keep a small pool of stamp Images that are never added to the display list.
- Outdoor lights must not trail the camera by more than 1 px while the player walks: read the scroll after the camera has moved for the frame, or position the stamps another way that gives the same result. Say how you did it.
- When `plan.on` is false the layer, the vignette, the glows and the ambient particles are invisible and cost nothing.
- Vignette: a generated 480x270 texture drawn with MULTIPLY right above the layer (depth `topDepth + 11`), same factor as `light()` in `art/style_target.py`: with `v = max(0, hypot(nx, ny) - 0.9)` where `nx`, `ny` run from -1 to 1 across the view, factor `1 - min(0.3, floor(v x 11 + t) / 5 x 0.4)`, `t` the dither threshold below. It spans the whole view, so it darkens the room's corners less than the target picture does; accepted. Camera shake moves the layer with the view, so a hit outdoors in the evening can show a 1 to 2 px unlit edge for a moment; accepted.
- Glows: Images with ADD blend at depth `topDepth + 12`. Ambient particles: depth `topDepth + 12`.
- Readable overlays move to depth `topDepth + 13`: the four reaction bubbles; the wait bubble together with its patience bar and the item icon shown inside it; station progress bars. The item Image is the same object that later shows the carried item: it sits at `topDepth + 13` only while it is inside the wait bubble, and at its usual depth while carried. Stock pips do **not** move: they stay sorted with their table. All of these must look the same as in v0.3.4.
- The hit and break particles of `fx.ts` stay where they are, under the light layer: they are lit like the world. Intended.

### Light textures (generated in `createLightLayer`, white with alpha)
- White is allowed for these mask textures; their colour comes from the tint, which is a palette token.
- A light texture for radius `r` is `2r` wide and `h = ceil(2r / 1.2)` tall. For the pixel `(px, py)` of that texture: `dx = px + 0.5 - r`, `dy = py + 0.5 - h / 2`, `d = hypot(dx, dy x 1.2)`. If `d >= r` the alpha is 0; else `f = 1 - d / r`, `f = f x f x (3 - 2 x f)`, `alpha = floor(f x 6 + t) / 6`, with `t = (BAYER[py & 3][px & 3] + 0.5) / 16` and `BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]`. That is `lightAlpha(r, px, py)`.
- One texture per radius, named `light_<r>`. Derive the set of radii from `LIGHTING`; do not type a second list in `light.ts`. A light at `(x, y)` is stamped with origin (0,0) at `(x - r, y - floor(h / 2))`, so the quad sits on whole pixels even when `h` is odd.
- `shaft`: 48 wide, 60 tall. A parallelogram whose top edge spans x 28..44 at y 0 and whose bottom edge spans x 0..32 at y 59 (light falling down and to the left). Alpha inside it: `floor(fade x 4 + t) / 4` with `fade = 1 - py / 66`. Stamped with its top-left at `(shaft.x - 36, shaft.y)`.
- `glow_6` and `glow_10`: `2r` x `2r`, round, radius `r`. With `d` measured from the texture centre: alpha 0 when `d >= r`, else `floor(((1 - d / r) ^ 2) x 5 + t) / 5`.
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
| each `wall_lantern` col | (col x 16 + 8, 30) | 102, `lightwarm`, 0.7 (86 as specced; widened in the build so the pools of lanterns 128 px apart join) | 40, `lightwarm`, 0.25 | yes |
| each `wallb_lantern` col | (col x 16 + 8, 30) | 60, `lightwarm`, 0.7 | 40, `lightwarm`, 0.25 | yes |
| till lamp | the centre of the till keys: the counter sprite's drawn top-left plus `TILL_KEYS_AT` plus (5, 2). With today's counter that is (56, 124) | 40, `lightwarm`, 0.45 | none | yes |
| door | (120, 182) | 52, `lightmoon`, 0.6 | 96, `lightsun`, 0.5 (60 as specced; widened to keep the day shop bright) | no |
| each cauldron that exists, idle | (tile x 16 + 8, tile y 16 + 14) | 40, `lightfire`, 0.4 | same | yes |
| each cauldron with a job running | same | 78, `lightfire`, 0.8, plus a second light 10 px higher: 20, `lightglow`, 0.5 | same | yes |
| each table holding glowdraught (`count > 0`) | (tile x 16 + 8, tile y 16 - 2) | 20, `lightglow`, 0.5 | 20, `lightglow`, 0.3 | no |

Cauldron tiles: (18,3), and (20,3) once the second cauldron is owned. Table tiles are the shelf tiles of `specs/content.md`. Read both from the core or data tables; do not retype them. The till's lit keys are the till lamp's visible source.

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
| till lamp, evening | 3 px above the light | `glow_6`, `lightwarm`, 0.5 |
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

### Palette
Add exactly these eight tokens to `src/data/palette.ts`, hex as in `specs/design.md` "Palette v2": `lightwarm`, `lightfire`, `lightmoon`, `lightsun`, `lightglow`, `ambnight`, `ambdusk`, `ambshop`. In `src/data/data.test.ts` the key count becomes 33; the "25 rows in design.md" line stays (the v2 table has another shape and is not matched by that pattern). Add one check: every `PALETTE` key beyond the original 25 appears in the Palette v2 table of `specs/design.md` as `` `name` #hex `` with the same hex.

### Saves
v0.4.0 must load a v0.3.x save: M3 changes no state. In `src/save/save.ts` a save loads when its major equals the game's major and its minor is at least 3 and not above the game's minor; `fillDefaults` runs as today. Update the comment that states the rule. In `save.test.ts`: replace the `expect(APP_VERSION).toBe('0.3.4')` pin with a check that does not name a version (`toMatch(/^\d+\.\d+\.\d+$/)`), because four more releases follow in this milestone and their workers may not touch this file; and re-version the four tests that save and load as `'0.2.0'` to a version the new rule accepts, keeping what each one tests.

### Release
`package.json` and `package-lock.json` version 0.4.0. `CHANGELOG.md`: one entry, plain words (lit shop, glows, steam and motes, `?light=0`).

## Acceptance tests

- [ ] `npm run verify` -> green; no existing test removed.
- [ ] `lightPlan.test.ts`: world by day -> `on: false`; shop in the evening -> `ambient: 'ambnight'`, exactly 3 lantern lights at shop-local x 56, 184, 312, one door light, one till lamp, 2 shafts; shop by day -> `ambient: 'ambshop'`, no till lamp; an idle cauldron -> one light of radius 40; a running job -> radius 78 plus the brew light and two glows; a table holding glowdraught adds one light and one glow, a table holding tonic adds none; `enabled: false` -> `on: false` in every area and phase; world in the evening with 2 standing glowcaps -> 2 node lights.
- [ ] `light.test.ts`, for `r = 40` (texture 80x67): `lightAlpha(40, 40, 33)` is 1; the four corner pixels are 0; over the full texture it takes at most 7 distinct values; `lightAlpha(40, 40, 53)` (20 px below the centre) is lower than `lightAlpha(40, 60, 33)` (20 px to the right), which shows the 1.2 squash.
- [ ] Save tests: a file written as 0.3.4 loads under 0.4.0; one written as 0.2.1 returns null; one written as 0.5.0 returns null under 0.4.0.
- [ ] `npm run shot -- shop-evening` and `npm run shot -- shop-evening --param light=0`, with these `snap` values in `measures`. A = (240, 71, 16, 16), the floor at tile (11,2) under a lantern. B = (272, 183, 16, 16), the floor at tile (13,9). C = (162, 65, 8, 8), a patch of back wall between two lanterns where their pools overlap. D = (0, 200, 8, 8), the dark surround outside the room. Luminance = 0.299 r + 0.587 g + 0.114 b. Lit: lum(A) >= 1.5 x lum(B). Unlit: lum(A) and lum(B) differ by at most 15%. lum(B) lit <= 0.75 x lum(B) unlit. lum(A) lit >= 0.85 x lum(A) unlit. lum(C) in lit `shop-evening` >= 0.70 x lum(C) in `shop-day --param light=0` (the evening unlit picture carries the ember tint, so C uses the untinted day picture as its baseline; take all three shots): this one fails when overlapping stamps erase each other instead of adding up. lum(D) lit < lum(D) unlit: this one fails when the blend mode is not reset after `endDraw`. If a customer covers A or B in your staged scene, move the measured tile along the same row and say so.
- [ ] `npm run shot -- world-day` with and without `--param light=0`: `snap(0, 0, 480, 270)` equal within 1 per channel (both taken after the toast is gone, as WP12's scenarios do).
- [ ] `npm run shot -- world-evening` with and without `--param light=0`: the lit whole-frame luminance is below 0.9 x the unlit one.
- [ ] `npm run shot -- all` -> every scenario ok, `consoleErrors` empty, `leftover headless processes: 0`.
- [ ] Look loop, at least two rounds: open `art/shots/shop-evening.png` next to `art/out/shop_lit.png`. Report in words what matches and what does not (pool size and warmth, how dark the corners are, whether bubbles and bars are still readable, whether the back room reads, whether pools join smoothly where they overlap). Fix what is fixable inside this WP's numbers and say which numbers you changed and why.
- [ ] Browser (brain, after merge): in the visible pane, `shop-evening` staged by hand, `__game.fps()` at least 55 after 5 s; `?light=0` looks like v0.3.4; a v0.3.4 save still loads.

## Allowed deferrals

None.

## Out of scope

New sprites or any change to existing sprite pixels (WP14 on). Light blocked by walls. Normal maps, Phaser's Light2D pipeline, bloom or blur post effects. A lights toggle in the pause menu. Day-to-evening colour transitions outdoors. Any change in `src/core/**`.

## As built (2026-12-31)

Numbers tuned in the look loop; `src/data/lighting.ts` is the truth: front lantern radius 102, day door radius 96, mote alpha 0.9, steam alpha 0.7 at 16 px/s. The item inside a wait bubble sits at `topDepth + 14` (at equal depth Phaser keeps the old draw order). The light plan is rebuilt at once on a change of area, phase or game, otherwise every 120 ms. Stamping runs in the WebGL renderer's `render` event, after the camera has moved.
