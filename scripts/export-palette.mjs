// Writes the color bible for the Python art scripts: { "token": "#rrggbb" }, in file order.
// src/data/palette.ts stays the only place a color is typed.
// Usage: node scripts/export-palette.mjs [out.json]   (default: art/palette.json)
import { writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { hex, TOKENS } from '../src/data/palette.ts';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const out = process.argv[2] ?? join(ROOT, 'art', 'palette.json');
writeFileSync(out, `${JSON.stringify(Object.fromEntries(TOKENS.map((t) => [t, hex(t)])), null, 2)}\n`);
