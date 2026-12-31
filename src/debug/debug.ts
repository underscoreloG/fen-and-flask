// Debug surface (SPEC section 5): query params and window.__game.
import { setPhase } from '../core/clock';
import { neutralFrame, type Command, type Frame } from '../core/commands';
import type { GameEvent } from '../core/events';
import { addItem, type GameState, type Phase } from '../core/state';
import { step } from '../core/step';
import { ITEM_IDS, type ItemId } from '../data/content';
import { TUNING } from '../data/tuning';
import { APP_VERSION } from '../data/version';
import { deliver, queueCommand } from '../input/input';
import { stepBot, type Session } from '../input/session';

export interface Params {
  debug: boolean;
  seed: number | null;
  skipTitle: boolean;
  nosave: boolean;
  autoplay: boolean;
  speed: number;
  // ?light=0 turns the light pass off, with or without debug.
  light: boolean;
  // ?art=0 ignores the drawn art (public/art/), with or without debug.
  art: boolean;
}

export function readParams(search: string, dev: boolean): Params {
  const q = new URLSearchParams(search);
  const flag = (k: string): boolean => q.get(k) === '1';
  const debug = dev || flag('debug');
  const seedRaw = q.get('seed');
  const seed = seedRaw !== null && /^\d+$/.test(seedRaw) ? Number(seedRaw) >>> 0 : null;
  const speedRaw = Number.parseInt(q.get('speed') ?? '1', 10);
  const speed = debug && Number.isFinite(speedRaw) ? Math.max(1, Math.min(TUNING.sim.maxSpeed, speedRaw)) : 1;
  return { debug, seed, skipTitle: flag('skipTitle'), nosave: flag('nosave'), autoplay: flag('autoplay'), speed, light: q.get('light') !== '0', art: q.get('art') !== '0' };
}

export interface DebugApi {
  readonly state: GameState;
  step(n?: number, frame?: Partial<Frame>): GameEvent[];
  cmd(command: Command): void;
  give(itemId: ItemId, n: number): void;
  setPhase(p: Phase): void;
  bot(on: boolean): void;
  frames(n?: number): void;
  readonly version: string;
  readonly renderer: 'webgl' | 'canvas';
  fps(): number;
  // True once the title or the game scene has been drawn (window.__game exists before that).
  ready(): boolean;
  // Mean color, 0-255 per channel, of a canvas region in internal pixels.
  snap(x: number, y: number, w: number, h: number): Promise<Rgb>;
}

export interface Rgb {
  r: number;
  g: number;
  b: number;
}

// What the debug surface needs from the running Phaser game; main.ts provides it.
export interface DebugView {
  // Drives n render frames by hand: a hidden browser pane throttles requestAnimationFrame, so UI
  // flows (panels, fades, key presses) cannot be checked through the live loop there.
  runFrames(n: number): void;
  renderer(): 'webgl' | 'canvas';
  fps(): number;
  ready(): boolean;
  // One region of the next rendered frame, as an image.
  grab(x: number, y: number, w: number, h: number): Promise<HTMLImageElement>;
}

function meanColor(image: HTMLImageElement): Rgb {
  const canvas = document.createElement('canvas');
  canvas.width = image.width;
  canvas.height = image.height;
  const ctx = canvas.getContext('2d')!;
  ctx.drawImage(image, 0, 0);
  const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const sum = [0, 0, 0];
  data.forEach((v, i) => {
    if (i % 4 < 3) sum[i % 4]! += v;
  });
  const [r, g, b] = sum.map((v) => (v * 4) / data.length);
  return { r: r!, g: g!, b: b! };
}

export function installDebug(session: Session, target: Window, view: DebugView): DebugApi {
  // Phaser keeps one pending snapshot at a time: each snap waits for the one before.
  let lastSnap: Promise<unknown> = Promise.resolve();
  const api: DebugApi = {
    get state() {
      return session.state;
    },
    // Holds the frame for n ticks; swing, interact and commands (plus queued cmd()s) land on
    // the first tick only. Without a frame while the bot drives, each tick gets its botFrame.
    step(n = 1, frame?: Partial<Frame>) {
      if (frame === undefined && session.botOn) {
        const ev = stepBot(session, n);
        session.events.push(...ev);
        return ev;
      }
      frame ??= {};
      const f: Frame = { ...neutralFrame(), ...frame };
      f.commands = [...session.latch.commands, ...(frame.commands ?? [])];
      const events: GameEvent[] = [];
      session.latch = deliver(f, session.latch, n, (tf) => {
        events.push(...step(session.state, tf));
      });
      session.events.push(...events);
      return events;
    },
    cmd(command) {
      session.latch = queueCommand(session.latch, command);
    },
    give(itemId, n) {
      if (!ITEM_IDS.includes(itemId)) throw new Error(`unknown item ${String(itemId)}`);
      addItem(session.state, itemId, n);
    },
    // Applied at once; its events (eveningStarted) reach the renderer with the next drain.
    setPhase(p) {
      session.events.push(...setPhase(session.state, p));
    },
    // The bot drives the live loop (and step(n) without a frame); the UI then ignores uiRequests.
    bot(on) {
      session.botOn = on;
    },
    frames(n = 1) {
      view.runFrames(n);
    },
    version: APP_VERSION,
    get renderer() {
      return view.renderer();
    },
    fps: () => Math.round(view.fps() * 10) / 10,
    ready: () => view.ready(),
    snap(x, y, w, h) {
      const mean = lastSnap.then(() => view.grab(x, y, w, h)).then(meanColor);
      // A failed one must not block those after it.
      lastSnap = mean.catch(() => {});
      return mean;
    },
  };
  (target as unknown as { __game: DebugApi }).__game = api;
  return api;
}
