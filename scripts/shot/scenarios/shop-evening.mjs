import { assertStaged, enterShop, shopState, stockTables, waitForToasts, walk } from '../stage.mjs';

export const scenario = {
  name: 'shop-evening',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await enterShop(page);
    await stockTables(page);
    // Before opening: customers would walk on, and run out of patience, during the wait. Nothing
    // from here on shows a toast.
    await waitForToasts(page);
    // 5 tonics brew for 30 s, longer than the rest of this scenario.
    await page.ev("for (const [item, n] of [['mintpaste', 10], ['reed', 10], ['bogwood', 1]]) __game.give(item, n)");
    await walk(page, [[12, 6], [18, 6], [18, 4]], { faceUp: true, target: 'cauldron', command: { type: 'StartBrew', potion: 'tonic', qty: 5 } });
    // Opening the shop ends the day.
    await walk(page, [[18, 6], [9, 6], [9, 9]], { target: 'sign', command: { type: 'OpenStall' } });
    await walk(page, [[3, 9]], { faceUp: true, target: 'counter' });
    // Until both queue spots are taken by customers who will still be there for the picture (the
    // least patient type leaves after 720 ticks).
    await page.ev(`(() => {
      const settled = (c) => c.mode === 'queued' && c.waited < 600;
      for (let i = 0; i < 1200; i++) {
        const { customers } = __game.state.shop;
        if (customers.length >= 2 && customers.every(settled)) return;
        __game.step(1);
      }
    })()`);
    // Types are rolled; the picture is there to tell them apart.
    await page.ev("__game.state.shop.customers.forEach((c, i) => { c.type = ['courier', 'herbalist', 'haggler', 'traveller'][i % 4]; })");
    // The effects of the ticks just run.
    await page.sleep(500);
    const measures = {
      frame: await page.snap(0, 0, 480, 270),
      // The light pass (specs/wp/WP13): the floor under a lantern, the floor away from any light, back
      // wall where two pools overlap, and the dark around the room.
      lanternFloor: await page.snap(240, 71, 16, 16),
      darkFloor: await page.snap(272, 183, 16, 16),
      wallOverlap: await page.snap(162, 65, 8, 8),
      surround: await page.snap(0, 200, 8, 8),
    };
    const staged = { ...(await shopState(page)), types: await page.ev('[...new Set(__game.state.shop.customers.map((c) => c.type))]') };
    assertStaged(staged, {
      'area shop': staged.area === 'shop',
      'phase evening': staged.phase === 'evening',
      'an open shop': staged.shop === 'open',
      'at least 2 customers': staged.customers >= 2,
      '2 customer types': staged.types.length >= 2,
      '4 stocked tables': staged.tablesStocked === 4,
      'one brew running': staged.brewing === 1,
      'the player at (3,9) facing up': staged.tile.join() === '3,9' && staged.facing === 'up',
    });
    return { staged, measures };
  },
};
