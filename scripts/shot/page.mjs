// The page object handed to scenarios: one browser tab on the served game.
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { sleep } from './cdp.mjs';

const READY_TIMEOUT_MS = 15_000;
// The window the game is drawn for: zoom 2 of its 480x270 view.
export const WIDTH = 960;
export const HEIGHT = 540;

// name -> [code, windowsVirtualKeyCode]
const KEYS = {
  ArrowUp: ['ArrowUp', 38],
  ArrowDown: ['ArrowDown', 40],
  ArrowLeft: ['ArrowLeft', 37],
  ArrowRight: ['ArrowRight', 39],
  c: ['KeyC', 67],
  x: ['KeyX', 88],
  v: ['KeyV', 86],
  m: ['KeyM', 77],
  Enter: ['Enter', 13],
  Escape: ['Escape', 27],
  F2: ['F2', 113],
};

// extraParams (the CLI's --param) win over a scenario's own.
export async function openPage(client, baseUrl, extraParams) {
  const { targetId } = await client.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await client.send('Target.attachToTarget', { targetId, flatten: true });
  const cdp = (method, params) => client.send(method, params, sessionId);

  let errors = [];
  const onEvent = (m) => {
    if (m.sessionId !== sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') {
      const e = m.params.exceptionDetails;
      errors.push(e.exception?.description ?? e.text);
    } else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      const text = m.params.args.map((a) => a.value ?? a.description ?? a.type).join(' ');
      if (!text.includes('AudioContext was not allowed to start')) errors.push(text);
    }
  };
  client.onEvent(onEvent);
  await cdp('Runtime.enable');
  await cdp('Page.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false });

  const page = {
    sleep,
    async goto(params) {
      errors = [];
      const query = new URLSearchParams({ ...params, ...extraParams, debug: '1', nosave: '1' });
      const { errorText } = await cdp('Page.navigate', { url: `${baseUrl}/index.html?${query}` });
      if (errorText) throw new Error(`the page did not load: ${errorText}`);
      for (const end = Date.now() + READY_TIMEOUT_MS; Date.now() < end; await sleep(100)) {
        if (await page.ev('Boolean(window.__game && __game.ready())')) return;
      }
      throw new Error(`the game drew nothing within ${READY_TIMEOUT_MS / 1000} s; console errors: ${JSON.stringify(errors)}`);
    },
    async ev(js) {
      const { result, exceptionDetails: e } = await cdp('Runtime.evaluate', { expression: js, awaitPromise: true, returnByValue: true });
      if (e) throw new Error(`in the page: ${e.exception?.description ?? e.text}`);
      return result.value;
    },
    async key(name, holdMs = 60) {
      if (!KEYS[name]) throw new Error(`unknown key ${name}`);
      const [code, windowsVirtualKeyCode] = KEYS[name];
      await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: name, code, windowsVirtualKeyCode });
      await sleep(holdMs);
      await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: name, code, windowsVirtualKeyCode });
    },
    step: (n, frame) => page.ev(`__game.step(${[n, frame].filter((a) => a !== undefined).map((a) => JSON.stringify(a)).join(', ')})`),
    frames: (n) => page.ev(`__game.frames(${n})`),
    snap: (x, y, w, h) => page.ev(`__game.snap(${x}, ${y}, ${w}, ${h})`),
    async shot(file) {
      const box = await page.ev('(({ x, y, width, height }) => ({ x, y, width, height }))(document.querySelector("canvas").getBoundingClientRect())');
      if (box.width !== WIDTH || box.height !== HEIGHT) throw new Error(`the canvas is ${box.width}x${box.height}, not ${WIDTH}x${HEIGHT}`);
      const { data } = await cdp('Page.captureScreenshot', { format: 'png', clip: { ...box, scale: 1 } });
      mkdirSync(dirname(file), { recursive: true });
      writeFileSync(file, Buffer.from(data, 'base64'));
    },
    consoleErrors: () => [...errors],
  };

  return {
    page,
    async close() {
      client.offEvent(onEvent);
      await client.send('Target.closeTarget', { targetId });
    },
  };
}
