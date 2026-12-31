import { readdirSync, readFileSync, statSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { hex, PALETTE, TOKENS } from '../../data/palette';
import { highlightPixels, type ArtFrame } from './art';
import { atlasCells } from './generate';
import { SPRITES } from './index';

// Frames without a code sprite of the same name; each needs render code that draws it.
const NEW_FRAMES: readonly string[] = [];

const ART = new URL('../../../public/art/', import.meta.url);

function pngSize(file: string): { w: number; h: number } {
  const b = readFileSync(new URL(file, ART));
  expect(b.toString('latin1', 1, 4), file).toBe('PNG');
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

describe('public/art', () => {
  const { frames } = JSON.parse(readFileSync(new URL('atlas.json', ART), 'utf8')) as {
    frames: Record<string, { x: number; y: number; w: number; h: number }>;
  };

  it('has only frames that replace a code sprite of the same size, or listed new ones, inside the PNG', () => {
    const png = pngSize('atlas.png');
    expect(Object.keys(frames).length).toBeGreaterThan(0);
    for (const [name, r] of Object.entries(frames)) {
      const code = SPRITES[name];
      if (code) expect([r.w, r.h], name).toEqual([code.w, code.h]);
      else expect(NEW_FRAMES, name).toContain(name);
      expect(r.x >= 0 && r.y >= 0 && r.x + r.w <= png.w && r.y + r.h <= png.h, name).toBe(true);
    }
  });

  it('has the shop background at the size of the room', () => {
    expect(pngSize('shop_bg.png')).toEqual({ w: 352, h: 192 });
  });

  it('stays under its budget of 400 KB', () => {
    const total = readdirSync(ART).reduce((sum, f) => sum + statSync(new URL(f, ART)).size, 0);
    expect(total).toBeLessThan(400_000);
  });
});

it('art/palette.json is the palette of src/data/palette.ts', () => {
  const json: unknown = JSON.parse(readFileSync(new URL('../../../art/palette.json', import.meta.url), 'utf8'));
  expect(json).toEqual(Object.fromEntries(TOKENS.map((t) => [t, hex(t)])));
});

// A frame of one color, clear outside the given rectangle.
function block(w: number, h: number, x0 = 0, y0 = 0, bw = w, bh = h): ArtFrame {
  const rgba = new Uint8ClampedArray(w * h * 4);
  for (let y = y0; y < y0 + bh; y++) for (let x = x0; x < x0 + bw; x++) rgba.set([1, 2, 3, 255], (y * w + x) * 4);
  return { w, h, rgba };
}

const BONE = [(PALETTE.bone >> 16) & 0xff, (PALETTE.bone >> 8) & 0xff, PALETTE.bone & 0xff, 255].join();
const pixels = (rgba: Uint8ClampedArray): string[] => Array.from({ length: rgba.length / 4 }, (_, i) => rgba.slice(i * 4, i * 4 + 4).join());

describe('highlightPixels', () => {
  it('turns the outer ring of a shape bone and leaves the inside and the source alone', () => {
    const { w, h, rgba } = block(6, 6, 1, 1, 4, 4);
    const out = pixels(highlightPixels(rgba, w, h));
    expect(out.filter((p) => p === BONE).length).toBe(12);
    expect(out.filter((p) => p === '1,2,3,255').length).toBe(4);
    expect(out.filter((p) => p === '0,0,0,0').length).toBe(20);
    expect(pixels(rgba)).not.toContain(BONE);
  });

  it('counts the edge of the frame as clear', () => {
    const { w, h, rgba } = block(4, 4);
    expect(pixels(highlightPixels(rgba, w, h)).filter((p) => p === BONE).length).toBe(12);
  });
});

describe('atlasCells', () => {
  const cell = (cells: ReturnType<typeof atlasCells>, name: string) => cells.find((c) => c.name === name);

  it('is the code sprites when there is no art', () => {
    expect(atlasCells({}).map((c) => c.name)).toEqual(Object.keys(SPRITES));
    expect(atlasCells({}).every((c) => 'rows' in c)).toBe(true);
  });

  it('takes a frame of the same name and size, makes its highlight from it, and adds new names', () => {
    const shelf = block(16, 16, 2, 2, 12, 12);
    const cells = atlasCells({ shelf, brand_new: block(3, 5) });
    expect(cell(cells, 'shelf')).toEqual({ name: 'shelf', ...shelf });
    expect(cell(cells, 'shelf_hl')).toEqual({ name: 'shelf_hl', w: 16, h: 16, rgba: highlightPixels(shelf.rgba, 16, 16) });
    expect(cell(cells, 'brand_new')).toMatchObject({ w: 3, h: 5 });
    expect(cells.length).toBe(Object.keys(SPRITES).length + 1);
  });

  it('keeps the code sprite and warns once when the size differs', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    const cells = atlasCells({ shelf: block(16, 17) });
    expect(cell(cells, 'shelf')).toMatchObject({ h: 16, rows: SPRITES.shelf!.rows });
    expect(cell(cells, 'shelf_hl')).toMatchObject({ h: 16, rows: SPRITES.shelf_hl!.rows });
    expect(warn).toHaveBeenCalledTimes(1);
    expect(warn.mock.calls[0]![0]).toContain('shelf');
    warn.mockRestore();
  });
});
