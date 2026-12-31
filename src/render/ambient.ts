// Small things that drift in the light (specs/wp/WP13): motes in the window light, steam and embers
// over a brewing cauldron, fireflies on the marsh. Hand-rolled Images like fx.ts, in fixed pools.
// Render-only randomness is fine here.
import type Phaser from 'phaser';
import type { GameState } from '../core/state';
import { isCauldron, STATION_KINDS, STATION_STRUCTURES } from '../core/stations';
import { plotRect, type Rect } from '../core/world';
import { LIGHTING, type TrailDef } from '../data/lighting';
import { PALETTE } from '../data/palette';
import { TUNING } from '../data/tuning';
import { shaftEdges, WHITE } from './light';
import type { LightPlan } from './lightPlan';

const CAULDRONS = STATION_KINDS.filter(isCauldron);
const AT = LIGHTING.at;

const rand = (min: number, max: number): number => min + Math.random() * (max - min);

function speck(scene: Phaser.Scene, depth: number, size: number): Phaser.GameObjects.Image {
  return scene.add.image(0, 0, WHITE).setOrigin(0, 0).setDisplaySize(size, size).setDepth(depth).setVisible(false);
}

// The particles of one source. They take turns: each is born once per round, everyMs after the one
// before it. spawn places a newborn at the source.
class Trail {
  private readonly parts: { img: Phaser.GameObjects.Image; age: number }[];
  private readonly def: TrailDef;
  private readonly spawn: (img: Phaser.GameObjects.Image) => void;
  private readonly roundMs: number;
  private running = false;

  constructor(scene: Phaser.Scene, depth: number, def: TrailDef, spawn: (img: Phaser.GameObjects.Image) => void) {
    this.def = def;
    this.spawn = spawn;
    this.parts = Array.from({ length: Math.ceil(def.lifeMs / def.everyMs) }, () => ({ img: speck(scene, depth, def.size), age: 0 }));
    this.roundMs = this.parts.length * def.everyMs;
  }

  update(on: boolean, dtMs: number, tint: number): void {
    if (!on) {
      if (this.running) for (const p of this.parts) p.img.setVisible(false);
      this.running = false;
      return;
    }
    const { everyMs, lifeMs, vx, vy, alpha, fade } = this.def;
    // A negative age is a wait before the first birth.
    if (!this.running) this.parts.forEach((p, i) => (p.age = -i * everyMs));
    const started = !this.running;
    this.running = true;
    for (const p of this.parts) {
      const before = p.age;
      p.age += dtMs;
      const reborn = p.age >= this.roundMs;
      if (reborn) p.age %= this.roundMs;
      if (reborn || (p.age >= 0 && (before < 0 || started))) this.spawn(p.img);
      const t = p.age / lifeMs;
      p.img.setVisible(t >= 0 && t < 1);
      if (!p.img.visible) continue;
      p.img.setTint(tint);
      p.img.x += (vx * dtMs) / 1000;
      p.img.y += (vy * dtMs) / 1000;
      p.img.setAlpha(alpha * (fade === 'none' ? 1 : fade === 'out' ? 1 - t : Math.sin(Math.PI * t)));
    }
  }
}

interface Firefly {
  img: Phaser.GameObjects.Image;
  home: Rect;
  vx: number;
  vy: number;
  turnMs: number;
  blink: number;
}

export class Ambient {
  private readonly scene: Phaser.Scene;
  private readonly depth: number;
  // One trail per shaft of the plan, made when the shop is first lit.
  private readonly motes: Trail[] = [];
  private readonly steam: Trail[];
  private readonly embers: Trail[];
  private readonly flies: Firefly[];
  private plan: LightPlan | null = null;
  private on = false;
  private flying = false;

