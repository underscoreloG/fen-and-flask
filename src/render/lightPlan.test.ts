import { describe, expect, it } from 'vitest';
import { setPhase } from '../core/clock';
import { createInitialState, type Area, type GameState, type Phase } from '../core/state';
import { SHOP_TY, TILE } from '../core/world';
import { LIGHTING } from '../data/lighting';
import { planLights, type Light } from './lightPlan';
import { LEGEND, SPRITES } from './sprites/index';

function scene(area: Area, phase: Phase): GameState {
  const s = createInitialState(7);
  setPhase(s, phase);
  s.player.area = area;
  return s;
}

const local = (l: { x: number; y: number }): [number, number] => [l.x, l.y - SHOP_TY * TILE];
const of = (lights: Light[], ...defs: object[]): Light[] => lights.filter((l) => defs.some((d) => Object.entries(d).every(([k, v]) => l[k as keyof Light] === v)));
const L = LIGHTING.lights;

describe('planLights', () => {
  it('is off outdoors by day, and everywhere when disabled', () => {
    expect(planLights(scene('world', 'day'), true).on).toBe(false);
    for (const area of ['world', 'shop'] as const) {
      for (const phase of ['day', 'evening'] as const) {
        const plan = planLights(scene(area, phase), false);
        expect(plan.on).toBe(false);
        expect([plan.lights, plan.shafts, plan.glows]).toEqual([[], [], []]);
      }
    }
  });

  it('shop in the evening: lanterns, door, till lamp and two shafts where the art has them', () => {
    const p = planLights(scene('shop', 'evening'), true);
    expect([p.on, p.ambient]).toEqual([true, 'ambnight']);
    expect(of(p.lights, L.lanternEvening, L.backLanternEvening).map(local)).toEqual([
      [56, 30],
      [184, 30],
      [312, 30],
    ]);
    expect(of(p.lights, L.doorEvening).map(local)).toEqual([[120, 182]]);
    expect(of(p.lights, L.till).map(local)).toEqual([[56, 124]]);
    expect(p.shafts.map(local)).toEqual([
      [136, 32],
      [200, 32],
    ]);
    expect(p.shafts.every((s) => s.colour === 'lightmoon')).toBe(true);
    // Three lanterns and the till.
    expect(p.glows).toHaveLength(4);
  });

  it('shop by day: the day ambient, no till lamp', () => {
    const p = planLights(scene('shop', 'day'), true);
    expect([p.on, p.ambient]).toEqual([true, 'ambshop']);
    expect(of(p.lights, L.till)).toEqual([]);
    expect(of(p.lights, L.lanternDay)).toHaveLength(3);
    expect(p.shafts.map((s) => s.colour)).toEqual(['lightsun', 'lightsun']);
    expect(p.glows).toHaveLength(3);
  });

  it('a cauldron: one small light idle; a big one, the brew light and two glows with a job; the second once owned', () => {
    const s = scene('shop', 'evening');
    const fires = (): Light[] => of(planLights(s, true).lights, { colour: 'lightfire' });
    expect(fires().map((l) => [...local(l), l.radius])).toEqual([[296, 62, 40]]);
    const idleGlows = planLights(s, true).glows.length;
    s.stations.cauldron = { recipe: 'tonic', remaining: 1, progress: 0 };
    expect(fires().map((l) => [...local(l), l.radius])).toEqual([[296, 62, 78]]);
    const p = planLights(s, true);
    expect(of(p.lights, L.brew).map(local)).toEqual([[296, 52]]);
    expect(p.glows).toHaveLength(idleGlows + 2);
    s.catalog.owned.push('cauldron2');
    expect(fires().map((l) => [...local(l), l.radius])).toEqual([
      [296, 62, 78],
      [328, 62, 40],
    ]);
  });

  it('a table holding glowdraught adds one light and one glow, a table holding tonic none', () => {
    const s = scene('shop', 'evening');
    const before = planLights(s, true);
    s.shop.shelves[1] = { item: 'tonic', count: 5 };
    expect(planLights(s, true)).toEqual(before);
    s.shop.shelves[2] = { item: 'glowdraught', count: 1 };
    const p = planLights(s, true);
    expect([p.lights.length, p.glows.length]).toEqual([before.lights.length + 1, before.glows.length + 1]);
    expect(of(p.lights, L.wareEvening).map(local)).toEqual([[152, 62]]);
    s.shop.shelves[2]!.count = 0;
    expect(planLights(s, true)).toEqual(before);
  });

  it('outdoors in the evening: the hut door, every standing glowcaps node, the lantern once owned', () => {
    const s = scene('world', 'evening');
    const caps = s.nodes.filter((n) => n.type === 'glowcaps').slice(0, 2);
    s.nodes = [...s.nodes.filter((n) => n.type !== 'glowcaps'), ...caps];
    const p = planLights(s, true);
    expect([p.on, p.ambient]).toEqual([true, 'ambdusk']);
    expect(of(p.lights, L.glowcaps).map((l) => [l.x, l.y])).toEqual(caps.map((n) => [n.x, n.y]));
    expect(p.lights).toHaveLength(3);
    expect(p.glows).toHaveLength(2);
    s.catalog.owned.push('signboard', 'lanternSign');
    expect(of(planLights(s, true).lights, L.hutLantern)).toHaveLength(1);
  });

  it('the lantern offset is the flame in the hut_lantern sprite', () => {
    const { x, y } = LIGHTING.at.hutLantern;
    expect(LEGEND[SPRITES.hut_lantern!.rows[y]![x]!]).toBe('emberhot');
    expect(SPRITES.hut_lantern!.rows[y]).not.toBe(SPRITES.hut_board!.rows[y]);
  });
});
