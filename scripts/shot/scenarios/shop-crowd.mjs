import { assertStaged, enterShop, stockTables, waitForToasts, walk } from '../stage.mjs';

// Every customer type and direction, the four reactions and the shop's toads, to judge the
// characters (specs/wp/WP15). No evening looks like this, so the customers are written into the state.
export const scenario = {
  name: 'shop-crowd',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await enterShop(page);
    await stockTables(page);
    await waitForToasts(page);
    await walk(page, [[9, 6], [9, 9]], { target: 'sign', command: { type: 'OpenStall' } });
    await walk(page, [[3, 9]], { faceUp: true, target: 'counter' });
    await page.ev(`(() => {
      const { shop, catalog } = __game.state;
      catalog.owned.push('counterToad', 'counterToad2', 'basketToad', 'basketToad2');
      const at = (tx, ty) => ({ x: (tx + 0.5) * 16, y: (24 + ty + 0.5) * 16 });
      const base = { path: [], shelf: 0, personal: 1, t: 0, item: 'tonic', price: 12, reaction: null, holding: false, spot: -1, waited: -1 };
      const types = ['traveller', 'courier', 'haggler', 'herbalist'];
      const reactions = ['delighted', 'happy', 'grumbling', 'refuses'];
      const looking = types.map((type, i) => ({ ...base, ...at([6, 9, 12, 13][i], 5), type, facing: 'up', mode: 'look', shelf: i, reaction: reactions[i] }));
      const waiting = types.map((type, i) => ({ ...base, ...at([3, 4, 8, 11][i], 7), type, facing: ['down', 'down', 'left', 'right'][i], mode: 'queued', holding: true, spot: i, waited: 0 }));
      const more = types.map((type, i) => ({ ...base, ...at([6, 7, 10, 12][i], 9), type, facing: ['right', 'left', 'down', 'down'][i], mode: 'queued', spot: i, waited: 0 }));
      shop.customersLeft = 0;
      shop.customers = [...looking, ...waiting, ...more].map((c, i) => ({ ...c, n: 100 + i }));
    })()`);
    await page.sleep(250);
    const measures = { frame: await page.snap(0, 0, 480, 270) };
    const staged = await page.ev(`(({ player, phase, shop }) => ({
      area: player.area,
      phase,
      types: [...new Set(shop.customers.map((c) => c.type))].sort(),
      reactions: shop.customers.filter((c) => c.mode === 'look').map((c) => c.reaction),
    }))(__game.state)`);
    assertStaged(staged, {
      'area shop': staged.area === 'shop',
      'phase evening': staged.phase === 'evening',
      'all 4 customer types': staged.types.length === 4,
      'all 4 reactions': new Set(staged.reactions).size === 4,
    });
    return { staged, measures };
  },
};