  constructor(scene: Phaser.Scene, topDepth: number) {
    this.scene = scene;
    this.depth = topDepth + LIGHTING.depth.particles;
    const { steam, embers } = LIGHTING;
    const pots = CAULDRONS.map((kind) => STATION_STRUCTURES[kind]);
    this.steam = pots.map(
      (s) => new Trail(scene, this.depth, steam, (img) => img.setPosition(s.x + AT.cauldron.x - steam.size / 2 + rand(-steam.jitter, steam.jitter), s.y - steam.lift)),
    );
    this.embers = pots.map(
      (s) => new Trail(scene, this.depth, embers, (img) => img.setPosition(s.x + AT.cauldron.x + rand(-embers.jitter, embers.jitter), s.y + AT.cauldron.y)),
    );
    const { count, size, colour, blinkMs } = LIGHTING.fireflies;
    this.flies = Array.from({ length: count }, () => ({
      img: speck(scene, this.depth, size).setTint(PALETTE[colour]),
      home: { x0: 0, y0: 0, x1: 0, y1: 0 },
      vx: 0,
      vy: 0,
      turnMs: 0,
      blink: rand(0, blinkMs),
    }));
  }

  update(plan: LightPlan, state: GameState, dtMs: number): void {
    // Once everything is hidden, a pass that is off has nothing to do.
    if (!plan.on && !this.on) return;
    this.on = plan.on;
    this.plan = plan;
    const indoors = plan.on && state.player.area === 'shop';
    for (let i = this.motes.length; i < plan.shafts.length; i++) this.motes.push(new Trail(this.scene, this.depth, LIGHTING.motes, (img) => this.inShaft(img, i)));
    for (let i = 0; i < this.motes.length; i++) {
      const shaft = plan.shafts[i];
      this.motes[i]!.update(shaft !== undefined, dtMs, shaft ? PALETTE[shaft.colour] : 0);
    }
    for (let i = 0; i < CAULDRONS.length; i++) {
      const brewing = indoors && state.stations[CAULDRONS[i]!] !== null;
      this.steam[i]!.update(brewing, dtMs, PALETTE[LIGHTING.steam.colour]);
      this.embers[i]!.update(brewing, dtMs, PALETTE[LIGHTING.embers.colour]);
    }
    this.fly(plan.on && !indoors, state, dtMs);
  }

  private inShaft(img: Phaser.GameObjects.Image, i: number): void {
    const shaft = this.plan!.shafts[i]!;
    const py = rand(0, LIGHTING.shaft.h - 1);
    const [left, right] = shaftEdges(py);
    img.setPosition(shaft.x - LIGHTING.shaft.originX + rand(left, right), shaft.y + py);
  }

  private fly(on: boolean, state: GameState, dtMs: number): void {
    if (on && !this.flying) this.release(state);
    if (!on && this.flying) for (const f of this.flies) f.img.setVisible(false);
    this.flying = on;
    if (!on) return;
    const { size, speed, turnMs, blinkMs, blinkOn } = LIGHTING.fireflies;
    for (const f of this.flies) {
      const { img, home } = f;
      f.turnMs -= dtMs;
      if (f.turnMs <= 0) {
        const a = rand(0, Math.PI * 2);
        f.vx = Math.cos(a) * speed;
        f.vy = Math.sin(a) * speed;
        f.turnMs = rand(turnMs / 2, turnMs);
      }
      img.x = Math.min(home.x1 - size, Math.max(home.x0, img.x + (f.vx * dtMs) / 1000));
      img.y = Math.min(home.y1 - size, Math.max(home.y0, img.y + (f.vy * dtMs) / 1000));
      f.blink = (f.blink + dtMs) % blinkMs;
      img.setVisible(f.blink < blinkMs * blinkOn);
    }
  }

  // Each evening every firefly gets a place on one of the owned plots, and stays on that plot.
  private release(state: GameState): void {
    const plots = state.plots.filter((p) => p.owned).map((p) => plotRect(p.gx, p.gy, TUNING.world.plotH));
    this.flies.forEach((f, i) => {
      f.home = plots[i % plots.length]!;
      f.img.setPosition(rand(f.home.x0, f.home.x1), rand(f.home.y0, f.home.y1));
    });
  }
}
