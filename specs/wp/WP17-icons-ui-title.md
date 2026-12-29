# WP17 - Icons, HUD, panels, title (v0.4.4)

Goal: the last code-drawn pieces match the look: item icons, HUD symbols, a drawn panel frame, and a title screen with a logo over a picture of the marsh at dusk.
Read first: SPEC.md (sections 2 "M3", 6, 7), `specs/design.md` ("Look v2", "Screens", "Font", "Clutter budget"), `art/README.md`, `art/lib/`, `art/sprites/{interior,outdoor}.py`, `src/render/sprites/icons.ts`, `src/render/ui/confirm.ts` (`panelBox`, `UI_DEPTH`), `src/render/ui/hud.ts`, `src/render/scenes/TitleScene.ts`, `src/render/sprites/art.ts`.
Depends on: WP16 (the title picture reuses the outdoor art), WP14 (pipeline).
Owns (creates): `art/sprites/ui.py`, `public/art/title_bg.png`. Edits as far as this feature needs: `art/build.py`, rebuilt `public/art/atlas.png` and `atlas.json`, `src/render/sprites/art.ts` and `art.test.ts` (load `title_bg`, allow the new names), `src/render/ui/confirm.ts` (`panelBox`), `src/render/scenes/TitleScene.ts`, `src/data/tuning.ts` (title layout numbers), `scripts/shot/scenarios/*.mjs`, `package.json` (version 0.4.4), `CHANGELOG.md`. Anything else needs a CCR.

## What to draw

Replacing code sprites, same names and sizes (19 frames):

| Group | Frames | Size |
|---|---|---|
| Item icons | `icon_{mint,glowcap,reed,bogwood,mudgel,emberroot,mintpaste,glowdust,emberpowder,tonic,salve,glowdraught,emberelixir}` (13) | 8x8 |
| HUD | `heart`, `heart_empty`, `coin`, `clock_dial` | 8x8 |
| Particles | `particle` 2x2, `particle_l` 3x3 | as listed |

New frames (the explicit list `art.test.ts` allows):

| Frame | Size | Used by |
|---|---|---|
| `panel_9` | 24x24 | `panelBox`: a nine-slice frame, 8 px corners, the centre and the edges stretched |
| `title_logo` | at most 200x48 | TitleScene, in place of the scaled "FEN & FLASK" text |
| `title_bg` | 480x270, its own file `public/art/title_bg.png` | TitleScene background |

## Rules

- Icons: each must be told apart from every other at 1x, on the dark HUD bar and on a lit table (three of them sit side by side on a table since WP14). Raw plants look like plants, ground powders like a small heap in a dish, potions like bottles whose liquid colour names them (tonic mint, salve plumlight, glowdraught glow, ember elixir ember). An `outline` rim, one highlight pixel.
- `particle` and `particle_l` stay plain light squares: the game tints them.
- Panel frame: the `panel` fill stays the centre colour so text contrast does not change; the frame adds a 2 px wooden rim from the wood ramp with lighter top and left edges and 1 px corner studs. Panels keep their size and position: the frame is drawn inside the same rectangle. If `panel_9` is absent (`?art=0`), `panelBox` draws what it draws today.
- Title: `title_bg` is the hut on its plot at dusk with the lit window, reeds and water in front, fireflies, built from the WP16 frames plus the study's light maths, baked into one picture (the title has no live light pass). The lower third stays dark and calm so the menu and the hint stay readable in `bone`. `title_logo` is hand-lettered pixel text "FEN & FLASK" with a small flask, in `bone` and `emberhot` with an `outline` rim. The menu rows, the hint line and the version text keep their font, colours and click areas.
- The font does not change.

## Previews for your own eyes (git-ignored, `art/out/preview/`)

- `ui_sheet.png`: every frame at 6x, labelled, each icon on both `panel` and a plank background.
- `title_mock.png`: `title_bg` with the logo and dummy menu text placed as in the game, at 2x.
- `panel_mock.png`: a 160x90 panel built from `panel_9`, at 4x.

## Acceptance tests

- [ ] `npm run verify` -> green.
- [ ] `npm run art` -> exit 0; `npm run art -- --check` -> exit 0.
- [ ] `art.test.ts`: the 19 replaced frames match their code sprite's size; the new-name list is exactly `panel_9`, `title_logo`; `title_bg.png` is 480x270; `public/art/` is still under 400 000 bytes.
- [ ] A check in `art/build.py`: no two `icon_*` frames are pixel-identical, and each has at least 12 opaque pixels.
- [ ] `npm run shot -- title` -> ok; `npm run shot -- panel-catalog` -> ok; both with `--param art=0` -> ok and showing the old look. `consoleErrors` empty.
- [ ] In `title`: `snap` of the menu rows' area is darker than `snap` of the hut window area (the menu sits on the calm part). Give the two rectangles you used.
- [ ] Look loop, at least three rounds: open the three previews and the screenshots. Report which two icons are the easiest to confuse and what you did about it, and whether every line of title text is readable.
- [ ] Browser (brain, after merge): title with mouse and keyboard, every panel opened once (shelf, station, garden picker, catalog, order, notebook, pause, confirm), HUD in day and evening.

## Allowed deferrals

None.

## Out of scope

A new font, panel layout changes, new HUD elements, animated title, music or new sounds, a settings menu.
