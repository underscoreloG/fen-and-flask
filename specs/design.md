# Fen & Flask - design

> **v0.2.0 override:** the outdoor stall, the outdoor mortar and cauldron, and sleeping at the hut door are replaced by the shop interior. `specs/wp/WP06-shop-interior.md` is the truth for the shop, shelves, prices per item, checkout with patience, the back room and the bed; where this file disagrees with it, WP06 wins.

## Look

- Top-down 3/4 pixel art: you see the top and the front of things. 16 px tiles, internal 480x270, scaled to fill the window (see SPEC section 5).
- Sprites are drawn in code for M1: each sprite is an array of strings, one character per pixel, with a legend that maps characters to palette tokens (`.` = transparent). BootScene turns them into textures. No image files in M1.
- Everything that stands up is y-sorted by its feet and has a soft oval shadow.
- Mood: damp, green, lantern-warm. Day is neutral, evening is a warm tint, the night fade is blue.

### Readability rules
1. Anything the player can hit or use has an `ink` outline; the ground never does.
2. The current swing target and interact target get a `bone` outline.
3. Creatures are the only `plum` things on screen.
4. Pickups bob and are never larger than 8x8 px.
5. A hint for the interact target sits at the bottom of the screen, 2-3 words ("C Brew"); no other tutorial text.

### Clutter budget
HUD only: hearts and coins top-left, clock and day number top-right, the item bar bottom-center (icons with counts, only items you own), the interact hint above it. Everything else lives in a panel.

## Color bible

No color ships outside these tokens (`src/data/palette.ts`).

| Token | Hex | Use |
|---|---|---|
| ink | #1b1f2a | outlines, darkest shade, text shadow |
| deepwater | #22384a | border water, fog base |
| water | #2f5d62 | shallow water, puddles |
| waterlight | #4f8a7b | water highlights, ripples |
| moss | #3e6b3a | dark grass, bush shade |
| grass | #5f8f3e | main ground |
| grasslight | #8fb84e | grass tufts, leaf highlights |
| peat | #3b2e26 | soil beds, stump dark |
| mud | #5a4636 | road, mud patches |
| sand | #b59a6a | road highlights, hut wall |
| reed | #c9b458 | reeds, thatch |
| wood | #7a5230 | stumps, stall, hut frame |
| woodlight | #a8763e | wood highlights |
| mint | #7fd6a0 | mint, tonic |
| glow | #7df0e6 | glowcaps, glow draught, sparkles |
| ember | #f0803c | emberroot, elixir, evening tint |
| emberhot | #ffd166 | fire, lantern, elixir highlight |
| plum | #8e5a8a | creatures only |
| plumlight | #c08fbd | creature highlights, mud gel |
| coin | #f2c94c | coins, prices |
| heart | #e0524d | hearts, damage flash |
| bone | #f3ecd8 | UI text, highlights, outlines of targets |
| panel | #2a2433 | UI panel fill |
| panellight | #40364d | UI panel border, selected row |
| night | #3a4a8a | sleep fade |

## Controls

| Action | Keyboard | Gamepad (standard mapping) |
|---|---|---|
| Move | Arrow keys | left stick (dead zone 0.25) or d-pad |
| Swing (gather, attack) | X | X (button 2) |
| Interact / confirm | C or Enter | A (button 0) |
| Back / cancel | X or Esc in panels | B (button 1) |
| Notebook | V | Y (button 3) |
| Pause | Esc (outside panels) | Start (button 9) |
| Mute | M | - |
| In panels | Up/Down select, Left/Right change quantity or price (hold to repeat, accelerating) | same on stick or d-pad |

Only X, C, V, M, Esc and the arrows are used: X, C and V sit in the same place on AZERTY and QWERTY keyboards. Read keys by their value (Phaser KeyCodes or `event.key`), never by `event.code`, so M is the key labelled M on any layout.

Hints show the keyboard key or the gamepad button depending on the last device used.

## Screens

- **Title**: logo text, Continue (if a save exists) / New game, a one-line key hint, version bottom-right. The title menu rows can also be clicked with the mouse.
- **World**: the game plus HUD.
- **Station panel** (mortar, cauldron): list of recipes with what you own, quantity, Start. A recipe you cannot afford is dimmed.
- **Garden picker**: the plantable ingredients you own.
- **Stall panel**: setup = one row per potion (icon, name, count, price); open = same rows, the customer and their reaction bubble shown in the world behind the panel's narrow left column; done = "Sold N potions for C coins".
- **Notebook**: page 1 recipes (grind and brew), page 2 per potion the last 3 prices with their reaction icon and today's trend.
- **Confirm**: small yes/no box (sleep, call it a day, buy plot for 150).
- **Pause**: Resume, Mute, New game (with confirm), version.

