import { assertStaged, waitForToasts } from '../stage.mjs';

// Outdoors by day: the player next to mudlets and the garden toad (specs/wp/WP15).
export const scenario = {
  name: 'world-creatures',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await waitForToasts(page);
    const staged = await page.ev(`(() => {
      const { player, creatures, catalog } = __game.state;
      catalog.owned.push('gardenToad');
      creatures.slice(0, 2).forEach((c, i) => Object.assign(c, { x: player.x + 40 + i * 24, y: player.y + 8, mode: 'idle', timer: 600, stun: 0 }));
      return { area: player.area, creatures: creatures.length, toad: catalog.owned.includes('gardenToad') };
    })()`);
    await page.sleep(200);
    assertStaged(staged, { 'area world': staged.area === 'world', 'at least 2 mudlets': staged.creatures >= 2, 'the garden toad': staged.toad });
    return { staged, measures: { frame: await page.snap(0, 0, 480, 270) } };
  },
};
