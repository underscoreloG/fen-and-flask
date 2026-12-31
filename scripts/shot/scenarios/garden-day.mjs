import { assertStaged, waitForToasts, walk } from '../stage.mjs';

// walk() counts rows from the shop's first one; outdoors that is 24 rows down.
export const at = (tx, ty) => [tx, ty - 24];

// Plants through the game's own command, standing on each bed; growing overnight is written. Ends
// where the view holds both the north shore and the south bank. beds: [crop, ready] from bed0 on.
export async function stageGarden(page, beds, owned) {
  const tiles = [at(9, 5), at(10, 5), at(9, 6), at(10, 6)];
  for (const [bed, [item]] of beds.entries()) {
    await page.ev(`__game.give('${item}', 1)`);
    await walk(page, [tiles[bed]], { target: `bed${bed}`, command: { type: 'Plant', bed, item } });
  }
  await page.ev(`(() => {
    ${JSON.stringify(beds)}.forEach(([, ready], i) => { if (ready) __game.state.garden[i].nightsLeft = 0; });
    __game.state.catalog.owned.push(...${JSON.stringify(owned)});
  })()`);
  await walk(page, [at(9, 9)]);
  await page.sleep(500);
  const staged = await page.ev(`(({ phase, player, garden, catalog }) => ({
    phase,
    area: player.area,
    tile: [Math.floor(player.x / 16), Math.floor(player.y / 16)],
    beds: garden.map((b) => (b.crop === null ? 'empty' : (b.nightsLeft === 0 ? 'ready ' : 'sprout ') + b.crop)),
    owned: catalog.owned,
  }))(__game.state)`);
  const wanted = beds.map(([item, ready]) => `${ready ? 'ready' : 'sprout'} ${item}`);
  assertStaged(staged, {
    'area world': staged.area === 'world',
    'tile 9,9': String(staged.tile) === '9,9',
    [`beds ${wanted}`]: wanted.every((w, i) => staged.beds[i] === w),
    [`owned ${owned}`]: owned.every((o) => staged.owned.includes(o)),
  });
  return staged;
}

// The painted signboard and four planted beds, by day (specs/wp/WP16).
export const scenario = {
  name: 'garden-day',
  params: { seed: '7', skipTitle: '1' },
  async run(page) {
    await page.goto(scenario.params);
    await waitForToasts(page);
    const beds = [['mint', true], ['glowcap', true], ['emberroot', false], ['mint', false]];
    const staged = await stageGarden(page, beds, ['signboard']);
    assertStaged(staged, { 'phase day': staged.phase === 'day' });
    return { staged, measures: { frame: await page.snap(0, 0, 480, 270) } };
  },
};
