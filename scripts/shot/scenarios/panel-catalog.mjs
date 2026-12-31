import { assertStaged, enterShop, waitForToasts, walk } from '../stage.mjs';

export const scenario = {
  name: 'panel-catalog',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await enterShop(page);
    await walk(page, [[7, 9], [12, 9]], { target: 'catalog' });
    await waitForToasts(page);
    await page.key('c');
    await page.sleep(200);
    // An open panel pauses the sim: that is how it shows in the state.
    const staged = await page.ev(`(async () => {
      const { state } = __game;
      const { tick } = state;
      await new Promise((done) => setTimeout(done, 300));
      return { area: state.player.area, target: state.player.interactTarget, panelOpen: state.tick === tick };
    })()`);
    assertStaged(staged, { 'area shop': staged.area === 'shop', 'the catalog as target': staged.target === 'catalog', 'an open panel': staged.panelOpen });
    return { staged, measures: {} };
  },
};
