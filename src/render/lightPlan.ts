// What is lit and by what (specs/wp/WP13, "The plan"): the state in, lights in world px out. Pure,
// no Phaser; light.ts draws the plan.
import { owns } from '../core/catalog';
import { SHELVES } from '../core/shop';
import type { GameState } from '../core/state';
import { isCauldron, STATION_KINDS, STATION_STRUCTURES } from '../core/stations';
import { DOOR_OUTSIDE, SHOP_TX, SHOP_TY, structureOfKind, structureStands, TILE } from '../core/world';
import { SHOP_LAYOUT } from '../data/content';
import { LIGHTING, type GlowDef, type Lamp } from '../data/lighting';
import type { Token } from '../data/palette';
import { SPRITES } from './sprites/index';
import { BACK_WALL } from './sprites/interior';
import { TILL_KEYS_AT } from './sprites/toads';

export interface Light extends Lamp {
  x: number;
  y: number;
}

export interface Shaft {
  x: number;
  y: number;
  colour: Token;
  intensity: number;
}

export interface Glow extends GlowDef {
  x: number;
  y: number;
}

export interface LightPlan {
  on: boolean;
  ambient: Token;
  lights: Light[];
  shafts: Shaft[];
  glows: Glow[];
}

interface Point {
  x: number;
  y: number;
}

const L = LIGHTING.lights;
const G = LIGHTING.glows;
const AT = LIGHTING.at;

const from = (o: Point, d: Point): Point => ({ x: o.x + d.x, y: o.y + d.y });
const up = (p: Point, px: number): Point => ({ x: p.x, y: p.y - px });
const shopTile = (tx: number, ty: number): Point => ({ x: (SHOP_TX + tx) * TILE, y: (SHOP_TY + ty) * TILE });

const wallColumns = (piece: string): Point[] => BACK_WALL.flatMap((p, col) => (p === piece ? [shopTile(col, 0)] : []));
const LANTERNS = wallColumns('wall_lantern');
const BACK_LANTERNS = wallColumns('wallb_lantern');
const SHAFTS = wallColumns('wall_window');
const DOOR = from(shopTile(SHOP_LAYOUT.exit.x, SHOP_LAYOUT.exit.y), AT.door);
// The till's keys sit in the counter's art, which stands taller than its footprint.
const COUNTER = structureOfKind('counter');
const TILL = from(from({ x: COUNTER.x, y: COUNTER.y + COUNTER.h - SPRITES.counter!.h }, TILL_KEYS_AT), AT.till);
const HUT = structureOfKind('hut');
const HUT_SPRITE = SPRITES.hut_lantern!;
// The hut's sprite stands centered on the bottom of its footprint.
const HUT_LANTERN = from({ x: HUT.x + (HUT.w - HUT_SPRITE.w) / 2, y: HUT.y + HUT.h - HUT_SPRITE.h }, AT.hutLantern);
const HUT_DOOR = { x: (DOOR_OUTSIDE.x + 0.5) * TILE, y: (DOOR_OUTSIDE.y + 0.5) * TILE };

export function planLights(state: GameState, enabled: boolean): LightPlan {
  const indoors = state.player.area === 'shop';
  const evening = state.phase === 'evening';
  const { worldEvening, shopEvening, shopDay } = LIGHTING.ambient;
  const plan: LightPlan = {
    on: enabled && (indoors || evening),
    ambient: indoors ? (evening ? shopEvening : shopDay) : worldEvening,
    lights: [],
    shafts: [],
    glows: [],
  };
  if (!plan.on) return plan;
  if (indoors) planShop(state, evening, plan);
  else planWorld(state, plan);
  return plan;
}

function planShop(state: GameState, evening: boolean, { lights, shafts, glows }: LightPlan): void {
  for (const c of LANTERNS) lights.push({ ...from(c, AT.lantern), ...(evening ? L.lanternEvening : L.lanternDay) });
  for (const c of BACK_LANTERNS) lights.push({ ...from(c, AT.lantern), ...(evening ? L.backLanternEvening : L.backLanternDay) });
  for (const c of [...LANTERNS, ...BACK_LANTERNS]) glows.push({ ...from(c, AT.lanternGlow), ...G.lantern });
  for (const c of SHAFTS) shafts.push({ ...from(c, AT.shaft), ...(evening ? LIGHTING.shafts.evening : LIGHTING.shafts.day) });
  lights.push({ ...DOOR, ...(evening ? L.doorEvening : L.doorDay) });
  if (evening) {
    lights.push({ ...TILL, ...L.till });
    glows.push({ ...up(TILL, AT.tillGlowLift), ...G.till });
  }
  for (const kind of STATION_KINDS) {
    const s = STATION_STRUCTURES[kind];
    if (!isCauldron(kind) || !structureStands(state, s)) continue;
    const fire = from(s, AT.cauldron);
    if (state.stations[kind] === null) {
      lights.push({ ...fire, ...L.cauldronIdle });
      continue;
    }
    const brew = up(fire, AT.brewLift);
    lights.push({ ...fire, ...L.cauldronBusy }, { ...brew, ...L.brew });
    glows.push({ ...fire, ...G.fire }, { ...brew, ...G.brew });
  }
  state.shop.shelves.forEach((shelf, i) => {
    if (shelf.item !== 'glowdraught' || shelf.count === 0) return;
    const p = from(SHELVES[i]!, AT.ware);
    lights.push({ ...p, ...(evening ? L.wareEvening : L.wareDay) });
    glows.push({ ...p, ...G.ware });
  });
}

function planWorld(state: GameState, { lights, glows }: LightPlan): void {
  lights.push({ ...HUT_DOOR, ...L.hutDoor });
  if (owns(state, 'lanternSign')) lights.push({ ...HUT_LANTERN, ...L.hutLantern });
  // Every node in the state is standing.
  for (const n of state.nodes) {
    if (n.type !== 'glowcaps') continue;
    lights.push({ x: n.x, y: n.y, ...L.glowcaps });
    glows.push({ x: n.x, y: n.y, ...G.glowcaps });
  }
}
