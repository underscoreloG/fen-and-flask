# WP12 - Look loop: a screenshot harness in the repo

Goal: `npm run shot -- <scenario>` serves the built game, drives a headless browser, stages a named scene, and writes a PNG plus measurements, so M3 workers and the brain can look at what a change did. No release: tooling only.
Read first: SPEC.md (sections 5, 6, 7), `src/debug/debug.ts`, `src/main.ts`, `specs/STATUS.md` (the two "headless Edge" notes under Open).
Depends on: main at v0.3.4. You can rely on `window.__game` (`state`, `step`, `cmd`, `give`, `setPhase`, `bot`, `frames`, `version`) and on the query params of SPEC section 5.
Owns: `scripts/shot.mjs`, `scripts/shot/**`, `art/shots/.gitkeep`, the `shot` entry in `package.json` scripts, one `art/shots/` line in `.gitignore`, a "Screenshots" section in `README.md`. Edits allowed: `src/debug/debug.ts`, `src/main.ts` (three debug members below). Anything else needs a CCR.

## Why this exists

M3 is an art milestone. A worker that cannot see its output draws blind, and until now only the brain could run a browser. The brain's earlier harness lived in a temp folder and is gone; this WP puts one in the repo with the lessons already paid for.

## Deliverables

- `scripts/shot.mjs`: the CLI. `npm run shot -- <scenario|all> [--out <png>] [--no-build] [--allow-canvas] [--param key=value]...`. Each `--param` is added to the page's query string (later WPs use `--param light=0` and `--param art=0`); with any `--param`, the default output file name gets a suffix, e.g. `shop-evening.light-0.png`, and the report entry records the params.
- `scripts/shot/cdp.mjs`: a minimal DevTools-protocol client on Node 24 globals (`fetch`, `WebSocket`). No npm dependency.
- `scripts/shot/browser.mjs`: find and launch the browser, and always clean it up.
- `scripts/shot/serve.mjs`: a static file server for `dist/` on an OS-chosen free port (`node:http`).
- `scripts/shot/scenarios/<name>.mjs`: one file per scenario, each `export const scenario = { name, params, run(page) }`.
- Debug members on `window.__game` (debug surface only, same activation rule as today):
  - `renderer: 'webgl' | 'canvas'`
  - `fps(): number` (Phaser `game.loop.actualFps`, rounded to one decimal)
  - `snap(x, y, w, h): Promise<{ r: number; g: number; b: number }>`: mean colour, 0-255 each, of a canvas region given in internal pixels (480x270 space). Use Phaser's `renderer.snapshotArea`, never `toDataURL` on the WebGL canvas.

## Behaviour

Run order of the CLI:
1. Unless `--no-build`: run `vite build --base=./` into `dist/` (same build as `npm run build`, relative base so it works from any path).
2. Start the static server on port 0 (the OS picks) bound to `127.0.0.1`.
3. Launch the browser headless, connect, run the scenario(s), write files.
4. In a `finally`: close the browser, stop the server, delete the temp profile, count leftovers, print the summary.

Browser:
- Windows: `msedge.exe` under `C:\Program Files (x86)\Microsoft\Edge\Application\` or `C:\Program Files\Microsoft\Edge\Application\`. Other platforms: the usual Chrome or Chromium paths. `SHOT_BROWSER` (an absolute path) overrides. If none is found, exit 2 with a message that names `SHOT_BROWSER`.
- Flags: `--headless=new --remote-debugging-port=<port> --user-data-dir=<dir> --window-size=960,540 --hide-scrollbars --mute-audio --no-first-run --no-default-browser-check --disable-extensions about:blank`, plus whatever is needed for WebGL in headless (try `--enable-unsafe-swiftshader`, then `--use-angle=swiftshader`; keep the smallest set that makes `__game.renderer` report `webgl`, and say in the report which set you kept).
- `<port>`: ask the OS for a free port (listen on 0, read it, close), then check that nothing answers `http://127.0.0.1:<port>/json/version` before launching. If something answers, pick another; never attach to a browser this run did not start.
- `<dir>`: an **absolute** path to a fresh folder under `os.tmpdir()`, unique per run. A relative path makes Edge pop a visible "cannot read or write its data directory" dialog on the user's desktop.
- Cleanup, in this order: CDP `Browser.close`; wait up to 5 s for the process to exit; then kill every process whose command line contains both `--remote-debugging-port=<this run's port>` and `--headless` (on Windows through `Get-CimInstance Win32_Process`; the launcher process exits early, so killing its pid is not enough). Never match on the image name alone: the user's own Edge windows must not be touched. Then delete `<dir>`. Then count processes that still match and print `leftover headless processes: N`; N other than 0 makes the exit code 3.
- Every CDP call has a 15 s timeout; a whole run has a 120 s timeout per scenario. A timeout still goes through the cleanup.

