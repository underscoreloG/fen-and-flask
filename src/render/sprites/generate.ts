// Packs every sprite, code-drawn or from the drawn art, into one canvas texture (one atlas = one
// WebGL batch).
import type Phaser from 'phaser';
import { PALETTE } from '../../data/palette';
import { TUNING } from '../../data/tuning';
import { highlightPixels, type ArtFrame, type ArtFrames } from './art';
import { CLEAR, LEGEND, type SpriteDef } from './format';
import { SPRITES } from './index';

export const ATLAS = 'atlas';

type Cell = { name: string } & (SpriteDef | ArtFrame);

interface Placed {
  cell: Cell;
  x: number;
  y: number;
}

const HL = '_hl';

// Every frame of the atlas: the art's where it has one of that name in the same size, else the code
// sprite. The highlight of an art frame is made from that frame. New names in the art come last.
export function atlasCells(art: ArtFrames): Cell[] {
  const fits = (name: string): ArtFrame | undefined => {
    const frame = art[name];
    const code = SPRITES[name];
    return frame && frame.w === code?.w && frame.h === code.h ? frame : undefined;
  };
  for (const [name, { w, h }] of Object.entries(art)) {
    const code = SPRITES[name];
    if (code && !fits(name)) console.warn(`art: ${name} is ${w}x${h}, its code sprite ${code.w}x${code.h}; the code sprite stays`);
  }
  const cells = Object.entries(SPRITES).map(([name, code]): Cell => {
    const frame = fits(name);
    if (frame) return { name, ...frame };
    const base = name.endsWith(HL) ? fits(name.slice(0, -HL.length)) : undefined;
    if (base) return { name, ...base, rgba: highlightPixels(base.rgba, base.w, base.h) };
    return { name, ...code };
  });
  for (const [name, frame] of Object.entries(art)) if (!SPRITES[name]) cells.push({ name, ...frame });
  return cells;
}

// Shelf packing, tallest first; a clear gutter between frames keeps NEAREST sampling clean.
function pack(cells: readonly Cell[]): { placed: Placed[]; w: number; h: number } {
  const pad = TUNING.render.atlasPadding;
  const w = TUNING.render.atlasWidth;
  const placed: Placed[] = [];
  let x = pad;
  let y = pad;
  let shelf = 0;
  for (const cell of [...cells].sort((a, b) => b.h - a.h)) {
    if (x + cell.w + pad > w) {
      x = pad;
      y += shelf + pad;
      shelf = 0;
    }
    placed.push({ cell, x, y });
    x += cell.w + pad;
    shelf = Math.max(shelf, cell.h);
  }
  return { placed, w, h: y + shelf + pad };
}

export function writePixels(
  data: Uint8ClampedArray,
  stride: number,
  ox: number,
  oy: number,
  rows: readonly string[],
): void {
  rows.forEach((row, y) => {
    for (let x = 0; x < row.length; x++) {
      const ch = row[x]!;
      if (ch === CLEAR) continue;
      const token = LEGEND[ch];
      if (!token) continue;
      const c = PALETTE[token];
      const i = ((oy + y) * stride + ox + x) * 4;
      data[i] = (c >> 16) & 0xff;
      data[i + 1] = (c >> 8) & 0xff;
      data[i + 2] = c & 0xff;
      data[i + 3] = 0xff;
    }
  });
}

export function buildAtlas(scene: Phaser.Scene, art: ArtFrames): void {
  const { placed, w, h } = pack(atlasCells(art));
  const tex = scene.textures.createCanvas(ATLAS, w, h);
  if (!tex) throw new Error('atlas texture could not be created');
  const ctx = tex.getContext();
  const img = ctx.createImageData(w, h);
  for (const { cell, x, y } of placed) {
    if ('rows' in cell) writePixels(img.data, w, x, y, cell.rows);
    else for (let j = 0; j < cell.h; j++) img.data.set(cell.rgba.subarray(j * cell.w * 4, (j + 1) * cell.w * 4), ((y + j) * w + x) * 4);
  }
  ctx.putImageData(img, 0, 0);
  for (const { cell, x, y } of placed) tex.add(cell.name, 0, x, y, cell.w, cell.h);
  tex.refresh();
}
