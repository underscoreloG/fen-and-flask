// Finds, launches and always cleans up the headless browser. A browser process belongs to a run
// when its executable is a browser and its command line names the run's profile folder: the first
// test keeps process-listing tools out, the second keeps the user's own windows out.
import { execFile, spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync } from 'node:fs';
import { rm } from 'node:fs/promises';
import { createServer } from 'node:net';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { promisify } from 'node:util';
import { connect, sleep } from './cdp.mjs';

const run = promisify(execFile);

const PREFIX = 'fenflask-shot-';
const START_TIMEOUT_MS = 15_000;
const EXIT_WAIT_MS = 5_000;
const WINDOWS = process.platform === 'win32';

const INSTALLED = {
  // Chrome first: the pages of a headless Edge show up in the Alt+Tab list of Windows 11.
  win32: [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  ],
  darwin: [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  ],
  linux: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'],
};

// The browser's path, or null.
export function findBrowser() {
  const own = process.env.SHOT_BROWSER;
  if (own) return existsSync(own) ? own : null;
  return (INSTALLED[process.platform] ?? INSTALLED.linux).find((p) => existsSync(p)) ?? null;
}

// The pids of the browser processes that use this profile folder. They are matched on the folder's
// name: it is unique (pid + random part) and plain ASCII, while the path before it may hold accents
// or a short 8.3 form. An earlier run may have used another browser, so every known exe name counts.
// A failed query throws: it must never read as "none left".
async function processesOf(browser, folder) {
  if (WINDOWS) {
    const script = [
      "$ErrorActionPreference = 'Stop'",
      'Get-CimInstance Win32_Process |',
      '  Where-Object { $env:SHOT_EXES.Split(",") -contains $_.Name -and $_.CommandLine -and $_.CommandLine.Contains($env:SHOT_FOLDER) } |',
      '  ForEach-Object { $_.ProcessId }',
    ].join('\n');
    const { stdout } = await run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script], {
      windowsHide: true,
      env: { ...process.env, SHOT_EXES: [browser, ...INSTALLED.win32].map((p) => basename(p)).join(), SHOT_FOLDER: folder },
    });
    return stdout.split(/\s+/).filter(Boolean).map(Number);
  }
  // The command a browser runs under may differ from the path that started it (a wrapper script).
  const { stdout } = await run('ps', ['-axww', '-o', 'pid=,command='], { maxBuffer: 2 ** 26 });
  return stdout
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line.includes(folder) && (/chrom|edge/i.test(line.split(' --')[0]) || line.includes(basename(browser))))
    .map((line) => Number.parseInt(line, 10));
}

// Kills what still uses the folder, deletes it, then counts what is still running.
async function removeProfile(browser, dir) {
  const folder = basename(dir);
  let left = await processesOf(browser, folder);
  for (let i = 0; i < 5 && left.length > 0; i++) {
    for (const pid of left) {
      try {
        process.kill(pid, 'SIGKILL');
      } catch {
        // Gone by itself since the listing.
      }
    }
    await sleep(300);
    left = await processesOf(browser, folder);
  }
  try {
    // Windows keeps files locked for a moment after the browser is gone.
    await rm(dir, { recursive: true, force: true, maxRetries: 20, retryDelay: 200 });
  } catch (e) {
    console.error(`could not delete ${dir}: ${e.message}`);
  }
  return (await processesOf(browser, folder)).length;
}

function isRunning(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (e) {
    return e.code !== 'ESRCH';
  }
}

// Cleans up after runs whose node process was killed from outside, where no `finally` ran.
export async function sweep(browser) {
  for (const name of readdirSync(tmpdir())) {
    const pid = name.startsWith(PREFIX) ? Number.parseInt(name.slice(PREFIX.length), 10) : NaN;
    if (Number.isNaN(pid) || isRunning(pid)) continue;
    const left = await removeProfile(browser, join(tmpdir(), name));
    console.log(`swept an earlier run: ${name}${left > 0 ? ` (${left} processes would not stop)` : ''}`);
  }
}

const freePort = () =>
  new Promise((done, failed) => {
    const probe = createServer();
    probe.once('error', failed);
    probe.listen(0, '127.0.0.1', () => {
      const { port } = probe.address();
      probe.close(() => done(port));
    });
  });

// The DevTools address of whatever browser answers on the port, or null.
async function devToolsAt(port) {
  try {
    const res = await fetch(`http://127.0.0.1:${port}/json/version`, { signal: AbortSignal.timeout(1000) });
    return (await res.json()).webSocketDebuggerUrl ?? null;
  } catch {
    return null;
  }
}

// Returns at once, so a caller can always reach close(); ready resolves to the DevTools client.
export function launch(browser) {
  // Absolute: with a relative path Edge shows an error dialog on the desktop.
  const dir = mkdtempSync(join(tmpdir(), `${PREFIX}${process.pid}-`));
  const flags = [
    '--headless=new',
    `--user-data-dir=${dir}`,
    '--window-size=960,540',
    '--hide-scrollbars',
    '--mute-audio',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
  ];
  let child = null;
  let client = null;
  let closing = null;

  const start = async () => {
    let port = await freePort();
    // Never attach to a browser this run did not start.
    while (await devToolsAt(port)) port = await freePort();
    if (closing) throw new Error('closed before the browser started');
    child = spawn(browser, [...flags, `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
    let failure = null;
    child.once('error', (e) => (failure = e));
    // The launched process may hand over to another one and exit, so its exit says nothing.
    for (const end = Date.now() + START_TIMEOUT_MS; Date.now() < end && !failure && !closing; await sleep(100)) {
      const url = await devToolsAt(port);
      if (url) return (client = await connect(url));
    }
    throw failure ?? new Error(`${browser} did not open its DevTools port`);
  };

  const stop = async () => {
    if (client) {
      const exited = child.exitCode === null ? new Promise((done) => child.once('exit', done)) : null;
      const answered = client.send('Browser.close').catch(() => {});
      await Promise.race([exited ?? answered, sleep(EXIT_WAIT_MS)]);
    }
    client?.close();
    return removeProfile(browser, dir);
  };

  return {
    dir,
    // For the report: without the parts that change on every run.
    flags: flags.filter((f) => !f.startsWith('--user-data-dir')),
    ready: start(),
    // Resolves to the number of processes left behind.
    close: () => (closing ??= stop()),
  };
}
