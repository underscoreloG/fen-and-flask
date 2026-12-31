# WP12 - Look loop: a screenshot harness in the repo

Goal: `npm run shot -- <scenario>` serves the built game, drives a headless browser, stages a named scene, and writes a PNG plus measurements, so M3 workers and the brain can look at what a change did. No release: tooling only.
Read first: SPEC.md (sections 5, 6, 7), `src/debug/debug.ts`, `src/main.ts`, `specs/STATUS.md` (the "headless Edge" notes under Open).
Depends on: main at v0.3.4. You can rely on `window.__game` (`state`, `step`, `cmd`, `give`, `setPhase`, `bot`, `frames`, `version`) and on the query params of SPEC section 5.
Owns: `scripts/shot.mjs`, `scripts/shot/**`, `art/shots/.gitkeep`, the `shot` entry in `package.json` scripts, two `.gitignore` lines (`art/shots/*` and `!art/shots/.gitkeep`), a "Screenshots" section in `README.md`. Edits allowed: `src/debug/debug.ts`, `src/main.ts` (the four debug members below). Anything else needs a CCR.

## Why this exists

M3 is an art milestone. A worker that cannot see its output draws blind, and until now only the brain could run a browser. The brain's earlier harness lived in a temp folder and is gone; this WP puts one in the repo with the lessons already paid for.

## Deliverables

- `scripts/shot.mjs`: the CLI. `npm run shot -- <scenario|all> [--out <png>] [--no-build] [--allow-canvas] [--param key=value]...`. Each `--param` is added to the page's query string (later WPs use `--param light=0` and `--param art=0`); with any `--param`, the default output file name gets a suffix, e.g. `shop-evening.light-0.png`.
- `scripts/shot/cdp.mjs`: a minimal DevTools-protocol client on Node 24 globals (`fetch`, `WebSocket`). No npm dependency.
- `scripts/shot/browser.mjs`: find and launch the browser, and always clean it up.
- `scripts/shot/serve.mjs`: a static file server for `dist/` on an OS-chosen free port (`node:http`), bound to `127.0.0.1`.
- `scripts/shot/scenarios/<name>.mjs`: one file per scenario, each `export const scenario = { name, params, run(page) }`. `run` returns `{ staged, measures }`: `staged` holds the state it asserted, `measures` any numbers it took (empty in this WP except where the tests below ask). Both are copied into the report.
- Debug members on `window.__game` (debug surface only, same activation rule as today):
  - `renderer: 'webgl' | 'canvas'`
  - `fps(): number` (Phaser `game.loop.actualFps`, rounded to one decimal)
  - `ready(): boolean`: true once the title scene or the game scene has rendered at least one frame. `window.__game` itself exists earlier, right after the game object is created and before BootScene has finished, so its existence does not mean there is a picture.
  - `snap(x, y, w, h): Promise<{ r: number; g: number; b: number }>`: mean colour, 0-255 each, of a canvas region given in internal pixels (480x270 space). Use Phaser's `renderer.snapshotArea` (it exists on both renderers), never `toDataURL` on the WebGL canvas. Phaser keeps one pending snapshot at a time, so calls must be served one after another: queue them inside `snap`.

## Behaviour

Run order of the CLI:
1. Sweep leftovers of earlier runs (see Cleanup).
2. Unless `--no-build`: run `vite build --base=./` into `dist/` (same build as `npm run build`).
3. Start the static server on port 0 (the OS picks).
4. Launch the browser headless, connect, run the scenario(s), write files.
5. In a `finally`: close the browser, stop the server, delete the temp profile, count leftovers, print the summary.

