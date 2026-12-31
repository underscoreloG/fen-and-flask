import { describe, expect, it } from 'vitest';
import { lightAlpha } from './light';

describe('lightAlpha', () => {
  // The texture for radius 40 is 80x67.
  const W = 80;
  const H = 67;

  it('is full at the center and clear in the corners', () => {
    expect(lightAlpha(40, 40, 33)).toBe(1);
    for (const x of [0, W - 1]) for (const y of [0, H - 1]) expect(lightAlpha(40, x, y)).toBe(0);
  });

  it('falls off in 6 steps', () => {
    const seen = new Set<number>();
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) seen.add(lightAlpha(40, x, y));
    expect(seen.size).toBeLessThanOrEqual(7);
    expect(seen.size).toBeGreaterThan(2);
  });

  it('is squashed: 20 px down is darker than 20 px to the side', () => {
    expect(lightAlpha(40, 40, 53)).toBeLessThan(lightAlpha(40, 60, 33));
  });
});
