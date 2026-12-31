import { assertStaged, enterShop, shopState, stockTables, waitForToasts, walk } from '../stage.mjs';

export const scenario = {
  name: 'shop-day',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await enterShop(page);
    await stockTables(page);
    await walk(page, [[7, 5], [7, 8]]);
    await waitForToasts(page);
    const staged = await shopState(page);
    assertStaged(staged, { 'area shop': staged.area === 'shop', 'phase day': staged.phase === 'day', '4 stocked tables': staged.tablesStocked === 4 });
    return { staged, measures: {} };
  },
};
