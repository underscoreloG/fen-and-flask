# Fen & Flask - SPEC

Working title: **Fen & Flask**. A cozy top-down pixel game in the browser. You run a potion stall at the edge of a marsh: by day you gather herbs and whack bog creatures, you grind and brew at your stations, in the evening you open the stall and set your own prices for passing travellers, then you sleep, things regrow, and you buy the next plot of marsh.

IP note: the genre feel comes from shopkeeping, crafting and farming games, but every name, sprite, sound, layout and number here is original. Never copy names, art, audio or level layouts from an existing game.

This file is the entry point for every agent. Read it fully, then `specs/design.md` and `specs/content.md`, then your own `specs/wp/WPxx-*.md`.

## 1. Pillars

1. **Every action pays off within seconds**: a hit, a pop, a pickup, a number.
2. **One loop, four beats**: gather -> brew -> sell -> expand. A feature that does not feed this loop is out.
3. **Cozy, never punishing**: no energy bar, no fail state, no loss of items or coins.

Audience: the user (adult, desktop). In-game text: English, short.

## 2. Scope

### M1 vertical slice (build this)
> **v0.2.0 override:** the outdoor stall, the outdoor mortar and cauldron, and sleeping at the hut door are replaced by the shop interior. `specs/wp/WP06-shop-interior.md` is the truth for the shop, shelves, prices per item, checkout with patience, the back room and the bed; where this file disagrees with it, WP06 wins.

- One home plot, one buyable east plot (150 coins).
- Gathering: 5 node types hit with one swing button; drops fly to the player; unlimited inventory.
- Light combat: 1 creature (mudlet), 5 hearts, fainting skips to next morning with nothing lost.
- Garden: 4 soil beds; plant 1 ingredient, harvest more after sleeping.
- Stations: mortar (grind) and cauldron (brew), 3 grind recipes, 4 potions.
- Day clock: 240 s day, then open-ended evening; sleep when you choose.
- Stall: evening only; you set a price per potion, travellers react (delighted, happy, grumbling, refuses); demand shifts.
- Notebook: recipes and price history.
- Save to localStorage every morning; title screen with Continue / New game.
- Keyboard and gamepad.
- About 14 real CC0 sounds.
- M1 goal: sell your first Ember Elixir. A banner says so; play continues.

**Fun gate** (the user answers after M1): "After reaching the Ember Elixir goal (about 20 minutes), do you want to keep playing another day?"

### M2 shop progression (build this next; approved direction 2026-11-13)

The user picked "Shop progression" after playing v0.2.1: things to spend coins on and reasons to come back tomorrow. No new land in this milestone.
- WP07 (v0.3.0): a catalog in the shop, delivery next morning; upgrades for the shop floor (tables 5 and 6, deep tables, signboard, lantern sign: up to 17 customers an evening), the workshop (stone mortar, second cauldron) and gathering (copper sickle, two garden beds).
- WP08 (v0.3.1): incremental automation through three helper toads ordered from the catalog (till, garden, basket), two of them with a second tier.
- WP09 (v0.3.2): four customer types and a daily order; the milestone goal is owning the whole catalog.

**Fun gate for M2**: "Do the catalog, the helpers and the orders make you want to keep playing until the shop is complete?"

### M3 lantern light: the art milestone (build this next; look approved 2026-12-29)

The user asked for "nice graphisms, 2d/pixel art kinda style" and approved the look in `art/out/shop_lit.png` (sheet: `art/out/compare.png`). That picture is the target every M3 job is judged against. The look and its rules are in `specs/design.md`, section "Look v2".

M3 changes how the game looks and nothing else: no rule, number, layout, collision box, key or save field changes. Releases:
- WP12 (no release): `npm run shot`, a screenshot harness in the repo, so workers can see their output.
- WP13 (v0.4.0): light and atmosphere passes on the current sprites: a multiply light layer, additive glows, ambient particles, a vignette.
- WP14 (v0.4.1): the art pipeline (Pillow scripts in `art/`, PNG frames in `public/art/`, loaded over the code-drawn sprites by name) and the shop interior.
- WP15 (v0.4.2): characters: player, customers, mudlet, toads, bubbles.
- WP16 (v0.4.3): the outdoor marsh: ground, water, nodes, garden, hut.
- WP17 (v0.4.4): icons, HUD, panels, title screen.

