import { assertStaged, waitForToasts } from '../stage.mjs';

export const scenario = {
  name: 'world-evening',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await page.ev("__game.setPhase('evening')");
    await waitForToasts(page);
    const staged = await page.ev('(({ day, phase, player }) => ({ day, phase, area: player.area }))(__game.state)');
    assertStaged(staged, { 'area world': staged.area === 'world', 'phase evening': staged.phase === 'evening', 'day 1': staged.day === 1 });
    return { staged, measures: { frame: await page.snap(0, 0, 480, 270) } };
  },
};
