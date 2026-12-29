# WP15 - Characters (v0.4.2)

Goal: the player, the four customer types, the mudlet, the toads and the bubbles are redrawn in the "Look v2" style, as PNG frames that replace the code sprites by name.
Read first: SPEC.md (sections 2 "M3", 6, 7), `specs/design.md` section "Look v2", `art/out/shop_lit.png` (open it), `art/README.md`, `art/lib/`, `art/sprites/interior.py` (how a sprite module is written), `src/render/sprites/{player,stall,gathering,toads,catalog,format}.ts` (the code sprites: sizes, poses, which colours tell the types apart), `src/render/sprites/sprites.test.ts` (the content rules).
Depends on: WP14 (the pipeline: `npm run art`, frames replace code sprites of the same name and size, `_hl` is generated).
Owns (creates): `art/sprites/characters.py`. Edits: `art/lib/**` (helpers this family needs), `art/build.py` (register the module and add this WP's checks), rebuilt `public/art/atlas.png` and `atlas.json`, `scripts/shot/scenarios/*.mjs` if a scenario needs a character on screen, `package.json` and `package-lock.json` (version 0.4.2), `CHANGELOG.md`. No file under `src/` changes. Anything else needs a CCR.

Setup: `art/.venv` is git-ignored, so a fresh worktree has none. Create it as `art/README.md` says (it installs `pillow==13.0.0` and nothing else), or set `ART_PYTHON` to an interpreter that already has that package.

## What to draw

Same names and sizes as the code sprites. Count: 61 frames; these names are this module's `EXPECTED`, so the build fails if one is missing.

| Group | Frames | Size |
|---|---|---|
| Player | `player_{down,up,side}_{0,1,swing}` (9) | 16x24 |
| Player, copper sickle | `player_{down,up,side}_swing_copper` (3) | 16x24 |
| Customers | `customer_{traveller,courier,haggler,herbalist}_{down,up,side}_{0,1}` (24) | 16x24 |
| Faces | `face_{traveller,courier,haggler,herbalist}` (4) | 8x8 |
| Mudlet | `mudlet_0`, `mudlet_1` | 16x12 |
| Toads | `toad_counter_{0,1}` 16x14, `toad_counter2_{0,1}` 16x16, `toad_garden_{0,1}` 16x16, `toad_basket_{0,1}` 26x16, `toad_basket2_{0,1}` 26x16 (10) | as listed |
| Bubbles | `bubble_{delighted,happy,grumbling,refuses}` 12x12, `bubble_wait` 12x14, `react_{delighted,happy,grumbling,refuses}` 8x8 (9) | as listed |

## Rules

- One shared body: build every humanoid from the same template (head about 10 px wide, body about 10 px, feet on the bottom row), then dress it per character. The side view faces right; the game flips it for left.
- Frames `_0` and `_1` are the two walk frames: the feet and a 1 px body bob must differ, the head must not jump more than 1 px. `_swing` is the tool pose in that direction.
- The study's figures are a starting idea only: they are not the game's sizes and use a few colours that are not palette tokens. Use tokens only.
- Shading: 3 tones per cloth (dark, mid, light), light from the upper left, the `outline` token around the whole figure, eyes 1 px each in `ink`.
- Keep each character's identity from the code sprite: read the code sprite and keep the hue family of the hat and of the coat, the hat shape idea, and any carried thing. The player keeps the wide straw hat and the teal coat. The four customer types must be told apart at 1x from hat and coat alone, in the lit shop.
- The copper swing frames differ from the plain swing frames only in the tool's colours.
- Creatures are the only plum characters: no customer and no toad uses `plum0`, `plum1`, `plum` or `plumlight`; the mudlet does. Toads are green and brown.
- `face_<type>` is the 8x8 head of that type, used in the notebook.
- Bubbles: a `bone` body with an `outline` rim and a small tail; the four reactions must be told apart by shape as well as colour.
- Every figure must read against both floors under the evening light: check it in the screenshot, not on a white sheet.

## Previews for your own eyes (git-ignored, `art/out/preview/`)

- `characters_sheet.png`: every frame at 4x on mid-grey, labelled.
- `walk_<name>.gif` for the player and each customer type: the two walk frames looping at the game's pace (`walkFrameTicks` in `tuning.ts`), each direction, at 4x.
- `characters_on_floor.png`: every figure placed on the plank floor and on the flagstones with the study's evening light, at 3x.

## Acceptance tests

- [ ] `npm run verify` -> green.
- [ ] `npm run art` -> exit 0; `npm run art -- --check` -> exit 0.
- [ ] `npm run art` prints 78 frames (17 + 61), and `art.test.ts` (unchanged) passes: every frame matches its code sprite's size.
- [ ] A check in `art/build.py`: no customer or toad frame contains a plum token; each copper swing frame differs from its plain frame; for every `_0` and `_1` pair the two frames differ.
- [ ] `npm run shot -- shop-evening` -> ok, with at least two different customer types on screen (stage it); `npm run shot -- world-day` -> ok with the player visible.
- [ ] Look loop, at least three rounds: open the sheet, the gifs and both screenshots. Report, per character, whether it reads at the game's size and what you changed between rounds. Name the weakest figure.
- [ ] Browser (brain, after merge): walk in all four directions, swing, an evening of customers with all four types, the counter toad ringing up, a mudlet outdoors.

## Allowed deferrals

None.

## Out of scope

More walk frames, new poses, idle animations, any change under `src/`. Icons and the HUD (WP17). Outdoor sprites (WP16).
