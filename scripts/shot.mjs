// Screenshots of staged scenes of the built game, in a headless browser (specs/wp/WP12).
// Usage: npm run shot -- <scenario|all> [--out <png>] [--no-build] [--allow-canvas] [--param key=value]...
// Exit codes: 0 all ok, 1 a scenario failed or bad arguments, 2 no browser, 3 processes left behind.
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { findBrowser, launch, sweep } from './shot/browser.mjs';
import { withTimeout } from './shot/cdp.mjs';
import { HEIGHT, openPage, WIDTH } from './shot/page.mjs';
import { serve } from './shot/serve.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const DIST = join(ROOT, 'dist');
const SHOTS = join(ROOT, 'art', 'shots');
const REPORT = join(SHOTS, 'report.json');
const SCENARIOS = join(ROOT, 'scripts', 'shot', 'scenarios');
const SCENARIO_TIMEOUT_MS = 45_000;

const NAMES = readdirSync(SCENARIOS)
  .filter((f) => f.endsWith('.mjs'))
  .map((f) => f.slice(0, -'.mjs'.length));

function readArgs() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      out: { type: 'string' },
      'no-build': { type: 'boolean', default: false },
      'allow-canvas': { type: 'boolean', default: false },
      param: { type: 'string', multiple: true, default: [] },
    },
  });
  const names = positionals[0] === 'all' ? NAMES : positionals;
  if (positionals.length !== 1 || !names.every((n) => NAMES.includes(n))) {
    throw new Error(`usage: npm run shot -- <scenario|all>; unknown or missing scenario "${positionals.join(' ')}"\nscenarios: ${NAMES.join(', ')}`);
  }
  if (values.out && names.length > 1) throw new Error('--out takes one scenario, not all');
  const extra = values.param.map((p) => /^([^=]+)=(.*)$/.exec(p)?.slice(1) ?? [p, null]);
  const bad = extra.find(([, value]) => value === null);
  if (bad) throw new Error(`--param wants key=value, got "${bad[0]}"`);
  return { names, out: values.out, build: !values['no-build'], allowCanvas: values['allow-canvas'], extra };
}

function buildGame() {
  const vite = join(ROOT, 'node_modules', 'vite', 'bin', 'vite.js');
  const { status } = spawnSync(process.execPath, [vite, 'build', '--base=./', '--logLevel=warn'], { cwd: ROOT, stdio: 'inherit', windowsHide: true });
  if (status !== 0) throw new Error('vite build failed');
}

// One scenario in its own tab. Returns its report entry; a failure is printed and never thrown.
async function runScenario(client, baseUrl, name, args) {
  const started = Date.now();
  const suffix = args.extra.map(([k, v]) => `.${k}-${v}`.replace(/[^\w.-]/g, '_')).join('');
  const file = args.out ? resolve(args.out) : join(SHOTS, `${name}${suffix}.png`);
  const params = Object.fromEntries(args.extra);
  const entry = { name, params, ok: false, version: null, renderer: null, fps: null, staged: null, measures: null, consoleErrors: [], ms: 0 };
  let tab = null;
  let error = null;

  const play = async () => {
    // A failed run must not leave an older picture that looks like its result.
    if (!args.out) rmSync(file, { force: true });
    const { scenario } = await import(`./shot/scenarios/${name}.mjs`);
    entry.params = { ...scenario.params, ...params };
    tab = await openPage(client, baseUrl, params);
    const { page } = tab;
    const { staged, measures } = await scenario.run(page);
    Object.assign(entry, { staged, measures });
    Object.assign(entry, await page.ev('({ version: __game.version, renderer: __game.renderer, fps: __game.fps() })'));
    if (entry.renderer !== 'webgl' && !args.allowCanvas) throw new Error(`the renderer is ${entry.renderer}, not webgl (--allow-canvas accepts it)`);
    await page.shot(file);
    if (page.consoleErrors().length > 0) throw new Error(`console errors: ${page.consoleErrors().join(' | ')}`);
    entry.ok = true;
  };
  try {
    await withTimeout(play(), SCENARIO_TIMEOUT_MS, `scenario ${name}`);
  } catch (e) {
    entry.ok = false;
    error = e;
  }
  if (tab) {
    entry.consoleErrors = tab.page.consoleErrors();
    await tab.close().catch(() => {});
  }
  entry.ms = Date.now() - started;
  if (error) console.log(`FAIL ${name}: ${error.message}`);
  else console.log(`ok ${name} ${WIDTH}x${HEIGHT} ${entry.renderer} ${(entry.ms / 1000).toFixed(1)}s`);
  return entry;
}

// Merges into the report on disk: other scenarios and other params keep their entries.
function writeReport(entries, extra, run) {
  const report = existsSync(REPORT) ? JSON.parse(readFileSync(REPORT, 'utf8')) : {};
  const query = extra.map(([k, v]) => `${k}=${v}`).join('&');
  for (const e of entries) report[query ? `${e.name}?${query}` : e.name] = e;
  report.run = run;
  // Through a rename, so a killed run never leaves half a file.
  writeFileSync(`${REPORT}.tmp`, `${JSON.stringify(report, null, 2)}\n`);
  renameSync(`${REPORT}.tmp`, REPORT);
}

async function main() {
  const args = readArgs();
  const browser = findBrowser();
  if (!browser) {
    console.error(`no browser found${process.env.SHOT_BROWSER ? ` at SHOT_BROWSER (${process.env.SHOT_BROWSER})` : ''}; set SHOT_BROWSER to the absolute path of Edge, Chrome or Chromium`);
    return 2;
  }
  await sweep(browser);
  if (args.build) buildGame();
  if (!existsSync(join(DIST, 'index.html'))) throw new Error('dist/ holds no build; run without --no-build');

  const server = await serve(DIST);
  const headless = launch(browser);
  for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => headless.close().finally(() => process.exit(1)));
  const entries = [];
  let failed = false;
  let leftover = null;
  try {
    const client = await headless.ready;
    for (const name of args.names) entries.push(await runScenario(client, server.url, name, args));
  } catch (e) {
    console.error(e.message);
    failed = true;
  } finally {
    try {
      leftover = await headless.close();
    } catch (e) {
      console.error(`cleanup failed: ${e.message}`);
    }
    server.close();
  }
  writeReport(entries, args.extra, { browser, flags: headless.flags, leftover });
  console.log(`leftover headless processes: ${leftover ?? 'unknown'}`);
  if (leftover !== 0) return 3;
  return failed || entries.some((e) => !e.ok) ? 1 : 0;
}

try {
  process.exitCode = await main();
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
}
