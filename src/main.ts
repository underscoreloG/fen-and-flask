import Phaser from 'phaser';
import { GameAudio } from './audio/audio';
import { hex } from './data/palette';
import { TUNING } from './data/tuning';
import { installDebug, readParams } from './debug/debug';
import { BootScene } from './render/scenes/BootScene';
import { GameScene } from './render/scenes/GameScene';
import { TitleScene } from './render/scenes/TitleScene';
import { UIScene } from './render/scenes/UIScene';
import { createDeviceReader } from './input/devices';
import { createSession } from './input/session';

const { viewW, viewH } = TUNING.render;

const params = readParams(window.location.search, import.meta.env.DEV);
// Outside core, so a fresh random seed is fine here; ?seed pins it.
const seed = params.seed ?? Math.floor(Math.random() * 2 ** 32);
const session = createSession({
  seed,
  debug: params.debug,
  speed: params.speed,
  nosave: params.nosave,
  autoplay: params.autoplay,
});

document.body.style.background = hex('ink');

const audio = new GameAudio(params.nosave);

// One keyboard and pad reader for the page: title and world share it, so a key held across the
// scene switch keeps its held state.
const reader = createDeviceReader(window);

// Fill the window (keeping 16:9). A whole-number zoom keeps every pixel the same size, so it is
// used when it already covers most of the window; otherwise the view is stretched to fit, on a
// whole number of screen pixels.
const INTEGER_ZOOM_MIN_COVER = 0.92;
function fitZoom(): number {
  const fit = Math.min(window.innerWidth / viewW, window.innerHeight / viewH);
  const whole = Math.floor(fit);
  if (whole >= 1 && whole / fit >= INTEGER_ZOOM_MIN_COVER) return whole;
  return Math.max(1, Math.floor(viewW * fit)) / viewW;
}

const game = new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  width: viewW,
  height: viewH,
  backgroundColor: hex('deepwater'),
  pixelArt: true,
  roundPixels: true,
  banner: false,
  scale: { mode: Phaser.Scale.NONE, zoom: fitZoom() },
  scene: [
    new BootScene(params.skipTitle, audio, params.art),
    new TitleScene(session, reader, audio),
    new GameScene(session, reader, params.light),
    new UIScene(session, audio, params.light),
  ],
});

window.addEventListener('resize', () => game.scale.setZoom(fitZoom()));

let debugTime = 0;
let drawn = false;
if (params.debug) {
  game.events.on(Phaser.Core.Events.POST_RENDER, () => {
    drawn ||= game.scene.isActive('title') || game.scene.isActive('game');
  });
  installDebug(session, window, {
    runFrames(n) {
      for (let i = 0; i < n; i++) {
        debugTime = Math.max(debugTime, performance.now()) + 1000 / 60;
        game.loop.step(debugTime);
      }
    },
    renderer: () => (game.renderer.type === Phaser.WEBGL ? 'webgl' : 'canvas'),
    fps: () => game.loop.actualFps,
    ready: () => drawn,
    grab: (x, y, w, h) =>
      new Promise((done, failed) => {
        // Phaser would throw on an empty region in every frame from here on.
        if (!(x >= 0 && y >= 0 && w >= 1 && h >= 1 && x + w <= viewW && y + h <= viewH)) {
          throw new Error(`${w}x${h} at ${x},${y} is not inside the view`);
        }
        game.renderer.snapshotArea(x, y, w, h, (image) => {
          if (image instanceof HTMLImageElement) done(image);
          else failed(new Error(`no snapshot of ${w}x${h} at ${x},${y}`));
        });
      }),
  });
}
