import { assertStaged, waitForToasts, walk } from '../stage.mjs';
import { at } from './garden-day.mjs';

// The east plot, bought at the signpost, and the player about to hit an ember plant near its
// south-east corner: the bank, the shore and a node's bone outline (specs/wp/WP16).
export const scenario = {
  name: 'east-day',
  params: { seed: '10', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await waitForToasts(page);
    // A mudlet's hit would push the player off the path, so they are sent away, those of the new plot too.
    const noMudlets = () => page.ev('__game.state.creatures.length = 0');
    await noMudlets();
    await page.ev('__game.state.coins = 150');
    await walk(page, [at(5, 8), at(18, 8), at(18, 9), at(21, 9)], { target: 'signpost', command: { type: 'BuyPlot', plot: 1 } });
    await noMudlets();
    await walk(page, [at(40, 9), at(40, 10)]);
    // Just enough stick to turn to the plant on the right.
    await page.step(1, { moveX: 0.05 });
    await waitForToasts(page);
    const staged = await page.ev(`(({ phase, player, plots, nodes }) => ({
      phase,
      area: player.area,
      tile: [Math.floor(player.x / 16), Math.floor(player.y / 16)],
      eastOwned: plots[1].owned,
      swingTarget: nodes.find((n) => n.id === player.swingTarget)?.type ?? null,
    }))(__game.state)`);
    assertStaged(staged, {
      'area world': staged.area === 'world',
      'phase day': staged.phase === 'day',
      'tile 40,10': String(staged.tile) === '40,10',
      'the east plot': staged.eastOwned,
      'an ember plant as the swing target': staged.swingTarget === 'emberplant',
    });
    return { staged, measures: { frame: await page.snap(0, 0, 480, 270) } };
  },
};
