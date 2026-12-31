// The drawn art (art/, built into public/art/ by `npm run art`): PNG frames that replace the code
// sprites of the same name at boot. Phaser is a type here only, so tests can load this file.
import type Phaser from 'phaser';
import { PALETTE } from '../../data/palette';
import { APP_VERSION } from '../../data/version';

// Not `atlas`: that key belongs to the texture buildAtlas makes.
const ATLAS_KEY = 'art_atlas';
const FRAMES_KEY = 'art_frames';
export const SHOP_BG = 'shop_bg';

export interface ArtFrame {
  w: number;
  h: number;
  rgba: Uint8ClampedArray;
}

export type ArtFrames = Readonly<Record<string, ArtFrame>>;

interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}

// From a scene's preload. The version in the URL keeps a browser from pairing a new JSON with a
// cached old PNG. A file that fails to load is skipped, and the game uses its code sprites.
export function loadArt(scene: Phaser.Scene, enabled: boolean): void {
  if (!enabled) return;
  const url = (file: string): string => `${import.meta.env.BASE_URL}art/${file}?v=${APP_VERSION}`;
  scene.load.image(ATLAS_KEY, url('atlas.png'));
  scene.load.json(FRAMES_KEY, url('atlas.json'));
  scene.load.image(SHOP_BG, url('shop_bg.png'));
}

export function artFrames(scene: Phaser.Scene, enabled: boolean): ArtFrames {
  if (!enabled || !scene.textures.exists(ATLAS_KEY) || !scene.cache.json.exists(FRAMES_KEY)) return {};
  const image = scene.textures.get(ATLAS_KEY).getSourceImage() as HTMLImageElement;
  const canvas = document.createElement('canvas');
  canvas.width = image.width;
  canvas.height = image.height;
  const ctx = canvas.getContext('2d')!;
  ctx.drawImage(image, 0, 0);
  const { frames } = scene.cache.json.get(FRAMES_KEY) as { frames: Record<string, Rect> };
  return Object.fromEntries(Object.entries(frames).map(([name, r]) => [name, { w: r.w, h: r.h, rgba: ctx.getImageData(r.x, r.y, r.w, r.h).data }]));
}

// The `<name>_hl` look of a frame: a copy whose outer ring (every opaque pixel that touches a clear
// one or the frame's edge) is bone.
export function highlightPixels(rgba: Uint8ClampedArray, w: number, h: number): Uint8ClampedArray {
  const out = new Uint8ClampedArray(rgba);
  const opaque = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < w && y < h && rgba[(y * w + x) * 4 + 3]! > 0;
  const { bone } = PALETTE;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (!opaque(x, y) || (opaque(x - 1, y) && opaque(x + 1, y) && opaque(x, y - 1) && opaque(x, y + 1))) continue;
      out.set([bone >> 16, (bone >> 8) & 0xff, bone & 0xff], (y * w + x) * 4);
    }
  }
  return out;
}
