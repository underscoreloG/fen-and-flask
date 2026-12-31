// Staging steps shared by the scenarios. The live game keeps ticking between two page calls, so
// whatever must happen on one spot (walk there, check the target, send the command) is one call.

// The morning or order toast shows for about 3.3 s after the game starts.
export const waitForToasts = (page) => page.sleep(4000);

// Throws with every mismatch; checks maps a description to whether it holds.
export function assertStaged(staged, checks) {
  const wrong = Object.keys(checks).filter((what) => !checks[what]);
  if (wrong.length > 0) throw new Error(`staged state is wrong: expected ${wrong.join(', ')}; got ${JSON.stringify(staged)}`);
}

// Walks through indoor tile centers in straight lines, one axis at a time, then optionally faces
// up, checks the interact target and sends a command to it.
export function walk(page, tiles, { faceUp = false, target, command } = {}) {
  return page.ev(`(() => {
    const player = () => __game.state.player;
    const SPEED = 1.5; // px per tick at full stick
    const go = (axis, to) => {
      for (let i = 0; i < 600; i++) {
        const d = to - player()[axis];
        if (Math.abs(d) < 0.01) return;
        const stick = Math.max(-1, Math.min(1, d / SPEED));
        __game.step(1, axis === 'x' ? { moveX: stick } : { moveY: stick });
      }
      throw new Error('stuck at ' + player().x + ',' + player().y + ' on the way to ' + axis + ' ' + to);
    };
    for (const [tx, ty] of ${JSON.stringify(tiles)}) {
      go('x', (tx + 0.5) * 16);
      go('y', (24 + ty + 0.5) * 16);
    }
    // Just enough stick to turn.
    if (${faceUp}) __game.step(1, { moveY: -0.05 });
    __game.step(1);
    const target = ${JSON.stringify(target ?? null)};
    if (target !== null && player().interactTarget !== target) {
      throw new Error('the interact target is ' + player().interactTarget + ', not ' + target);
    }
    const command = ${JSON.stringify(command ?? null)};
    if (command !== null) {
      __game.cmd(command);
      __game.step(1);
    }
  })()`);
}

// From the start of a new game: up through the hut door, onto indoor tile (7,10).
export function enterShop(page) {
  return page.ev(`(() => {
    for (let i = 0; i < 300 && __game.state.player.area !== 'shop'; i++) __game.step(1, { moveY: -1 });
    if (__game.state.player.area !== 'shop') throw new Error('the hut door was not reached');
  })()`);
}

// Tables 1-4 from the indoor entry tile; ends in front of table 4.
export async function stockTables(page) {
  await walk(page, [[7, 5]]);
  const wares = ['tonic', 'salve', 'glowdraught', 'mint'];
  for (const [shelf, item] of wares.entries()) {
    const x = 3 + shelf * 3;
    await page.ev(`__game.give('${item}', 5)`);
    await walk(page, [[x, 5]], { faceUp: true, target: `shelf${shelf}`, command: { type: 'StockShelf', shelf, item, qty: 5 } });
  }
}

// What the shop scenarios assert and report.
export const shopState = (page) =>
  page.ev(`(({ player, phase, shop, stations }) => ({
    area: player.area,
    phase,
    tile: [Math.floor(player.x / 16), Math.floor(player.y / 16) - 24],
    facing: player.facing,
    shop: shop.phase,
    customers: shop.customers.length,
    tablesStocked: shop.shelves.slice(0, 4).filter((s) => s.count > 0).length,
    brewing: [stations.cauldron, stations.cauldron2].filter(Boolean).length,
  }))(__game.state)`);
