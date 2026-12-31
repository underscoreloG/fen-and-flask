import { expect, it } from 'vitest';
import { shelfIconOffsets } from './shelfIcons';

it('shows one icon per unit up to three, the middle one of three in front and lower', () => {
  const three = [
    { dx: -4, dy: 0 },
    { dx: 4, dy: 0 },
    { dx: 0, dy: 1 },
  ];
  expect(shelfIconOffsets(0)).toEqual([]);
  expect(shelfIconOffsets(1)).toEqual([{ dx: 0, dy: 0 }]);
  expect(shelfIconOffsets(2)).toEqual([
    { dx: -2, dy: 0 },
    { dx: 2, dy: 0 },
  ]);
  expect(shelfIconOffsets(3)).toEqual(three);
  expect(shelfIconOffsets(5)).toEqual(three);
});
