import { assertStaged, waitForToasts } from '../stage.mjs';
import { stageGarden } from './garden-day.mjs';

// The lantern sign and the other bed states in the evening (specs/wp/WP16).
export const scenario = {
  name: 'garden-evening',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await page.ev("__game.setPhase('evening')");
    await waitForToasts(page);
    const beds = [['emberroot', true], ['glowcap', false], ['mint', true]];
    const staged = await stageGarden(page, beds, ['signboard', 'lanternSign']);
    assertStaged(staged, { 'phase evening': staged.phase === 'evening', 'bed3 empty': staged.beds[3] === 'empty' });
    return { staged, measures: { frame: await page.snap(0, 0, 480, 270) } };
  },
};