Panels are at most 220 px wide, `panel` fill with a `panellight` border, text in `bone`.

## Font

A code-defined bitmap font: 5x7 glyphs in a 6x8 cell, uppercase A-Z, digits, and `. , : ; ! ? - + / ( ) ' % & =` plus space. Lowercase input is shown as uppercase (so "x3" renders as "X3"). Built into a texture at boot and used for all text.

## Juice (driven by core events)

Hit: target squashes 2 frames, 3-5 leaf or chip particles, 1 px screen shake for creatures only. Node breaks: pop of 6 particles. Pickup collected: icon hops into the item bar, count ticks up. Sale: coins fly to the coin counter with a "+N". Damage: player flashes `heart`, 2 px shake. Potion done: `glow` sparkle on the cauldron.

## Sprite list (all code-drawn in M1)

| Group | Sprites |
|---|---|
| Player | 16x24; down, up, side (flipped for left); 2-frame walk and 1 swing pose each |
| Mudlet | 16x12, 2-frame hop |
| Customers | 16x24, side view, 2-frame walk, 3 palette variants |
| Nodes | mintbush, glowcaps, reedclump, stump, emberplant (16x16 each) |
| Structures | hut 48x48, mortar 16x16, cauldron 16x20 (2 frames), stall 48x32, signpost 16x24, soil bed 16x16 (empty, sprout, ready per crop) |
| Tiles | grass x3 variants, mud road, deep water x2 frames, shore edges |
| Icons | 8x8 per item id (13), heart, coin, 4 reaction bubbles, clock dial |
| Fx | shadow, particle, target outline is generated from the sprite |

## Sounds (WP05)

Real open-license recordings, CC0 only, never synthesized. The brain lists each source and file for the user and downloads nothing before the user says yes. Files go to `public/audio/` as `.ogg`, each under 150 KB (the ambience loop under 400 KB), with `public/audio/CREDITS.md` naming every source and its license.

Ids: `swing`, `hit_plant`, `hit_wood`, `squish`, `pickup`, `grind`, `bubble`, `potion_done`, `coin`, `refuse`, `bell`, `hurt`, `sleep`, `ui_move`, `ui_confirm`, plus one quiet `marsh_ambience` loop. Default volume 0.6. No music in M1.

## Look v2 (M3, approved 2026-12-29)

Target picture: `art/out/shop_lit.png` (drawn by `art/style_target.py`; `art/out/compare.png` shows it next to v0.3.4). Where this section disagrees with "Look" above, this section wins from WP13 on. The code-drawn sprites stay in the repo as the fallback (`?art=0`) and keep their own tests.

### What makes the look
1. **Light does most of the work.** A dim ambient colour multiplies the whole scene; light sources add back warm pools; hot spots get a small additive glow. Flat scenes read as cheap, lit ones as cosy.
2. **Light is banded, not smooth.** Falloff is cut into 6 steps with a 4x4 ordered dither between steps, so light looks like pixel art too.
3. **Materials have ramps.** Each material (wood, stone, plaster, leaf, cloth) uses 3 to 5 steps of one ramp: a dark edge, a mid tone, a light top edge. No single-colour fills larger than 6x6 px except floors.
4. **Outlines are warm and dark** (`outline`, not `ink`) on characters and on things you can use; the ground and walls have none.
5. **The floor is quiet, the walls are busy.** Floors: long planks or flagstones with sparse grain. Walls: shelves with jars, herbs, lanterns, windows.
6. **Every stocked table shows its goods**, every flame flickers, every brew steams.

The user's taste for 2D art, from other games made with them (2026-12-30, their words): people looked "too cubic", monster legs were "weird, long". So: people get rounded, bending bodies and faces, never boxes; animals get short, jointed legs. Most of the art they like is daylight: the day scenes stay bright, only the evening is dark.

Readability rules 1, 2, 4 and 5 above still hold. Rule 3 becomes: creatures are the only plum **characters**; plum may appear on goods and cloth.

### Light model
- Per area and phase there is one ambient colour and a list of lights `{ x, y, radius, colour token, intensity, flicker }` (numbers in `src/data/lighting.ts`).
- The light layer is one 480x270 render texture over the game scene and under the HUD: an opaque ambient colour with each light added on top, drawn with multiply blend. Sum above white clamps at white. The exact draw recipe is in `specs/wp/WP13-light.md`.
- Outdoors by day there is no light layer at all: the day look is the unlit art.
- Things that must stay readable sit above the light layer: reaction bubbles, the wait bubble with its patience bar and item icon, station bars. Stock pips stay sorted with their table, under the light.
- No occlusion: light passes through walls. Accepted for M3.

