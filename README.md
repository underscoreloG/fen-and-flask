# Fen & Flask

A cozy top-down pixel game in the browser: gather marsh herbs, brew potions in the back room of your shop, put them on the shelves at your own prices, ring up the evening's customers, fill the daily order pinned on the board, sleep, buy the next plot of marsh, and spend the rest on upgrades from the shop's catalog.

Controls: arrows move, X swing (or back in panels), C or Enter interact / confirm, V notebook, Esc pause, M mute. Gamepad: stick or d-pad, X swing, A confirm, B back, Y notebook, Start pause.

```bash
npm ci
npm run dev
```

Then open http://localhost:5345. `npm run verify` runs the type check, boundary check, tests and build.

## Art

The shop is drawn by Python scripts in `art/` and built into `public/art/` with `npm run art`; [art/README.md](art/README.md) has the setup. The built files are committed, so playing, building and testing need no Python. `?art=0` in the address shows the older code-drawn sprites, `?light=0` turns the light off.

## Screenshots

`npm run shot -- <scenario|all>` builds the game, stages a scene in a headless browser and writes `art/shots/<scenario>.png` (960x540) plus an entry in `art/shots/report.json`. Scenarios: `title`, `world-day`, `world-evening`, `shop-day`, `shop-evening`, `panel-catalog`, `shop-crowd`, `world-creatures` (one file each in `scripts/shot/scenarios/`).

- `--no-build` reuses `dist/`; `--out <png>` picks the file (one scenario only).
- `--param key=value` adds to the page's query string and to the file name (`shop-evening.light-0.png`); repeat it for more.
- `--allow-canvas` accepts a browser without WebGL.
- It uses Chrome, or else Edge (Windows) or Chromium or Edge (macOS, Linux); `SHOT_BROWSER` (an absolute path) overrides.

`all` takes about 30 seconds here; give it a timeout of several minutes. Exit codes: 0 ok, 1 a scenario failed, 2 no browser, 3 browser processes left behind. If a run is killed, the next one cleans up after it.

Sounds are CC0 recordings, credited in [public/audio/CREDITS.md](public/audio/CREDITS.md). Changes are in [CHANGELOG.md](CHANGELOG.md).