Tool choice (settled 2026-12-29): Pillow. A test drew one sprite with pixel-mcp and with Pillow and the files were byte-identical; Pillow builds whole sheets from one script. Python and Pillow are needed only to rebuild art; `npm run verify`, the build and CI never run Python, because the built PNG files are committed.

Two switches stay for good: `?light=0` (no light pass) and `?art=0` (code-drawn sprites only).

**Look gates** (the user answers): after WP13 "Does the lit shop in the real game match the target, and does it run smoothly on your PC?"; after WP15 "Are the characters good enough, or do they need another round?"; after WP17 "Is this the look you wanted?".

Fallback decided in advance (changed 2026-12-31: the user wants few third-party tools and none they pay for): if the WP15 gate says no, characters get another code-drawn round as a steered job, with the user's remarks quoted and the people rules of `specs/design.md` (rounded, bending bodies and faces, never boxes). No image generator. Nothing else in M3 depends on that round.

### Later (one line each, do not build)
- M4 candidates: more plots and biomes with new ingredients and potions, more creatures, an unlock tree earned by doing, a late-game coin sink.
- Sound: a warm indoor ambience instead of the marsh frogs inside the shop (user, 2026-11-13, "not now"); music.
- M5: touch controls, save export/import.

### Out of scope (do not build)
Energy or stamina, seasons, weather, NPC dialogue or relationships, quests, dungeons, bosses, thieves, decoration, multiplayer, cloud saves, inventory limits, selling raw ingredients, watering.

## 3. Stack

Verified on npm 2026-11-12. No `^`, no dependency outside this table without a CCR.

| Package | Version | Role |
|---|---|---|
| phaser | 3.90.0 | rendering, scenes, input devices, audio playback |
| typescript | 7.0.2 | language (strict) |
| vite | 8.3.8 | dev server and build |
| vitest | 5.1.0 | unit and headless tests |
| @types/node | 24.19.2 | types for scripts and for tests that read files |

Art tooling, outside npm and outside the build (M3): Python 3.12 with `pillow==13.0.0` in a git-ignored `art/.venv`. Only `npm run art` uses it (`ART_PYTHON` may point it at another interpreter that has the package). Each worktree needs its own venv or that variable.

Decisions and why:
- Browser, not Godot: playable from anywhere by URL, and the brain can run and assert the game in the browser pane.
- Phaser 3.90.0, not 4.x: same pin as the sibling project `../moonlighter-like` (known to work on this PC with these tool versions); nothing here needs the v4 renderer. Mirror that project's `package.json` scripts and `tsconfig.json` where they apply.
- Node 24. Dev server port **5345** (`--strictPort`).

## 4. Architecture

```
src/
  main.ts              Phaser config, window-filling scaling, scene list
  core/                pure deterministic sim: no Phaser, no DOM
    state.ts           GameState + createInitialState(seed)
    step.ts            step(state, frame): advances one tick, returns GameEvent[]
    rng.ts             mulberry32, its state lives in GameState
    events.ts          GameEvent union
    commands.ts        Command union (UI -> core)
    world.ts           plots, tiles, collision, structures
    player.ts nodes.ts creatures.ts pickups.ts
    clock.ts           day, evening, sleep, morning reset
    garden.ts          soil beds
    stations.ts        mortar and cauldron jobs
    stall.ts           prices, customers, demand
    bot.ts             autoplay policy: state -> frame
  data/
    content.ts         items, nodes, creatures, recipes, plot layouts
    tuning.ts          every tunable number
    palette.ts         color bible tokens
  input/input.ts       pure: buildFrame, buildUiIntents, latches, clearLatches(latch)
  input/devices.ts     DOM keyboard (event.key) and gamepad readers
  input/session.ts     Session { state, latch, uiLatch, intents, acc, options, botOn }, pump(): the 60 Hz loop; pause the sim here
  render/
    sprites/           pixel-array sprite sources + texture generator
    font.ts            code-defined bitmap font
    scenes/            BootScene, TitleScene, GameScene (world), UIScene (HUD + panels)
    ui/                hud, stationPanel, gardenPicker, stallPanel, notebook, confirm
    fx.ts              juice driven by GameEvents
  audio/audio.ts       GameEvent -> sound
  save/save.ts         localStorage
  debug/debug.ts       window.__game, query params
scripts/check-boundaries.mjs
scripts/shot.mjs, scripts/shot/   screenshot harness (WP12)
art/                   art sources (Python), references, previews (M3)
public/art/            built PNG frames, committed (WP14 on)
```

