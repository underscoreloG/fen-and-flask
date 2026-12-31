// The light layer (specs/wp/WP13): one view-sized texture, the ambient color with every light added
// on top, multiplied over the game scene; then a vignette and additive glows. No runtime Phaser
// import: the tests load this file under Node.
import type Phaser from 'phaser';
import { LIGHTING } from '../data/lighting';
import { PALETTE } from '../data/palette';
import { TUNING } from '../data/tuning';
import type { LightPlan } from './lightPlan';

// Phaser's built-in white texture.
export const WHITE = '__WHITE';

const { viewW, viewH } = TUNING.render;
const F = LIGHTING.flicker;

// The ordered-dither threshold of a pixel, between 0 and 1.
const threshold = (px: number, py: number): number => (LIGHTING.bayer[py & 3]![px & 3]! + 0.5) / 16;

const poolHeight = (r: number): number => Math.ceil((2 * r) / LIGHTING.pool.squash);

// Alpha of pixel (px, py) of the pool of light of radius r, 2r wide and poolHeight(r) tall.
export function lightAlpha(r: number, px: number, py: number): number {
  const { bands, squash } = LIGHTING.pool;
  const d = Math.hypot(px + 0.5 - r, (py + 0.5 - poolHeight(r) / 2) * squash);
  if (d >= r) return 0;
  const f = 1 - d / r;
  return Math.floor(f * f * (3 - 2 * f) * bands + threshold(px, py)) / bands;
}

function glowAlpha(r: number, px: number, py: number): number {
  const { bands, power } = LIGHTING.glow;
  const d = Math.hypot(px + 0.5 - r, py + 0.5 - r);
  return d >= r ? 0 : Math.floor((1 - d / r) ** power * bands + threshold(px, py)) / bands;
}

// Left and right edge of the window light on row py of its texture.
export function shaftEdges(py: number): [number, number] {
  const S = LIGHTING.shaft;
  const t = py / (S.h - 1);
  return [S.topL + (S.botL - S.topL) * t, S.topR + (S.botR - S.topR) * t];
}

function shaftAlpha(px: number, py: number): number {
  const { bands, fadeH } = LIGHTING.shaft;
  const [left, right] = shaftEdges(py);
  if (px < left || px >= right) return 0;
  return Math.floor((1 - py / fadeH) * bands + threshold(px, py)) / bands;
}

// What the corners of the view are multiplied by.
function vignetteFactor(px: number, py: number): number {
  const V = LIGHTING.vignette;
  const v = Math.max(0, Math.hypot((px / viewW) * 2 - 1, (py / viewH) * 2 - 1) - V.from);
  return 1 - Math.min(V.max, (Math.floor(v * V.gain + threshold(px, py)) / V.bands) * V.step);
}

const lightKey = (r: number): string => `light_${r}`;
const glowKey = (r: number): string => `glow_${r}`;

function buildTextures(scene: Phaser.Scene): void {
  // pixel gives [grey, alpha], both 0 to 1.
  const make = (key: string, w: number, h: number, pixel: (px: number, py: number) => [number, number]): void => {
    if (scene.textures.exists(key)) return;
    const tex = scene.textures.createCanvas(key, w, h)!;
    const ctx = tex.getContext();
    const img = ctx.createImageData(w, h);
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const [grey, alpha] = pixel(x, y);
        const i = (y * w + x) * 4;
        img.data.fill(grey * 0xff, i, i + 3);
        img.data[i + 3] = alpha * 0xff;
      }
    }
    ctx.putImageData(img, 0, 0);
    tex.refresh();
  };
  for (const { radius: r } of Object.values(LIGHTING.lights)) make(lightKey(r), 2 * r, poolHeight(r), (x, y) => [1, lightAlpha(r, x, y)]);
  for (const { radius: r } of Object.values(LIGHTING.glows)) make(glowKey(r), 2 * r, 2 * r, (x, y) => [1, glowAlpha(r, x, y)]);
  make('shaft', LIGHTING.shaft.w, LIGHTING.shaft.h, (x, y) => [1, shaftAlpha(x, y)]);
  make('vignette', viewW, viewH, (x, y) => [vignetteFactor(x, y), 1]);
}

export interface LightLayer {
  update(plan: LightPlan, timeMs: number): void;
  destroy(): void;
}