Page object given to scenarios:
- `goto(params)`: navigate to the served `index.html` with the query string, wait until `window.__game` exists (timeout 15 s). `params` always include `debug=1` and `nosave=1`.
- `ev(js)`: `Runtime.evaluate` with `awaitPromise` and `returnByValue`; throws with the page's exception text.
- `key(name, holdMs = 60)`: a real key press through `Input.dispatchKeyEvent` (`keyDown`, wait, `keyUp`) with `key`, `code` and `windowsVirtualKeyCode` set. Names needed: `ArrowUp`, `ArrowDown`, `ArrowLeft`, `ArrowRight`, `c`, `x`, `v`, `m`, `Enter`, `Escape`, `F2`.
- `sleep(ms)`, `step(n, frame)` (calls `__game.step`), `frames(n)` (calls `__game.frames`).
- `shot(file)`: `Page.captureScreenshot` as PNG, clipped to the canvas element's bounding box. With the 960x540 window the canvas is 960x540 (zoom 2); assert that size and fail otherwise.
- `snap(x, y, w, h)`: calls `__game.snap`.
- `consoleErrors()`: console messages of level `error` collected since `goto` (subscribe to `Runtime.consoleAPICalled` and `Runtime.exceptionThrown`).

Staging rule for scenarios: reach the scene through `__game.cmd`, `__game.give`, `__game.setPhase` and `__game.step` wherever the core accepts it; where the core refuses (a command that needs the player to stand somewhere, a customer that takes minutes to arrive), move the player with held-direction steps or, as a last resort, write `__game.state` from the page. Writing state directly is allowed in scenario files only. Each scenario asserts the staged state before the screenshot and fails with the mismatch, so a picture is never taken of the wrong scene.

Scenarios (all with `seed=7`, and `skipTitle=1` except `title`):

| Name | Scene | Staged-state assertions |
|---|---|---|
| `title` | title screen | `__game.version` is a string |
| `world-day` | outdoors at the start of day 1 | `player.area == 'world'`, `phase == 'day'` |
| `world-evening` | outdoors, evening | `player.area == 'world'`, `phase == 'evening'` |
| `shop-day` | inside the shop by day, tables 1-4 stocked with tonic, salve, glowdraught, mint | `player.area == 'shop'`, `phase == 'day'`, 4 tables with `count > 0` |
| `shop-evening` | inside, shop open, tables 1-4 stocked, player at tile (3,9) facing up, a brew running | `player.area == 'shop'`, `phase == 'evening'`, shop open, at least 2 customers present, 4 tables stocked, one cauldron job running |
| `panel-catalog` | the catalog panel open at the stand | `player.area == 'shop'`; the panel is opened with real `key()` presses |

Indoor tile (tx, ty) is at x = (tx + 0.5) x 16, y = (24 + ty + 0.5) x 16 in world pixels. From the hut door, walk in by holding up; the stand's interact tile is (12,9).

Output:
- `art/shots/<scenario>.png` (or `--out`), 960x540.
- `art/shots/report.json`: per scenario `{ name, ok, version, renderer, fps, staged: {...}, consoleErrors: [...], ms }` plus `{ browser, flags, leftover }` for the run.
- `art/shots/` is git-ignored except `.gitkeep`. Pictures worth keeping are copied to `art/ref/` by the brain.
- Console: one line per scenario (`ok shop-evening 960x540 webgl 1.8s`), then `leftover headless processes: 0`.
- The harness fails a scenario when `renderer` is `canvas` unless `--allow-canvas` is given (the M3 light pass needs WebGL), and when `consoleErrors` is not empty. The browser's "AudioContext was not allowed to start" message is a warning, not an error, and is ignored.

`shot` is not part of `npm run verify` and not run in CI.

## Acceptance tests

- [ ] `npm run verify` -> green, test count not lower than 295.
- [ ] `npm run shot -- shop-evening` -> exit 0; `art/shots/shop-evening.png` exists and is 960x540; `report.json` has `renderer: "webgl"`, `version: "0.3.4"`, `staged.customers >= 2`, `staged.tablesStocked == 4`, `consoleErrors: []`; last line `leftover headless processes: 0`.
- [ ] `npm run shot -- all` -> exit 0, 6 PNG files, every `ok: true`.
- [ ] `npm run shot -- all --no-build` twice in a row -> both exit 0 (no stale port or profile).
- [ ] `npm run shot -- nosuch` -> exit 1 and the list of scenario names.
- [ ] After any run, including one you abort on purpose with a thrown error inside a scenario: no process matches this run's port, and the temp profile folder is gone. State how you checked.
- [ ] In `shop-evening`, `snap(0, 0, 480, 270)` returns three numbers between 0 and 255, and they differ from `snap(0, 0, 8, 8)` (the corner outside the room is darker than the room).
- [ ] You opened at least `shop-evening.png` and `world-day.png` with your image reader and the picture shows the staged scene. Say what you saw.

## Allowed deferrals

macOS and Linux browser paths may be untested (say so). No unit tests are required for `scripts/shot/**`: the runs above are the tests.

## Out of scope

Pixel-diffing against reference images, video capture, running in CI, a watch mode, any change to game visuals or rules, new npm dependencies, Playwright or Puppeteer.