M3 additions under `src/`: `data/lighting.ts` (light numbers), `render/lightPlan.ts` (pure: state -> lights), `render/light.ts` (the light layer), `render/ambient.ts` (motes, steam, fireflies), `render/sprites/art.ts` (PNG frames over code sprites), `render/shelfIcons.ts` (pure: how many icons a table shows and where).

Per frame: `input` builds a `Frame { moveX, moveY, swing, interact, commands[] }` -> an accumulator calls `step(state, frame)` at a fixed **60 Hz** (max 5 steps per render frame) -> `render` draws from `state` and plays fx and audio from the returned events. While a UI panel is open the sim is paused (no `step` calls), except while the stall is open for business, which is a core mode of its own.

Input delivery rules (a render frame runs 0 to 5 ticks, so nothing may be lost or doubled):
- Edge presses (`swing`, `interact`) and `commands` are latched by the input layer until a tick consumes them, and they are applied on that one tick only.
- A command issued by a panel while the sim is paused is queued and delivered on the first tick after the panel closes. Confirm and Start close their panel. Open closes the stall's setup view; the stall's open view is shown on `stallOpened` and does not set the pause switch. The stall setup sends its `SetPrice` list in the same frame as `OpenStall`. While the stall is open the sim runs, so `SetPrice` and `CloseStall` are delivered live.
- While a panel is open, and on the render frame in which one opens or closes, keys feed only the UI intents: the input layer clears any latched `swing` / `interact` at those moments (it exports `clearLatches(latch)` for this; call as `session.latch = clearLatches(session.latch)`), so the C that confirmed a panel never reaches the sim as an interact, and the C that opened a panel is not also read as its confirm.
- Panels do not read `Frame`: they read the UI intents (up, down, left, right with accelerating repeat, confirm, back, notebook, pause, mute) that `src/input` also exports.

Hard boundary rules, checked by `scripts/check-boundaries.mjs`:
1. `src/core/**` and `src/data/**` import nothing from `phaser`, `render`, `input`, `audio`, `save`, `debug`, and never use `window`, `document`, `Math.random`, `Date` or `performance`.
2. Nothing outside `src/core/**` mutates `GameState`. UI changes state only through `Command`s in a frame.
3. No tunable number literal in `src/core/**` or `src/render/**`: numbers come from `data/tuning.ts`, `data/content.ts` or, for the M3 light pass, `data/lighting.ts`.
4. No color literal outside `data/palette.ts`.

Rule 1 is checked by script (imports and forbidden globals). Rules 2-4 are checked in review.

## 5. Conventions

- Units: pixels and seconds. x right, y down. Tile = 16 px. Plot-local tile coordinates start at the plot's top-left.
- Time in core is counted in **integer ticks**, never in accumulated float seconds: every duration from the data tables is converted once with `ticks = round(seconds x 60)` and timers count ticks. A cooldown of N ticks allows the next action N ticks after the previous one.
- Sizes: 1 KB = 1000 bytes, 1 MB = 1000 KB.
- Internal resolution 480x270, scaled to fill the window while keeping 16:9, centered, `pixelArt: true`, `roundPixels: true`. A whole-number zoom is used when it covers at least 92% of the fitted size; otherwise the zoom is fractional (the user asked for the game to fill the screen, 2026-11-13).
- Named exports only. Comments say why, not what. Plain `-` only, never em or en dashes, in code, comments and docs.
- Tests live next to code as `*.test.ts`. Core logic is tested headless; never test through Phaser.
- Version comes from `package.json`, injected with Vite `define`, shown on the title and pause screens.

Debug surface (active in dev or with `?debug=1`): `window.__game = { state, step(n), cmd(command), give(itemId, n), setPhase(p), bot(on), frames(n), version }` (`frames(n)` runs n render frames by hand, for hidden or throttled tabs). WP12 adds `renderer`, `fps()`, `ready()` and `snap(x, y, w, h)`.