// A light or a shaft ready to be stamped: the top-left of its image, in world px.
interface Stamp {
  img: Phaser.GameObjects.Image;
  x: number;
  y: number;
  intensity: number;
  flickers: boolean;
  factor: number;
}

// Whether this game can and should draw light: multiply layers need WebGL.
export const canLight = (scene: Phaser.Scene, wanted: boolean): boolean => wanted && 'gl' in scene.sys.renderer;

// Only call this when canLight. topDepth is the highest depth of the scene.
export function createLightLayer(scene: Phaser.Scene, topDepth: number): LightLayer {
  const renderer = scene.sys.renderer as Phaser.Renderer.WebGL.WebGLRenderer;
  const D = LIGHTING.depth;
  buildTextures(scene);
  const layer = scene.add.renderTexture(0, 0, viewW, viewH).setOrigin(0, 0).setScrollFactor(0).setDepth(topDepth + D.layer).setBlendMode('MULTIPLY');
  const vignette = scene.add.image(0, 0, 'vignette').setOrigin(0, 0).setScrollFactor(0).setDepth(topDepth + D.vignette).setBlendMode('MULTIPLY');
  // Images that are only stamped into the layer stay out of the display list.
  const offscreen = (key: string): Phaser.GameObjects.Image => scene.make.image({ key }, false).setOrigin(0, 0);
  const ambient = offscreen(WHITE).setDisplaySize(viewW, viewH);
  const stamps: Stamp[] = [];
  let active = 0;
  const glows: Phaser.GameObjects.Image[] = [];
  let current: LightPlan | null = null;
  let nextFlicker = 0;

  const stamp = (key: string, x: number, y: number, tint: number, intensity: number, flickers: boolean): void => {
    const s = (stamps[active] ??= { img: offscreen(key).setBlendMode('ADD'), x, y, intensity, flickers, factor: 1 });
    active++;
    s.img.setTexture(key).setTint(tint);
    Object.assign(s, { x, y, intensity, flickers });
  };

  const apply = (plan: LightPlan): void => {
    current = plan;
    layer.setVisible(plan.on);
    vignette.setVisible(plan.on);
    ambient.setTint(PALETTE[plan.ambient]);
    active = 0;
    for (const l of plan.lights) stamp(lightKey(l.radius), l.x - l.radius, l.y - Math.floor(poolHeight(l.radius) / 2), PALETTE[l.colour], l.intensity, l.flicker);
    for (const s of plan.shafts) stamp('shaft', s.x - LIGHTING.shaft.originX, s.y, PALETTE[s.colour], s.intensity, false);
    plan.glows.forEach((g, i) => {
      const img = (glows[i] ??= scene.add.image(0, 0, glowKey(g.radius)).setDepth(topDepth + D.glow).setBlendMode('ADD'));
      img.setTexture(glowKey(g.radius)).setPosition(g.x, g.y).setTint(PALETTE[g.colour]).setAlpha(g.alpha);
    });
    glows.forEach((img, i) => img.setVisible(i < plan.glows.length));
  };

  // Runs when the scene's camera has just moved for this frame and nothing is drawn yet, so the
  // lights use the very scroll the sprites are drawn with.
  const draw = (rendering: Phaser.Scene, camera: Phaser.Cameras.Scene2D.Camera): void => {
    if (rendering !== scene || !current?.on) return;
    // Emptied first: endDraw blits with the last blend mode used, which is ADD.
    layer.clear();
    layer.beginDraw();
    layer.batchDraw(ambient, 0, 0);
    for (let i = 0; i < active; i++) {
      const s = stamps[i]!;
      s.img.setAlpha(s.flickers ? s.intensity * s.factor : s.intensity);
      layer.batchDraw(s.img, Math.round(s.x - camera.scrollX), Math.round(s.y - camera.scrollY));
    }
    layer.endDraw();
    // endDraw leaves the renderer on ADD; the camera's background comes next and must cover.
    renderer.setBlendMode(ambient.blendMode as number);
  };
  renderer.on('render', draw);

  return {
    update(plan, timeMs) {
      if (plan !== current) apply(plan);
      if (!plan.on || timeMs < nextFlicker) return;
      nextFlicker = timeMs + F.everyMs;
      for (const s of stamps) s.factor = F.min + Math.random() * (F.max - F.min);
    },
    destroy() {
      renderer.off('render', draw);
      for (const o of [layer, vignette, ambient, ...glows, ...stamps.map((s) => s.img)]) o.destroy();
    },
  };
}