### Palette v2
The 25 tokens above stay as they are. M3 adds the tokens below to `src/data/palette.ts` (WP13 adds the eight light tokens, WP14 the rest). Art files may use only palette colours; the art build fails on any other colour. One exception: `title_bg` (WP17) is a baked lit picture and is exempt. Token counts in `palette.ts`: 25 today, 33 after WP13, 78 after WP14.

| Ramp | Tokens and hex, dark to light |
|---|---|
| outline | `outline` #241a22, `walltop` #15121a |
| wood | `wood0` #241715, `wood1` #3d2620, `wood2` #5a3a28, (`wood` #7a5230), `wood4` #9a6b3a, `wood5` #b98a4c, `wood6` #d9b06a, `wood7` #f0d595 |
| floor | `floor1` #6b4428, `floor2` #86592f, `floor3` #8f6238, `floor4` #9a6c40, `floor5` #a27444 |
| stone | `stone0` #1c2029, `stone1` #2a303c, `stone2` #3b4352, `stone3` #515a6a, `stone4` #6d7686, `stone5` #8f97a3 |
| plaster | `plaster0` #5c4a3c, `plaster1` #7d6850, `plaster2` #a08a66, `plaster3` #bfa87c, `plaster4` #d8c69a |
| leaf | `leaf0` #1e3328, `leaf1` #2f5137, (`moss`, `grass`, `grasslight`), `leaf5` #c2dd7a |
| teal | `teal0` #16303a, `teal1` #22484f, (`water`, `waterlight`, `mint`, `glow`), `glowhot` #d2fff6 |
| red | `red0` #4a1f2b, `red1` #7a2e3a, `red2` #a8403f, (`heart`) |
| fire | `clay` #b5532c, (`ember`, `emberhot`), `flame` #fff3c4 |
| plum | `plum0` #3a2440, `plum1` #5e3a62, (`plum`, `plumlight`) |
| skin and bone | `skin` #e8b88a, `skinshade` #c4875e, `boneshade` #cdbfa0, (`bone`) |
| night | `night0` #141a33, `night1` #202a52, (`night`), `night3` #6a7fc0 |
| coin | `coinshade` #b8892e, (`coin`) |
| light colours | `lightwarm` #ffb861, `lightfire` #ff8033, `lightmoon` #6b8ff2, `lightsun` #ffedb8, `lightglow` #4df2e6 |
| ambient colours | `ambnight` #8585b3 (shop, evening), `ambdusk` #9e94c7 (outdoors, evening), `ambshop` #d1cccc (shop, day) |

### Art pipeline
- Sources: Python scripts under `art/` that draw each frame with Pillow, from pixel arrays and small drawing helpers. `art/style_target.py` is the study the look came from; its drawing functions are the starting point for the real sprites.
- Output, committed: `public/art/atlas.png` + `public/art/atlas.json` (frame name -> x, y, w, h), and whole-screen pictures as their own files (`public/art/shop_bg.png`, later `title_bg.png`).
- A frame in `atlas.json` **replaces the code sprite of the same name** when the game boots. It must have the same width and height as that code sprite, so no render code moves. The bone highlight variant (`<name>_hl`) is generated at boot from the PNG's own pixels.
- Frames that have no code sprite of the same name are new sprites and need render code that draws them; each WP lists the new names it may add.

### Asset list (M3)

Of the 156 base code sprites, 128 are redrawn (17 + 61 + 31 + 19). The other 28 stay code-drawn: the 24 floor, wall, partition and threshold tiles (`shop_bg` replaces them on screen; they remain the `?art=0` fallback) and the four `shadow_*` frames.

| WP | Family | Frames (names and sizes come from the code sprites) | Source file |
|---|---|---|---|
| WP14 | shop background | `shop_bg` 352x192 (new, its own PNG) | `art/sprites/interior.py` |
| WP14 | shop furniture | `shelf`, `counter`, `order_board`, `sign_open`, `sign_closed`, `cot`, `rug`, `doormat`, `hearth_glow`, `mortar`, `mortar_stone`, `cauldron_0`, `cauldron_1`, `cauldron_idle`, `crate`, `catalog`, `till_flash` | `art/sprites/interior.py` |
| WP15 | characters | `player_*` (12), `customer_*` (24), `face_*` (4), `mudlet_0`, `mudlet_1`, `toad_*` (10), `bubble_*` (5), `react_*` (4) | `art/sprites/characters.py` |
| WP16 | outdoors | the 15 ground tiles, `node_*` (5), `bed_*` (7), `hut`, `hut_board`, `hut_lantern`, `signpost` | `art/sprites/outdoor.py` |
| WP17 | icons and UI | `icon_*` (13), `heart`, `heart_empty`, `coin`, `clock_dial`, `particle`, `particle_l`; new: `panel_9` 24x24, `title_logo`, `title_bg` 480x270 (its own PNG, exempt from the palette check) | `art/sprites/ui.py` |