| Query param | Effect |
|---|---|
| `?debug=1` | expose `window.__game` in a production build |
| `?seed=N` | fixed RNG seed for a new game |
| `?skipTitle=1` | start a new game at once, ignore any save |
| `?nosave=1` | never read or write localStorage |
| `?autoplay=1` | the bot plays |
| `?speed=N` | multiplies the ticks run per render frame by N (debug only, max 32; the 5-step cap scales with it) |
| `?light=0` | M3: no light pass (the old evening tint shows instead). Works without `?debug=1` |
| `?art=0` | M3: ignore `public/art/`, draw the code sprites. Works without `?debug=1` |

## 6. Work packages

Size M: waves of one, in order, so there is never a second writer. The Owns column lists the files a WP **creates**. A WP may also **edit** any existing file under `src/`, the `scripts` block of `package.json` and `README.md` as far as its feature needs (new sprites, a HUD element, a hook in `step.ts` or `main.ts`), without rewriting or re-styling earlier work. Any WP may also create new sprite source files under `src/render/sprites/` and `*.test.ts` files next to code it touches. It never edits `specs/**`, `SPEC.md`, dependency versions, or `public/audio/**`.

| WP | Name | Depends on | Owns | Model | Dispatch |
|---|---|---|---|---|---|
| WP00 | Foundation: scaffold, verify, core skeleton, world, player movement, sprite and font pipeline, input, debug | - | root config, `scripts/{check-boundaries,check-size}.mjs`, `src/main.ts`, `src/core/{state,step,rng,events,commands,world,player}.ts`, `src/data/**`, `src/input/**`, `src/render/sprites/**`, `src/render/font.ts`, `src/render/scenes/{BootScene,GameScene,UIScene}.ts`, `src/debug/**` | opus high | subagent |
| WP01 | Gathering and combat: nodes, swing, pickups, mudlets, hearts, faint, HUD, fx | WP00 | `src/core/{nodes,creatures,pickups}.ts`, `src/render/fx.ts`, `src/render/ui/hud.ts` | opus high | subagent |
| WP02 | Day cycle, sleep, garden, save, title screen | WP01 | `src/core/{clock,garden}.ts`, `src/save/**`, `src/render/ui/{gardenPicker,confirm}.ts`, TitleScene | opus high | subagent |
| WP03 | Stations, recipes, notebook | WP02 | `src/core/stations.ts`, `src/render/ui/{stationPanel,notebook}.ts` | opus high | subagent |
| WP04 | Stall, customers, demand, land purchase, east plot, M1 goal, bot and health test | WP03 | `src/core/{stall,bot}.ts`, `src/render/ui/{stallPanel,toast}.ts` | opus high | subagent |
| WP05 | Audio, pause and mute, changelog, GitHub Pages workflow | WP04; sounds already in `public/audio/` (read-only) | `src/audio/**`, `src/render/ui/pause.ts`, `scripts/write-version.mjs`, `.github/**`, `CHANGELOG.md`, `README.md` | opus high | subagent |
| WP06 | Shop interior (v0.2.0) | WP05 | see `specs/wp/WP06-shop-interior.md` | opus high | subagent |
| WP07 | Catalog and upgrades (v0.3.0) | WP06 | `src/core/catalog.ts`, `src/render/ui/catalogPanel.ts` | opus high | subagent |
| WP08 | Helpers: incremental automation (v0.3.1) | WP07 | `src/core/helpers.ts`, `src/render/sprites/toads.ts` | opus high | subagent |
| WP09 | Customer types and the daily order (v0.3.2) | WP08 | `src/core/orders.ts`, `src/render/ui/orderPanel.ts` | opus high | subagent |
| WP10 | Play feedback 1: stop a job, unhappy customers do not buy (v0.3.3) | WP09 | see `specs/wp/WP10-feedback-1.md` | opus high | subagent |
| WP11 | Play feedback 2: swap the sides of the counter (v0.3.4) | WP10 | see `specs/wp/WP11-counter-sides.md` | opus high | subagent |
| WP12 | Look loop: screenshot harness (no release) | WP11 | `scripts/shot.mjs`, `scripts/shot/**`, `art/shots/.gitkeep` | opus high | subagent |
| WP13 | Light and atmosphere (v0.4.0) | WP12 | `src/data/lighting.ts`, `src/render/{lightPlan,light,ambient}.ts` | opus high | subagent |
| WP14 | Art pipeline and the shop interior (v0.4.1) | WP13 | `art/{build.py,requirements.txt,README.md,palette.json}`, `art/lib/**`, `art/sprites/interior.py`, `scripts/{export-palette,art}.mjs`, `public/art/**`, `src/render/sprites/art.ts`, `src/render/shelfIcons.ts` | opus high | subagent |
| WP15 | Characters (v0.4.2) | WP14 | `art/sprites/characters.py` | opus high | subagent |
| WP16 | Outdoor marsh (v0.4.3) | WP15 | `art/sprites/outdoor.py` | opus high | subagent |
| WP17 | Icons, HUD, panels, title (v0.4.4) | WP16 | `art/sprites/ui.py`, `public/art/title_bg.png` | opus high | subagent |

