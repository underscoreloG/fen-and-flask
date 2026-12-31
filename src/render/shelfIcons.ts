// How many icons of its goods a table shows and where, from the spot of a single one, in draw order.
import { TUNING } from '../data/tuning';

export function shelfIconOffsets(count: number): { dx: number; dy: number }[] {
  const { shelfIconMax, shelfIconGap, shelfIconDrop } = TUNING.shopView;
  const n = Math.min(count, shelfIconMax);
  const row = Array.from({ length: n }, (_, i) => ({ dx: ((2 * i - (n - 1)) * shelfIconGap) / 2, dy: 0 }));
  if (n !== 3) return row;
  // Three make a small heap: the middle one stands in front.
  const [left, middle, right] = row;
  return [left!, right!, { ...middle!, dy: shelfIconDrop }];
}
