// The color bible (specs/design.md). No color ships outside these tokens.
export const PALETTE = {
  ink: 0x1b1f2a,
  deepwater: 0x22384a,
  water: 0x2f5d62,
  waterlight: 0x4f8a7b,
  moss: 0x3e6b3a,
  grass: 0x5f8f3e,
  grasslight: 0x8fb84e,
  peat: 0x3b2e26,
  mud: 0x5a4636,
  sand: 0xb59a6a,
  reed: 0xc9b458,
  wood: 0x7a5230,
  woodlight: 0xa8763e,
  mint: 0x7fd6a0,
  glow: 0x7df0e6,
  ember: 0xf0803c,
  emberhot: 0xffd166,
  plum: 0x8e5a8a,
  plumlight: 0xc08fbd,
  coin: 0xf2c94c,
  heart: 0xe0524d,
  bone: 0xf3ecd8,
  panel: 0x2a2433,
  panellight: 0x40364d,
  night: 0x3a4a8a,
  // Palette v2: light and ambient colors (src/data/lighting.ts).
  lightwarm: 0xffb861,
  lightfire: 0xff8033,
  lightmoon: 0x6b8ff2,
  lightsun: 0xffedb8,
  lightglow: 0x4df2e6,
  ambnight: 0x8585b3,
  ambdusk: 0x9e94c7,
  ambshop: 0xd1cccc,
  // Palette v2: the material ramps of the drawn art (art/). Tokens above fill the gaps in a ramp.
  // outline
  outline: 0x241a22,
  walltop: 0x15121a,
  // wood
  wood0: 0x241715,
  wood1: 0x3d2620,
  wood2: 0x5a3a28,
  wood4: 0x9a6b3a,
  wood5: 0xb98a4c,
  wood6: 0xd9b06a,
  wood7: 0xf0d595,
  // floor
  floor1: 0x6b4428,
  floor2: 0x86592f,
  floor3: 0x8f6238,
  floor4: 0x9a6c40,
  floor5: 0xa27444,
  // stone
  stone0: 0x1c2029,
  stone1: 0x2a303c,
  stone2: 0x3b4352,
  stone3: 0x515a6a,
  stone4: 0x6d7686,
  stone5: 0x8f97a3,
  // plaster
  plaster0: 0x5c4a3c,
  plaster1: 0x7d6850,
  plaster2: 0xa08a66,
  plaster3: 0xbfa87c,
  plaster4: 0xd8c69a,
  // leaf
  leaf0: 0x1e3328,
  leaf1: 0x2f5137,
  leaf5: 0xc2dd7a,
  // teal
  teal0: 0x16303a,
  teal1: 0x22484f,
  glowhot: 0xd2fff6,
  // red
  red0: 0x4a1f2b,
  red1: 0x7a2e3a,
  red2: 0xa8403f,
  // fire
  clay: 0xb5532c,
  flame: 0xfff3c4,
  // plum
  plum0: 0x3a2440,
  plum1: 0x5e3a62,
  // skin and bone
  skin: 0xe8b88a,
  skinshade: 0xc4875e,
  boneshade: 0xcdbfa0,
  // night
  night0: 0x141a33,
  night1: 0x202a52,
  night3: 0x6a7fc0,
  // coin
  coinshade: 0xb8892e,
} as const satisfies Record<string, number>;

export type Token = keyof typeof PALETTE;

export const TOKENS = Object.keys(PALETTE) as Token[];

export function hex(token: Token): string {
  return '#' + PALETTE[token].toString(16).padStart(6, '0');
}
