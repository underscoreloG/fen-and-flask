// Rebuilds the drawn art: art/palette.json, then public/art/ through art/build.py (art/README.md).
// Usage: npm run art [-- --check]   --check builds into a temp folder and compares, changing nothing.
// Exit codes: 0 ok, 1 the build failed or a built file differs, 2 no Python set up.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ART = join(ROOT, 'art');
const PALETTE = join(ART, 'palette.json');
const BUILT = join(ROOT, 'public', 'art');

function findPython() {
  const venv = join(ART, '.venv');
  const candidates = process.env.ART_PYTHON ? [process.env.ART_PYTHON] : [join(venv, 'Scripts', 'python.exe'), join(venv, 'bin', 'python')];
  return candidates.find((p) => existsSync(p));
}

// No shell in between, so a path with spaces or accents arrives as it is.
const run = (cmd, args) => spawnSync(cmd, args, { cwd: ROOT, stdio: 'inherit', windowsHide: true }).status === 0;

const build = (python, palette, out, preview) =>
  run(process.execPath, [join(ROOT, 'scripts', 'export-palette.mjs'), palette]) &&
  run(python, ['-B', join(ART, 'build.py'), '--palette', palette, '--out', out, ...(preview ? ['--preview', preview] : [])]);

// A checkout may have turned the line ends of a JSON file into CRLF; that is not a difference.
const content = (file) => (file.endsWith('.json') ? readFileSync(file, 'utf8').replaceAll('\r\n', '\n') : readFileSync(file).toString('base64'));
const same = (a, b) => existsSync(a) && existsSync(b) && content(a) === content(b);

function check(python) {
  const tmp = mkdtempSync(join(tmpdir(), 'fen-art-'));
  try {
    const out = join(tmp, 'art');
    const palette = join(tmp, 'palette.json');
    if (!build(python, palette, out)) return 1;
    const names = [...new Set([...readdirSync(out), ...(existsSync(BUILT) ? readdirSync(BUILT) : [])])].sort();
    const pairs = [['art/palette.json', PALETTE, palette], ...names.map((n) => [`public/art/${n}`, join(BUILT, n), join(out, n)])];
    const stale = pairs.filter(([, committed, built]) => !same(committed, built)).map(([name]) => name);
    if (stale.length > 0) {
      console.error(`art --check: not what the sources build: ${stale.join(', ')}; run npm run art`);
      return 1;
    }
    console.log(`art --check: ${pairs.length} files are up to date`);
    return 0;
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

function main() {
  const args = process.argv.slice(2);
  if (args.some((a) => a !== '--check')) {
    console.error('usage: npm run art [-- --check]');
    return 1;
  }
  const python = findPython();
  if (!python) {
    if (process.env.ART_PYTHON) console.error(`art: ART_PYTHON points at ${process.env.ART_PYTHON}, which does not exist`);
    const win = process.platform === 'win32';
    console.error('art: no Python with Pillow. Set it up once:');
    console.error(win ? '  py -3.12 -m venv art/.venv' : '  python3.12 -m venv art/.venv');
    console.error(`  ${win ? 'art/.venv/Scripts/python' : 'art/.venv/bin/python'} -m pip install -r art/requirements.txt`);
    return 2;
  }
  if (args.includes('--check')) return check(python);
  return build(python, PALETTE, BUILT, join(ART, 'out', 'preview')) ? 0 : 1;
}

process.exitCode = main();
