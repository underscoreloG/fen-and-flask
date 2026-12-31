// Every number and color of the light pass (specs/design.md "Look v2", specs/wp/WP13): px, ms and
// px/s. Positions named `at` are offsets inside a tile, a sprite or a footprint.
import type { Token } from './palette';

// What a light looks like, whatever it hangs on.
export interface Lamp {
  radius: number;
  colour: Token;
  intensity: number;
  flicker: boolean;
}

export interface GlowDef {
  radius: number;
  colour: Token;
  alpha: number;
}

// A trail of small particles from one source: a new one every everyMs, each living lifeMs.
export interface TrailDef {
  everyMs: number;
  lifeMs: number;
  size: number;
  alpha: number;
  fade: 'none' | 'out' | 'inOut';
  vx: number;
  vy: number;
}

const lamp = (radius: number, colour: Token, intensity: number, flicker: boolean): Lamp => ({ radius, colour, intensity, flicker });
const glow = (radius: number, colour: Token, alpha: number): GlowDef => ({ radius, colour, alpha });

const MOTE_LIFE_MS = 4000;
const MOTES_PER_SHAFT = 6;

const motes: TrailDef = { everyMs: MOTE_LIFE_MS / MOTES_PER_SHAFT, lifeMs: MOTE_LIFE_MS, size: 1, alpha: 0.9, fade: 'inOut', vx: -2.8, vy: 2.8 };
const steam: TrailDef = { everyMs: 300, lifeMs: 1200, size: 2, alpha: 0.7, fade: 'out', vx: 0, vy: -16 };
const embers: TrailDef = { everyMs: 500, lifeMs: 800, size: 1, alpha: 1, fade: 'none', vx: 0, vy: -20 };

export const LIGHTING = {
  // Added to the highest depth of the game scene. Overlays (bubbles, bars) stay above the light; the
  // item in a wait bubble needs a depth of its own, because it is moved up from the carried depth and
  // among equal depths it would stay behind the bubble.
  depth: { layer: 10, vignette: 11, glow: 12, particles: 12, overlay: 13, overlayItem: 14 },

  ambient: { worldEvening: 'ambdusk', shopDay: 'ambshop', shopEvening: 'ambnight' },

  lights: {
    lanternEvening: lamp(102, 'lightwarm', 0.7, true),
    lanternDay: lamp(40, 'lightwarm', 0.25, true),
    backLanternEvening: lamp(60, 'lightwarm', 0.7, true),
    backLanternDay: lamp(40, 'lightwarm', 0.25, true),
    till: lamp(40, 'lightwarm', 0.45, true),
    doorEvening: lamp(52, 'lightmoon', 0.6, false),
    doorDay: lamp(96, 'lightsun', 0.5, false),
    cauldronIdle: lamp(40, 'lightfire', 0.4, true),
    cauldronBusy: lamp(78, 'lightfire', 0.8, true),
    brew: lamp(20, 'lightglow', 0.5, true),
    wareEvening: lamp(20, 'lightglow', 0.5, false),
    wareDay: lamp(20, 'lightglow', 0.3, false),
    hutDoor: lamp(84, 'lightwarm', 0.85, true),
    hutLantern: lamp(80, 'lightwarm', 0.8, true),
    glowcaps: lamp(30, 'lightglow', 0.5, false),
  },

  shafts: {
    evening: { colour: 'lightmoon', intensity: 0.3 },
    day: { colour: 'lightsun', intensity: 0.35 },
  },

  glows: {
    lantern: glow(10, 'lightwarm', 0.5),
    till: glow(6, 'lightwarm', 0.5),
    fire: glow(10, 'lightfire', 0.6),
    brew: glow(10, 'lightglow', 0.5),
    ware: glow(6, 'lightglow', 0.5),
    glowcaps: glow(6, 'lightglow', 0.5),
  },

  at: {
    // In a back wall column, from the top of the room.
    lantern: { x: 8, y: 30 },
    lanternGlow: { x: 8, y: 12 },
    shaft: { x: 8, y: 32 },
    // From the top-left of the till's keys.
    till: { x: 5, y: 2 },
    tillGlowLift: 3,
    // In the exit tile.
    door: { x: 8, y: 6 },
    // In the cauldron's tile; the brew's light sits this much higher.
    cauldron: { x: 8, y: 14 },
    brewLift: 10,
    // In the table's tile.
    ware: { x: 8, y: -2 },
    // The flame in the hut_lantern sprite.
    hutLantern: { x: 35, y: 25 },
  },

  flicker: { everyMs: 120, min: 0.92, max: 1.08 },

  // The 4x4 ordered dither between two light steps.
  bayer: [
    [0, 8, 2, 10],
    [12, 4, 14, 6],
    [3, 11, 1, 9],
    [15, 7, 13, 5],
  ],

  // How each mask texture falls off. Light pools are squashed by `squash`: the floor is seen at a slant.
  pool: { bands: 6, squash: 1.2 },
  glow: { bands: 5, power: 2 },
  // Light falling down and to the left: from topL-topR on the first row to botL-botR on the last.
  shaft: { w: 48, h: 60, topL: 28, topR: 44, botL: 0, botR: 32, bands: 4, fadeH: 66, originX: 36 },
  vignette: { from: 0.9, gain: 11, bands: 5, step: 0.4, max: 0.3 },

  motes,
  // Steam rises from `lift` px above the pot's rim, embers from the fire.
  steam: { ...steam, colour: 'bone', jitter: 3, lift: 4 },
  embers: { ...embers, colour: 'emberhot', jitter: 4 },
  fireflies: { count: 12, size: 2, colour: 'grasslight', speed: 6, turnMs: 1600, blinkMs: 1500, blinkOn: 0.5 },
} as const;
