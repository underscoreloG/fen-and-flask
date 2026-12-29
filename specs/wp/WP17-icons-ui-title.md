# WP17 - Icons, HUD, panels, title (v0.4.4)

Goal: the last code-drawn pieces match the look: item icons, HUD symbols, a drawn panel frame, and a title screen with a logo over a picture of the marsh at dusk.
Read first: SPEC.md (sections 2 "M3", 6, 7), `specs/design.md` ("Look v2", "Screens", "Font", "Clutter budget"), `art/README.md`, `art/lib/`, `art/sprites/{interior,outdoor}.py`, `src/render/sprites/icons.ts`, `src/render/ui/confirm.ts` (`panelBox`, `UI_DEPTH`, the row cursor), `src/render/ui/shelfPanel.ts`, `src/render/ui/toast.ts` and `src/render/ui/notebook.ts` (callers of `panelBox`; find any other with grep), `src/render/ui/hud.ts`, `src/render/scenes/TitleScene.ts`, `src/render/sprites/art.ts`.
Depends on: WP16 (the title picture reuses the outdoor art), WP14 (pipeline).
Owns (creates): `art/sprites/ui.py`, `public/art/title_bg.png`. Edits as far as this feature needs: `art/lib/**`, `art/build.py`, rebuilt `public/art/atlas.png` and `atlas.json`, `src/render/sprites/art.ts` and `art.test.ts` (load `title_bg`, allow the new names), `src/render/ui/confirm.ts` (`panelBox`), `src/render/scenes/TitleScene.ts`, `src/data/tuning.ts` (the logo's position, the panel frame's corner size 8 and minimum box size 16), `scripts/shot/scenarios/*.mjs`, `package.json` and `package-lock.json` (version 0.4.4), `CHANGELOG.md`. Anything else needs a CCR.

Setup: `art/.venv` is git-ignored, so a fresh worktree has none. Create it as `art/README.md` says (it installs `pillow==13.0.0` and nothing else), or set `ART_PYTHON` to an interpreter that already has that package.

## What to draw

Replacing code sprites, same names and sizes (19 frames):

| Group | Frames | Size |
|---|---|---|
| Item icons | `icon_{mint,glowcap,reed,bogwood,mudgel,emberroot,mintpaste,glowdust,emberpowder,tonic,salve,glowdraught,emberelixir}` (13) | 8x8 |
| HUD | `heart`, `heart_empty`, `coin`, `clock_dial` | 8x8 |
| Particles | `particle` 2x2, `particle_l` 3x3 | as listed |

New frames (the explicit list `art.test.ts` allows). With the 19 above they are this module's `EXPECTED`:

| Frame | Size | Used by |
|---|---|---|
| `panel_9` | 24x24 | `panelBox`: a nine-slice frame with 8 px corners |
| `title_logo` | at most 200x48 | TitleScene, in place of the scaled "FEN & FLASK" text |

New file: `public/art/title_bg.png`, 480x270, the TitleScene background, loaded under the key `title_bg` the way `shop_bg` is. Like `shop_bg` it is a whole-screen picture: not in `EXPECTED`, not counted in the printed frame count.

## Rules

- Icons: each must be told apart from every other at 1x, on the dark HUD bar and on a lit table (up to three of them sit 4 px apart on a table since WP14, overlapping). Raw plants look like plants, ground powders like a small heap in a dish, potions like bottles whose liquid colour names them (tonic mint, salve plumlight, glowdraught glow, ember elixir ember). An `outline` rim, one highlight pixel.
- `particle` and `particle_l` stay plain light squares: the game tints them.
- Panel frame:
  - `panel_9` keeps the `panel` token as its centre colour, so text contrast does not change. Its side rims are 1 px wide (the row cursor of list panels is drawn from `x0 + 1` to `x0 + w - 1` and must not cover the rim); top and bottom rims may be 2 px; lighter wood on the top and left, darker on the bottom and right, a 1 px stud in each corner.
  - `panelBox` draws the frame with a Phaser NineSlice inside the same rectangle, at the same depth, when all of these hold: the `panel_9` frame exists (test with the atlas texture's `has('panel_9')`; asking for a missing frame returns the whole atlas), the renderer is WebGL (NineSlice draws nothing on Canvas), and the box is at least 16 px wide and 16 px tall (NineSlice cannot be smaller than its corners; a one-line toast is 14 px tall). Otherwise it draws exactly what it draws today.
  - `panelBox` returns a Graphics today. Check what each caller does with the result and keep every caller working; change no file outside this WP's edit list (if a caller needs a change you cannot make, raise a CCR).
  - The HUD bar draws its own box in `hud.ts` and stays as it is.
  - Open every panel in a screenshot and check that no cursor, text or icon touches the rim. If a cursor reaches the top or bottom rim, make those rims 1 px too.
- Title:
  - `title_bg` is the hut on its plot at dusk with the lit window, reeds and water in front, and fireflies, composed from the WP16 frames and then lit with the study's light maths, baked into one picture (the title has no live light pass). Because it is lit, it is the one art file exempt from the palette check; every pixel is opaque.
  - The band y 140 to 200 must stay dark and calm across the whole width: the menu is centred at y 160 and the hint line at y 190, both in `bone`.
  - `title_logo` is hand-lettered pixel text "FEN & FLASK" with a small flask, in `bone` and `emberhot` with an `outline` rim, centred where the text title is today. It replaces the scaled text only when art is on and the frame exists.
  - The menu rows, the hint line and the version text keep their font, colours, positions and click areas. With `?art=0` the title looks as it does today.
- The font does not change.

## Previews for your own eyes (git-ignored, `art/out/preview/`)

- `ui_sheet.png`: every frame at 6x, labelled, each icon on both `panel` and a plank background.
- `title_mock.png`: `title_bg` with the logo and dummy menu text placed as in the game, at 2x.
- `panel_mock.png`: a 160x90 panel built from `panel_9`, at 4x.

## Acceptance tests

- [ ] `npm run verify` -> green.
- [ ] `npm run art` -> exit 0 and prints 130 frames (109 + 21); `npm run art -- --check` -> exit 0.
- [ ] `art.test.ts`: the 19 replaced frames match their code sprite's size; the new-name list is exactly `panel_9`, `title_logo`; `title_bg.png` is 480x270; `public/art/` is still under 400 000 bytes.
- [ ] A check in `art/build.py`: no two `icon_*` frames are pixel-identical, and each has at least 12 opaque pixels.
- [ ] `npm run shot -- title` -> ok; `npm run shot -- panel-catalog` -> ok; both with `--param art=0` -> ok and showing the old look. `consoleErrors` empty.
- [ ] In `title`, in `measures`: the luminance of `snap(40, 184, 120, 12)` (the picture left of the hint line) is at most 70, and lower than the luminance of a 12x12 `snap` on the hut's lit window (give its rectangle).
- [ ] Look loop, at least three rounds: open the three previews and the screenshots. Report which two icons are the easiest to confuse and what you did about it, and whether every line of title text is readable.
- [ ] Browser (brain, after merge): title with mouse and keyboard, every panel opened once (shelf, station, garden picker, catalog, order, notebook, pause, confirm), a toast, HUD in day and evening.

## Allowed deferrals

None.

## Out of scope

A new font, panel layout changes, new HUD elements, animated title, music or new sounds, a settings menu.