M3 WPs may also edit `art/build.py` (to register their sprite module) and the files under `scripts/shot/scenarios/` (to add measurements), and they rebuild `public/art/**`.

## 7. Gates

Workers never start a dev server or run browser checks: the "Browser" lines in the WP files are run by the brain after the merge, and workers report them as "not run".

From WP12 on there is one exception: workers run `npm run shot` (headless, its own port, cleans up after itself) and open the PNG files it writes. Looking at your own output is part of the job in M3. The dev server on port 5345 and the browser pane stay the brain's.

After every WP the brain runs: `npm run verify` on `main`; the game in the browser pane with `?debug=1&skipTitle=1&nosave=1&seed=1`, no console errors, and the WP's state assertions through `window.__game`.

**M1 gate** (after WP05):
- `npm run verify` green.
- Headless bot run (Vitest, seed 1, 2 and 3): `state.day <= 4` when `plotBought` fires; `state.day <= 6` when `goalReached` fires; coins earned on evening 1 between 40 and 130.
- Browser pane: full manual pass of one day (gather, grind, brew, plant, sell, sleep) by state assertions, plus one screenshot per phase as proof.
- Gamepad: input module unit tests pass with a mocked standard-mapping pad.

## 8. Definition of done (every WP)

`npm run verify` green on the branch (`tsc --noEmit`, `check-boundaries`, `vitest run`, `vite build`); every acceptance test in the WP file passes with evidence; no file touched outside what section 6 allows; no new dependency; no TODO outside the WP's allowed deferrals; budgets respected.

## 9. Performance budgets

| Budget | Target | Checked by |
|---|---|---|
| Core tick cost | 1000 ticks of a busy state under 100 ms | Vitest |
| Frame rate | 60 fps at 1920x1080 on the user's PC | user at the fun gate |
| Build size | `dist` JS under 1.8 MB uncompressed | script in `verify` |
| Boot | title screen within 2 s on localhost | browser pane |
| Light pass (M3) | `__game.fps()` at least 55 in the lit shop, visible browser pane, after 5 s | brain at the WP13 gate, user at the look gate |
| Art files (M3) | everything under `public/art/` under 400 KB in total | Vitest |

## 10. Ship

- Repo `underscoreloG/fen-and-flask`, public, branch `main`. GitHub Pages from a GitHub Actions workflow (`vite build --base=/fen-and-flask/`).
- First push happens only after the M1 gate passes.
- Version shown in game; bump minor per feature batch, patch per fix; `CHANGELOG.md`; git tag `vX.Y.Z`. M1 ships as `v0.1.0`.
- Live check: the build writes `version.json`; fetch it from the Pages URL and compare.

## 11. Contract Change Request

```
CCR: <short title>
WP: WPxx
File: <path>
Change: <exact diff or new signature>
Why: <what fails without it>
Impact: <which WPs read this>
Workaround used meanwhile: <or "blocked">
```

## 12. Spec index

| File | Contents |
|---|---|
| `SPEC.md` | this file |
| `specs/design.md` | look, color bible, readability, screens, controls, sprite list, sounds |
| `specs/content.md` | every rule and number: world layout, items, nodes, creature, garden, stations, stall, economy |
| `specs/wp/WPxx-*.md` | one self-contained spec per work package |
| `specs/STATUS.md` | the brain's ledger (workers do not need it) |
| `art/out/shop_lit.png`, `art/out/compare.png`, `art/style_target.py` | the M3 look target and the script that drew it |
