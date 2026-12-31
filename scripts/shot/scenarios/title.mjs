import { assertStaged, waitForToasts } from '../stage.mjs';

export const scenario = {
  name: 'title',
  params: { seed: '7' },
  async run(page) {
    await page.goto(scenario.params);
    await waitForToasts(page);
    const staged = { version: await page.ev('__game.version') };
    assertStaged(staged, { 'a version string': typeof staged.version === 'string' });
    return { staged, measures: {} };
  },
};