Browser:
- Windows: Chrome first (`C:\Program Files\Google\Chrome\Application\chrome.exe`; changed 2026-12-31, because headless Edge pages fill the user's Alt+Tab list), then `msedge.exe` under `C:\Program Files (x86)\Microsoft\Edge\Application\` or `C:\Program Files\Microsoft\Edge\Application\`. Other platforms: the usual Chrome or Chromium paths. `SHOT_BROWSER` (an absolute path) overrides. If none is found, exit 2 with a message that names `SHOT_BROWSER`.
- Flags: `--headless=new --remote-debugging-port=<port> --user-data-dir=<dir> --window-size=960,540 --hide-scrollbars --mute-audio --no-first-run --no-default-browser-check --disable-extensions about:blank`, plus whatever is needed for WebGL in headless (try `--enable-unsafe-swiftshader`, then `--use-angle=swiftshader`; keep the smallest set that makes `__game.renderer` report `webgl`, and say in your report which set you kept).
- Viewport: before navigating, send `Emulation.setDeviceMetricsOverride` with width 960, height 540, device scale factor 1. `--window-size` sets the outer window only, and the game picks a fractional zoom when the inner size is not a whole multiple of 480x270.
- `<port>`: ask the OS for a free port (listen on 0, read it, close), then check that nothing answers `http://127.0.0.1:<port>/json/version` before launching. If something answers, pick another. Never attach to a browser this run did not start.
- `<dir>`: an **absolute** path `<os.tmpdir()>/fenflask-shot-<this node process's pid>-<random>`, fresh per run. A relative path makes Edge pop a visible "cannot read or write its data directory" dialog on the user's desktop.

Cleanup (the part that has gone wrong before; treat it as the core of this WP):
- "This run's browser processes" means: processes whose executable is a known browser's exe name (`chrome.exe` or `msedge.exe` on Windows, so that a sweep also finds what an earlier run left with the other browser) **and** whose command line contains this run's `<dir>` path. Match on both. The exe-name filter keeps the query tool itself out of the result (a PowerShell or `wmic` query carries your search text in its own command line); the profile path keeps the user's own Edge windows out. Never match on the exe name alone, and do not rely on the port flag: child processes may not carry it.
- At the end of a run, in this order: CDP `Browser.close`; wait up to 5 s for the launched process to exit; kill whatever still matches (the launcher process exits early, so killing its pid is not enough; on Windows list processes through `Get-CimInstance Win32_Process`); delete `<dir>`, retrying a few times because Windows releases file locks late; count what still matches and print `leftover headless processes: N`. N other than 0 makes the exit code 3.
- At the start of every run, sweep: for each folder `fenflask-shot-<pid>-*` in `os.tmpdir()` whose `<pid>` is no longer a running process, kill the browser processes whose command line contains that folder and delete it. This is what cleans up after a run whose node process was killed from outside (a tool timeout), where no `finally` runs. Leave folders whose owner pid is alive: another run may be in progress.
- Every CDP call has a 15 s timeout; each scenario has a 45 s timeout. A timeout still goes through the cleanup.

Page object given to scenarios:
- `goto(params)`: navigate to the served `index.html` with the query string (always including `debug=1` and `nosave=1`, plus any `--param`), then wait until `window.__game` exists and `__game.ready()` is true (timeout 15 s).
- `ev(js)`: `Runtime.evaluate` with `awaitPromise` and `returnByValue`; throws with the page's exception text.
- `key(name, holdMs = 60)`: a real key press through `Input.dispatchKeyEvent` (`keyDown`, wait, `keyUp`) with `key`, `code` and `windowsVirtualKeyCode` set. Names needed: `ArrowUp`, `ArrowDown`, `ArrowLeft`, `ArrowRight`, `c`, `x`, `v`, `m`, `Enter`, `Escape`, `F2`.
- `sleep(ms)`, `step(n, frame)` (calls `__game.step`), `frames(n)` (calls `__game.frames`).
- `shot(file)`: `Page.captureScreenshot` as PNG, clipped to the canvas element's bounding box. The canvas must be 960x540 (zoom 2); fail otherwise.
- `snap(x, y, w, h)`: calls `__game.snap`.
- `consoleErrors()`: console messages of level `error` and uncaught exceptions collected since `goto` (`Runtime.consoleAPICalled`, `Runtime.exceptionThrown`).

Staging rule for scenarios: reach the scene through `__game.cmd`, `__game.give`, `__game.setPhase` and `__game.step` wherever the core accepts it; where the core refuses (a command that needs the player to stand somewhere, a customer that takes minutes to arrive), move the player with held-direction steps or, as a last resort, write `__game.state` from the page. Writing state directly is allowed in scenario files only. Each scenario asserts the staged state before the screenshot and fails with the mismatch, so a picture is never taken of the wrong scene.

Toasts: a morning or order toast stays on screen for about 3.3 s and would make two runs of one scenario differ. Every scenario waits until no toast is showing (4 s of real time after staging is enough) before `shot` and before any `snap`.

Scenarios (all with `seed=7`, and `skipTitle=1` except `title`):

| Name | Scene | Staged-state assertions |
|---|---|---|
| `title` | title screen | `__game.version` is a string |
| `world-day` | outdoors at the start of day 1 | `player.area == 'world'`, `phase == 'day'` |
| `world-evening` | outdoors, evening | `player.area == 'world'`, `phase == 'evening'` |
| `shop-day` | inside the shop by day, tables 1-4 stocked with tonic, salve, glowdraught, mint | `player.area == 'shop'`, `phase == 'day'`, 4 tables with `count > 0` |
| `shop-evening` | inside, shop open, tables 1-4 stocked, player at tile (3,9) facing up, a brew running | `player.area == 'shop'`, `phase == 'evening'`, shop open, at least 2 customers present, 4 tables stocked, one cauldron job running |
| `panel-catalog` | the catalog panel open at the stand | `player.area == 'shop'`; the panel is opened with real `key()` presses |

Indoor tile (tx, ty) is at x = (tx + 0.5) x 16, y = (24 + ty + 0.5) x 16 in world pixels. From the hut door, walk in by holding up; the stand's interact tile is (12,9). At most 2 customers are indoors at once (`maxIndoors`), so "at least 2" means the cap is reached.

Output:
- `art/shots/<scenario>[.<param suffix>].png` (or `--out`), 960x540.
- `art/shots/report.json`: a map keyed by `<scenario>` or `<scenario>?<params>`. A run **merges** its entries into the existing file (so a lit run and a `--param light=0` run sit side by side); it never drops other keys. Each entry: `{ name, params, ok, version, renderer, fps, staged, measures, consoleErrors, ms }`. A top-level `run` key holds `{ browser, flags, leftover }` of the latest run.
- `art/shots/` is git-ignored except `.gitkeep`. Pictures worth keeping are copied to `art/ref/` by the brain.
- Console: one line per scenario (`ok shop-evening 960x540 webgl 1.8s`), then `leftover headless processes: 0`.
- A scenario fails when `renderer` is `canvas` unless `--allow-canvas` is given (the M3 light pass needs WebGL), when `consoleErrors` is not empty, or when a staged assertion fails. The browser's "AudioContext was not allowed to start" message is a warning, not an error, and is ignored.
- Exit codes: 0 all ok; 1 a scenario failed or the name is unknown (then print the scenario names); 2 no browser found; 3 leftovers.

`all` runs the six scenarios in one browser and can take a few minutes: run it in the background or with a long timeout, never under a 2-minute tool timeout.

`shot` is not part of `npm run verify` and not run in CI.

## Acceptance tests

- [ ] `npm run verify` -> green, test count not lower than 295.
- [ ] `npm run shot -- shop-evening` -> exit 0; `art/shots/shop-evening.png` exists and is 960x540; its report entry has `renderer: "webgl"`, `version: "0.3.4"`, `staged.customers >= 2`, `staged.tablesStocked == 4`, `consoleErrors: []`; last line `leftover headless processes: 0`.
- [ ] `npm run shot -- all` -> exit 0, 6 PNG files, every `ok: true`.
- [ ] `npm run shot -- all --no-build` twice in a row -> both exit 0 (no stale port or profile).
- [ ] `npm run shot -- shop-evening --no-build --param light=0` -> writes `shop-evening.light-0.png`, and `report.json` then holds both `shop-evening` and `shop-evening?light=0`.
- [ ] `npm run shot -- nosuch` -> exit 1 and the list of scenario names.
- [ ] Abort test 1: throw inside a scenario on purpose -> exit 1, no process matches the run's profile path, the profile folder is gone.
- [ ] Abort test 2: start a run and kill its node process from outside while the browser is up. Then start a normal run: its sweep removes the orphaned browser and folder, and the run ends with `leftover headless processes: 0`. State how you checked both (the commands and their output).
- [ ] In `shop-evening`, `measures` holds `snap(0, 0, 480, 270)` and `snap(0, 200, 8, 8)` (the dark surround left of the room): three numbers between 0 and 255 each, and the surround patch is darker than the whole frame.
- [ ] You opened at least `shop-evening.png` and `world-day.png` with your image reader and the picture shows the staged scene. Say what you saw.

## Allowed deferrals

macOS and Linux browser paths may be untested (say so). No unit tests are required for `scripts/shot/**`: the runs above are the tests.

## Out of scope

Pixel-diffing against reference images, video capture, running in CI, a watch mode, any change to game visuals or rules, new npm dependencies, Playwright or Puppeteer.
