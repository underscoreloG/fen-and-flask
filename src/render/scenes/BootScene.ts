import Phaser from 'phaser';
import type { GameAudio } from '../../audio/audio';
import { buildFont } from '../font';
import { artFrames, loadArt } from '../sprites/art';
import { buildAtlas } from '../sprites/generate';

// Loads the sounds and the drawn art, turns the sprites and the font into textures, then shows the
// title, or starts a new game at once with ?skipTitle=1.
export class BootScene extends Phaser.Scene {
  private readonly skipTitle: boolean;
  private readonly audio: GameAudio;
  // False with ?art=0: code-drawn sprites only.
  private readonly art: boolean;

  constructor(skipTitle: boolean, audio: GameAudio, art: boolean) {
    super('boot');
    this.skipTitle = skipTitle;
    this.audio = audio;
    this.art = art;
  }

  preload(): void {
    this.audio.preload(this);
    loadArt(this, this.art);
  }

  create(): void {
    this.audio.start(this.game);
    buildAtlas(this, artFrames(this, this.art));
    buildFont(this);
    this.scene.start(this.skipTitle ? 'game' : 'title');
  }
}
