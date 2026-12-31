"""The shop interior (specs/wp/WP14): the empty room as one picture, and the furniture in it.

Light falls from the top left. Things you can use get the warm outline through outline(), so their
drawing keeps a 1 px clear margin; that ring turns bone in the game when the thing is the target.
"""
import math
import random

from PIL import Image, ImageDraw

from lib import preview
from lib.draw import CLEAR, outline, px, rect, spr, threshold
from lib.family import Family
from lib.materials import flagstones, planks, wall_plaster, wall_stone, wall_top
from lib.palette import COLOURS

EXPECTED = [
    'shelf', 'counter', 'order_board', 'sign_open', 'sign_closed', 'cot', 'rug', 'doormat', 'hearth_glow',
    'mortar', 'mortar_stone', 'cauldron_0', 'cauldron_1', 'cauldron_idle', 'crate', 'catalog', 'till_flash',
]

family = Family()
T = 16

STONE = {'0': 'stone0', '1': 'stone1', '2': 'stone2', '3': 'stone3', '4': 'stone4', '5': 'stone5'}


# --- Furniture ------------------------------------------------------------------------------

@family.frame('shelf', 16, 16)
def shelf(im):
    """Display table. The game draws goods over rows 0-3 and count pips over rows 8-9, on deep
    tables also over rows 11-12: the front stays mid dark there, so bone and ink pips both show."""
    rect(im, 1, 1, 14, 6, 'wood6')
    rect(im, 1, 1, 14, 1, 'wood7')
    rect(im, 1, 5, 14, 1, 'wood7')
    rect(im, 1, 6, 14, 1, 'wood4')
    rect(im, 1, 7, 14, 1, 'wood1')
    rect(im, 1, 8, 14, 2, 'wood')
    rect(im, 1, 10, 14, 1, 'wood2')
    for x in (1, 13):
        rect(im, x, 11, 1, 4, 'wood')
        rect(im, x + 1, 11, 1, 4, 'wood2')
    # A cloth across the top, its end hanging down the front.
    rect(im, 4, 1, 8, 10, 'red2')
    rect(im, 4, 5, 8, 1, 'heart')
    rect(im, 4, 7, 8, 1, 'red1')
    rect(im, 4, 11, 8, 1, 'red1')
    outline(im)


@family.frame('counter', 48, 25)
def counter(im):
    """The till keeps its place (keys at 19,3, 10x5). The left end stays free for the counter toad."""
    rect(im, 1, 7, 46, 6, 'wood6')
    rect(im, 1, 7, 46, 1, 'wood7')
    rect(im, 1, 12, 46, 1, 'wood4')
    for x, y, w in ((4, 10, 5), (12, 9, 4), (32, 11, 5), (42, 11, 4)):
        rect(im, x, y, w, 1, 'wood5')
    # Planked front with a dark lip under the top and a kick board.
    rect(im, 1, 13, 46, 1, 'wood2')
    rect(im, 1, 14, 46, 8, 'wood')
    rect(im, 1, 14, 46, 1, 'wood4')
    for x in range(8, 46, 8):
        rect(im, x, 14, 1, 8, 'wood2')
    rect(im, 1, 22, 46, 2, 'wood1')
    # A brass coin on the front.
    spr(im, 21, 15, ['.2222.', '2$$$c2', '2$2cc2', '2$ccc2', '.2222.'], {'2': 'wood2', '$': 'coin', 'c': 'coinshade'})
    # Ledger and a few coins.
    spr(im, 33, 8, ['bbbsbbb', 'bllslsb', 'bbbsbbb', 'sssssss'], {'b': 'bone', 's': 'boneshade', 'l': 'plaster1'})
    spr(im, 42, 8, ['.$$.', '$cc$', 'cccc'], {'$': 'coin', 'c': 'coinshade'})
    # Till.
    rect(im, 19, 1, 10, 10, 'coinshade')
    rect(im, 19, 1, 10, 1, 'coin')
    rect(im, 19, 3, 10, 5, 'red0')
    spr(im, 19, 3, ['E.$.E.$.E.', '..........', '.$.E.$.E.$', '..........', 'EEEE..$$$$'], {'E': 'emberhot', '$': 'coin'})
    rect(im, 19, 9, 10, 2, 'wood4')
    px(im, 'coin', (23, 9), (24, 9))
    outline(im)
    rect(im, 18, 7, 1, 4, 'outline')
    rect(im, 29, 7, 1, 4, 'outline')
    rect(im, 18, 11, 12, 1, 'outline')


@family.frame('order_board', 16, 24)
def order_board(im):
    """Hangs on the back wall: the rows under 13 stay clear of the wainscot."""
    rect(im, 1, 1, 14, 11, 'wood')
    rect(im, 1, 1, 14, 1, 'wood5')
    rect(im, 2, 2, 12, 9, 'wood4')
    rect(im, 3, 2, 6, 8, 'bone')
    rect(im, 3, 9, 6, 1, 'boneshade')
    for y, w in ((4, 4), (6, 3), (8, 4)):
        rect(im, 4, y, w, 1, 'plaster1')
    rect(im, 10, 3, 4, 4, 'bone')
    rect(im, 10, 6, 4, 1, 'boneshade')
    rect(im, 11, 4, 2, 1, 'plaster1')
    rect(im, 10, 8, 3, 2, 'coin')
    px(im, 'coinshade', (12, 9), (10, 9))
    px(im, 'heart', (5, 2), (11, 3))
    outline(im)


def easel(im, slate):
    for y, x in enumerate((3, 3, 2, 2, 2, 1, 1), start=16):
        rect(im, x, y, 2, 1, 'wood2')
        px(im, 'wood4', (x, y))
        rect(im, 14 - x, y, 2, 1, 'wood2')
        px(im, 'wood', (14 - x, y))
    rect(im, 2, 1, 12, 15, 'wood')
    rect(im, 2, 1, 12, 1, 'wood5')
    rect(im, 2, 1, 1, 14, 'wood4')
    rect(im, 2, 15, 12, 1, 'wood2')
    rect(im, 3, 2, 10, 12, slate)


@family.frame('sign_open', 16, 24)
def sign_open(im):
    """A bright board with a full flask: open. Pale against the dark one, also in dim light."""
    easel(im, 'plaster4')
    spr(im, 4, 3, [
        '..bbbb..',
        '...bb...',
        '...bb...',
        '..bmmb..',
        '.bmhmmb.',
        '.bmmmmb.',
        '..bbbb..',
    ], {'b': 'teal1', 'm': 'ember', 'h': 'emberhot'})
    rect(im, 4, 11, 8, 1, 'red2')
    rect(im, 5, 13, 6, 1, 'plaster1')
    outline(im)


@family.frame('sign_closed', 16, 24)
def sign_closed(im):
    """A moon over a night-blue slate: closed."""
    easel(im, 'night1')
    spr(im, 4, 4, [
        '...bb...',
        '..bb..e.',
        '.bb.....',
        '.bb.....',
        '.bbb..b.',
        '..bbbb..',
    ], {'b': 'boneshade', 'e': 'night3'})
    px(im, 'night3', (10, 3), (4, 11), (8, 12), (11, 11))
    outline(im)


@family.frame('cot', 32, 20)
def cot(im):
    rect(im, 1, 4, 27, 12, 'wood2')
    rect(im, 3, 4, 26, 10, 'boneshade')
    # Quilt, folded back near the pillow.
    rect(im, 3, 4, 18, 11, 'water')
    rect(im, 3, 4, 18, 1, 'waterlight')
    for x in (7, 12, 17):
        rect(im, x, 5, 1, 9, 'teal1')
    for x, y in ((5, 7), (10, 7), (15, 7), (5, 11), (10, 11), (15, 11)):
        px(im, 'mint', (x, y))
    rect(im, 3, 14, 18, 1, 'teal1')
    rect(im, 19, 4, 3, 11, 'waterlight')
    rect(im, 19, 4, 1, 11, 'mint')
    # Pillow.
    rect(im, 23, 5, 5, 8, 'bone')
    rect(im, 23, 12, 5, 1, 'plaster3')
    rect(im, 27, 6, 1, 6, 'plaster4')
    # Side rail, foot board, head board.
    rect(im, 1, 15, 30, 2, 'wood')
    rect(im, 1, 16, 30, 1, 'wood2')
    rect(im, 1, 3, 2, 16, 'wood4')
    rect(im, 2, 4, 1, 15, 'wood')
    rect(im, 28, 1, 3, 18, 'wood4')
    rect(im, 28, 1, 3, 1, 'wood6')
    rect(im, 30, 2, 1, 17, 'wood2')
    outline(im)


def mortar_bench(im, bowl):
    """A small bench; the bowl on it covers most of the top."""
    for y, token in ((8, 'wood6'), (9, 'wood5'), (10, 'wood4'), (11, 'wood'), (12, 'wood2')):
        rect(im, 1, y, 14, 1, token)
    for x in (1, 12):
        rect(im, x, 13, 3, 2, 'wood2')
        rect(im, x, 13, 1, 2, 'wood')
    spr(im, 2, 1, [
        '.........bb.',
        '........bs..',
        '.aaaaaabsaa.',
        '.ammgmbsmgc.',
        '.kggmgsgmgk.',
        '.akkkkkkkkc.',
        '.aBBBBcccck.',
        '..aBBBccck..',
        '...cccckk...',
    ], {'b': 'bone', 's': 'boneshade', 'm': 'mint', 'g': 'grass', **bowl})
    outline(im)
    # The bowl's own edge where it stands on the bench.
    px(im, 'outline', (2, 8), (3, 8), (12, 8), (13, 8), (3, 9), (4, 9), (11, 9), (12, 9))
    rect(im, 5, 10, 6, 1, 'wood1')


@family.frame('mortar', 16, 16)
def mortar(im):
    mortar_bench(im, {'a': 'wood5', 'B': 'wood4', 'c': 'wood', 'k': 'wood2'})


@family.frame('mortar_stone', 16, 16)
def mortar_stone(im):
    mortar_bench(im, {'a': 'bone', 'B': 'stone5', 'c': 'stone4', 'k': 'stone3'})


CAULDRON = [
    '..544444444433..',
    '.4LhhLLLLLLLLd3.',
    '.33333333333322.',
    '..000000000000..',
    '.12222222221110.',
    '.13422222211110.',
    '.13322222211110.',
    '.12322222211110.',
    '.12222221111100.',
    '..122221111100..',
    '...1000000001...',
]
FIRES = [
    ['...1..F..F..1...', '...1fFfFFfF.1...', '..wfFHFfHFfww...', '..Wwwffwwwfwww..'],
    ['...1.F..F...1...', '...1.fFfFFff1...', '..wwfFHfFHFfw...', '..Wwfwwffwwwww..'],
]
COLD_LOGS = ['...1........1...', '...1........1...', '..Wwwwwwwwwww...', '..wvvwwvvwwvvw..']
BUBBLES = [
    [(10, 0), (5, 1), (9, 3), (4, 3)],
    [(6, 0), (11, 1), (4, 2), (8, 3)],
]


@family.frame('cauldron_0', 16, 20, bubbling=0)
@family.frame('cauldron_1', 16, 20, bubbling=1)
@family.frame('cauldron_idle', 16, 20, bubbling=None)
def cauldron(im, bubbling):
    busy = bubbling is not None
    brew = {'L': 'glow', 'h': 'glowhot', 'd': 'waterlight'} if busy else {'L': 'waterlight', 'h': 'mint', 'd': 'water'}
    spr(im, 0, 4, CAULDRON, {**STONE, **brew})
    logs = {'1': 'stone1', 'W': 'wood4', 'w': 'wood', 'v': 'wood1'}
    fire = {'f': 'ember', 'F': 'emberhot', 'H': 'flame'}
    spr(im, 0, 15, FIRES[bubbling] if busy else COLD_LOGS, {**logs, **fire})
    outline(im)
    if busy:
        # Over the outline: bubbles float free, and the liquid boils up at another place each frame.
        px(im, 'glow', *BUBBLES[bubbling])
        px(im, 'glowhot', *([(8, 5), (9, 5)] if bubbling == 0 else [(11, 5), (6, 5)]))


@family.frame('crate', 16, 16)
def crate(im):
    """The morning's delivery: slats, a paper label, straw and leaves under the lid."""
    spr(im, 2, 2, ['..g..Gg...G.', '.gGsgsGgsgGg'], {'g': 'grass', 'G': 'grasslight', 's': 'reed'})
    rect(im, 2, 4, 12, 11, 'wood4')
    rect(im, 2, 4, 12, 1, 'wood6')
    rect(im, 2, 7, 12, 1, 'wood2')
    rect(im, 2, 11, 12, 1, 'wood2')
    rect(im, 2, 14, 12, 1, 'wood1')
    rect(im, 2, 5, 2, 9, 'wood5')
    rect(im, 12, 5, 2, 9, 'wood')
    rect(im, 5, 8, 6, 4, 'bone')
    rect(im, 5, 11, 6, 1, 'boneshade')
    rect(im, 6, 9, 3, 1, 'plaster1')
    px(im, 'heart', (9, 10))
    outline(im)


@family.frame('catalog', 16, 24)
def catalog(im):
    """A lectern with the catalog open on it."""
    rect(im, 1, 2, 6, 6, 'bone')
    rect(im, 9, 2, 6, 6, 'bone')
    rect(im, 7, 3, 2, 5, 'boneshade')
    rect(im, 1, 7, 14, 1, 'boneshade')
    for y in (3, 5):
        rect(im, 2, y, 4, 1, 'plaster1')
    rect(im, 10, 3, 3, 2, 'red2')
    rect(im, 10, 6, 4, 1, 'plaster1')
    rect(im, 1, 8, 14, 1, 'wood6')
    rect(im, 1, 9, 14, 2, 'wood4')
    rect(im, 2, 11, 12, 1, 'wood2')
    rect(im, 6, 12, 4, 8, 'wood')
    rect(im, 6, 12, 1, 8, 'wood5')
    rect(im, 9, 12, 1, 8, 'wood2')
    rect(im, 3, 20, 10, 1, 'wood4')
    rect(im, 2, 21, 12, 2, 'wood2')
    # The ribbon marker.
    rect(im, 8, 7, 1, 5, 'heart')
    outline(im)


@family.frame('till_flash', 10, 5)
def till_flash(im):
    """Laid over the till's keys when the toad rings someone up: every key at full light."""
    rect(im, 0, 0, 10, 5, 'emberhot')
    spr(im, 0, 0, ['f$f$f$f$f$', '.ffffffff.', '$f$f$f$f$f', '.ffffffff.', 'ffff$$ffff'], {'f': 'flame', '$': 'coin'})


# --- Flat on the floor: no outline ------------------------------------------------------------

@family.frame('rug', 48, 32)
def rug(im):
    rect(im, 1, 1, 46, 30, 'red1')
    rect(im, 1, 30, 46, 1, 'red0')
    rect(im, 3, 3, 42, 26, 'red2')
    # A gold line and a row of diamonds.
    rect(im, 4, 4, 40, 24, 'coinshade')
    rect(im, 5, 5, 38, 22, 'red2')
    for cx in (12, 24, 36):
        for k in range(5):
            rect(im, cx - k, 11 + k, 2 * k + 1, 1, 'clay')
            rect(im, cx - k, 20 - k, 2 * k + 1, 1, 'clay')
        for k in range(3):
            rect(im, cx - k, 13 + k, 2 * k + 1, 1, 'ember')
            rect(im, cx - k, 18 - k, 2 * k + 1, 1, 'ember')
        rect(im, cx, 15, 1, 2, 'emberhot')
    for cx in (18, 30):
        px(im, 'coinshade', (cx, 14), (cx - 1, 15), (cx + 1, 15), (cx - 1, 16), (cx + 1, 16), (cx, 17))
    for x, y in ((7, 7), (40, 7), (7, 24), (40, 24)):
        rect(im, x - 1, y, 3, 1, 'coinshade')
        rect(im, x, y - 1, 1, 3, 'coinshade')
    for y in range(2, 30, 2):
        px(im, 'boneshade', (0, y), (47, y))


@family.frame('doormat', 16, 16)
def doormat(im):
    rect(im, 1, 4, 14, 9, 'wood5')
    for y in range(5, 12):
        for x in range(2 + y % 2, 14, 2):
            px(im, 'sand', (x, y))
    rect(im, 3, 6, 10, 5, 'wood2')
    rect(im, 4, 7, 8, 3, 'wood5')
    rect(im, 1, 12, 14, 1, 'wood2')
    rect(im, 1, 4, 1, 9, 'wood2')
    rect(im, 14, 4, 1, 9, 'wood2')


@family.frame('hearth_glow', 48, 24)
def hearth_glow(im):
    """Warmth on the floor under a fire: bands from ember down to a brown as dark as the stones,
    dithered into each other, so nothing shows an edge. The fire's light itself is the game's."""
    bands = ('wood2', 'wood', 'clay', 'ember')
    for y in range(im.height):
        for x in range(im.width):
            d = math.hypot((x - 23.5) / 23, (y - 11.5) / 11)
            step = math.floor((1 - d) * 5 + threshold(x, y))
            if d < 1 and step > 0:
                px(im, bands[min(step, len(bands)) - 1], (x, y))


# --- The empty room -----------------------------------------------------------------------------

JAR = ['.kk.', '.oo.', 'oLLo', 'oLho', 'oDDo', '.oo.']
BOTTLE = ['.kk.', '.oo.', '.oo.', 'oLLo', 'oLho', 'oLLo', 'oDDo', '.oo.']
BREWS = (('mint', 'waterlight', 'glowhot'), ('plumlight', 'plum', 'bone'), ('ember', 'clay', 'emberhot'),
         ('glow', 'waterlight', 'glowhot'), ('grasslight', 'grass', 'leaf5'), ('heart', 'red2', 'emberhot'))


def jars(im, x, first):
    """A shelf with a bottle and two jars, starting at one of the brews."""
    for i, shape in enumerate((JAR, BOTTLE, JAR)):
        light, dark, shine = BREWS[(first + i) % len(BREWS)]
        spr(im, x + 1 + i * 5, 15 - len(shape), shape, {'k': 'wood5', 'o': 'outline', 'L': light, 'D': dark, 'h': shine})
    rect(im, x, 15, 16, 1, 'wood5')
    rect(im, x, 16, 16, 1, 'wood2')
    px(im, 'wood1', (x + 2, 17), (x + 13, 17))


GREEN = ('moss', 'grass', 'grasslight')


def herbs(im, x, left=GREEN, right=GREEN):
    """Two bundles drying on a rail."""
    rect(im, x, 5, 16, 1, 'wood4')
    rect(im, x, 6, 16, 1, 'wood1')
    for cx, leaf, drop in ((x + 4, left, 0), (x + 11, right, 1)):
        rect(im, cx, 6, 1, 2 + drop, 'reed')
        for j, half in enumerate((1, 2, 2, 3, 3, 2, 2, 1, 0)):
            for i in range(-half, half + 1):
                px(im, leaf[(i + j) % 3], (cx + i, 8 + drop + j))


def lantern(im, x):
    """The flame's middle is at (x + 8, 12), where the game lights it."""
    rect(im, x + 6, 5, 5, 1, 'stone1')
    rect(im, x + 8, 5, 1, 3, 'stone1')
    rect(im, x + 6, 8, 5, 1, 'stone2')
    rect(im, x + 5, 9, 7, 6, 'stone1')
    rect(im, x + 6, 9, 5, 6, 'ember')
    rect(im, x + 7, 9, 3, 6, 'emberhot')
    rect(im, x + 8, 10, 1, 4, 'flame')
    rect(im, x + 5, 15, 7, 1, 'stone1')
    rect(im, x + 7, 16, 3, 1, 'stone2')


def window(im, x):
    """Dusk over the reeds: right for a dim day and for the evening; the light shafts tell which."""
    rect(im, x, 2, 16, 19, 'wood1')
    rect(im, x + 1, 3, 14, 17, 'wood4')
    rect(im, x + 1, 3, 14, 1, 'wood5')
    for j in range(14):
        for i in range(12):
            t = j / 9 + (threshold(i, j) - 0.5) * 0.5
            px(im, 'night' if t < 0.4 else 'night3' if t < 1.05 else 'plumlight', (x + 2 + i, 4 + j))
    for i, height in enumerate((3, 5, 3, 6, 4, 3, 3, 5, 3, 6, 4, 3)):
        rect(im, x + 2 + i, 18 - height, 1, height, 'teal1')
    rect(im, x + 2, 16, 12, 2, 'teal0')
    # The room mirrored in the glass.
    for i in range(3):
        px(im, 'stone5', (x + 5 - i, 5 + i), (x + 12 - i, 5 + i))
        px(im, 'stone5', (x + 6 - i, 5 + i))
    rect(im, x + 7, 4, 1, 14, 'wood4')
    rect(im, x + 8, 4, 1, 14, 'wood2')
    rect(im, x + 2, 10, 12, 1, 'wood4')
    rect(im, x + 2, 11, 12, 1, 'wood2')
    rect(im, x, 20, 16, 1, 'wood6')
    rect(im, x, 21, 16, 1, 'wood4')
    rect(im, x, 22, 16, 1, 'wood1')


def plaque(im, x):
    """The shop's sign, a flask on a board."""
    rect(im, x + 4, 5, 1, 2, 'wood1')
    rect(im, x + 11, 5, 1, 2, 'wood1')
    rect(im, x + 1, 7, 14, 12, 'wood1')
    rect(im, x + 2, 8, 12, 10, 'wood5')
    rect(im, x + 2, 8, 12, 1, 'wood6')
    rect(im, x + 2, 17, 12, 1, 'wood4')
    spr(im, x + 5, 9, ['..oo..', '..oo..', '.oLLo.', 'oLhLLo', 'oDDDDo', '.oooo.'], {'o': 'outline', 'L': 'glow', 'h': 'glowhot', 'D': 'waterlight'})


def rack(im, x):
    """Copper pans on a rail, seen from inside."""
    rect(im, x, 5, 16, 1, 'wood4')
    rect(im, x, 6, 16, 1, 'wood1')
    legend = {'o': 'stone4', 'e': 'ember', 'E': 'emberhot', 'c': 'clay', 'r': 'red1', 'd': 'red0'}
    spr(im, x + 1, 7, ['...o...', '...o...', '..eee..', '.eEeee.', 'eErrrdc', 'eerrddc', 'eerdddc', '.ecccc.', '..ccc..'], legend)
    spr(im, x + 10, 7, ['..o..', '..o..', '.eee.', 'eErdc', 'errdc', 'crdcc', '.ccc.'], legend)


def page(im, x):
    """A recipe pinned to the stones."""
    rect(im, x + 3, 6, 10, 13, 'bone')
    rect(im, x + 3, 18, 10, 1, 'boneshade')
    rect(im, x + 12, 7, 1, 11, 'boneshade')
    for y, w in ((8, 6), (10, 7), (12, 5)):
        rect(im, x + 4, y, w, 1, 'plaster1')
    spr(im, x + 8, 13, ['.g.', 'ggg', 'ggg'], {'g': 'waterlight'})
    px(im, 'heart', (x + 8, 6))


FLOOR_RAMP = ('floor5', 'floor4', 'floor3', 'floor2', 'floor1')
STONE_RAMP = ('stone4', 'stone3', 'stone2', 'stone1', 'stone0')


def darker(im, ramp, x, y, w, h, steps):
    """Shade on the floor: every pixel of the ramp moves down it."""
    down = {COLOURS[t]: ramp[min(i + steps, len(ramp) - 1)] for i, t in enumerate(ramp)}
    for j in range(y, y + h):
        for i in range(x, x + w):
            token = down.get(im.getpixel((i, j))[:3])
            if token:
                px(im, token, (i, j))


def soot(im, x):
    """What the fire has done to the wall over the first cauldron: the same stones, darker."""
    for y in range(5, 32):
        half = 5 + (y - 5) / 8
        for i in range(16):
            dark = half - abs(i - 7.5)
            if dark > 2 * threshold(i, y):
                darker(im, STONE_RAMP, x + i, y, 1, 1, 1)


@family.screen('shop_bg', 352, 192)
def shop_bg(im):
    rnd = random.Random('shop_bg')
    rect(im, 0, 0, 352, 192, 'walltop')
    planks(im, rnd, 16, 32, 224, 176)
    flagstones(im, rnd, 240, 32, 336, 176)
    wall_plaster(im, rnd, 16, 224, posts=(16, 62, 190))
    wall_stone(im, rnd, 240, 336)

    # Shade under the back wall and along the left wall of each room.
    for ramp, x, w, steps in ((FLOOR_RAMP, 16, 208, (3, 2, 1)), (STONE_RAMP, 240, 96, (2, 1, 1))):
        for i, s in enumerate(steps):
            darker(im, ramp, x, 32 + i, w, 1, s)
        darker(im, ramp, x, 35, 1, 141, 2)
        darker(im, ramp, x + 1, 35, 1, 141, 1)

    # Outer walls, the partition with its doorway, the front wall with the door.
    wall_top(im, 0, 0, 192)
    wall_top(im, 336, 0, 192)
    wall_top(im, 224, 0, 84)
    wall_top(im, 224, 112, 176)
    rect(im, 224, 84, 16, 12, 'wood')
    rect(im, 224, 84, 16, 1, 'wood5')
    rect(im, 228, 85, 1, 10, 'wood2')
    rect(im, 234, 85, 1, 10, 'wood2')
    rect(im, 224, 95, 16, 1, 'wood1')
    rect(im, 224, 96, 16, 16, 'floor1')
    for y in (99, 104, 109):
        rect(im, 224, y, 16, 1, 'wood2')
    rect(im, 224, 96, 16, 1, 'wood1')
    rect(im, 16, 176, 320, 1, 'wood')
    rect(im, 16, 177, 320, 1, 'wood1')
    front_door(im, 112, 176)

    # Wall decor by column, where BACK_WALL (src/render/sprites/interior.ts) names it.
    jars(im, 32, 0)
    lantern(im, 48)
    herbs(im, 64, right=('plum1', 'plum', 'plumlight'))
    jars(im, 96, 4)
    plaque(im, 112)
    window(im, 128)
    herbs(im, 144, left=('red1', 'red2', 'heart'))
    jars(im, 160, 2)
    lantern(im, 176)
    window(im, 192)
    jars(im, 208, 3)
    herbs(im, 240)
    rack(im, 256)
    page(im, 272)
    soot(im, 288)
    lantern(im, 304)
    herbs(im, 320, right=('clay', 'ember', 'emberhot'))


def front_door(im, x, y):
    """The open door: a worn sill, a step, then the marsh grass outside."""
    rect(im, x - 2, y, 20, 16, 'wood1')
    rect(im, x, y, 16, 4, 'floor3')
    rect(im, x, y, 16, 1, 'floor5')
    rect(im, x, y + 3, 16, 1, 'wood2')
    rect(im, x, y + 4, 16, 3, 'plaster1')
    rect(im, x, y + 6, 16, 1, 'plaster0')
    rect(im, x, y + 7, 16, 9, 'moss')
    for gx, gy in ((1, 9), (4, 12), (7, 9), (10, 13), (13, 10), (15, 14), (2, 14)):
        px(im, 'grass', (x + gx, y + gy), (x + gx, y + gy - 1))
    for gx, gy in ((5, 9), (9, 11), (12, 14), (3, 11)):
        px(im, 'leaf1', (x + gx, y + gy))


# --- Previews -------------------------------------------------------------------------------------

# Frame, tile x, tile y, width in tiles: as in SHOP_LAYOUT (src/data/content.ts).
FURNITURE = [
    ('order_board', 5, 1, 1), ('mortar', 16, 3, 1), ('cauldron_0', 18, 3, 1), ('cauldron_idle', 20, 3, 1),
    ('shelf', 3, 4, 1), ('shelf', 6, 4, 1), ('shelf', 9, 4, 1), ('shelf', 12, 4, 1), ('shelf', 9, 7, 1), ('shelf', 12, 7, 1),
    ('counter', 2, 8, 3), ('cot', 19, 9, 2), ('crate', 6, 10, 1), ('sign_open', 9, 10, 1), ('catalog', 12, 10, 1),
]


def previews(frames, screens):
    """The furnished room in the evening, lit like the game (numbers from src/data/lighting.ts)."""
    room = screens['shop_bg'].copy()
    for name, x, y in (('rug', 2, 9), ('doormat', 7, 10)):
        room.alpha_composite(frames[name], (x * T, y * T))
    glow = frames['hearth_glow'].copy()
    glow.putalpha(glow.getchannel('A').point(lambda a: a * 35 // 100))
    room.alpha_composite(glow, (18 * T + 8 - 24, 4 * T - 12))
    shade = Image.new('RGBA', room.size, CLEAR)
    for name, x, y, w in FURNITURE:
        if name != 'order_board':
            ImageDraw.Draw(shade).ellipse([x * T, y * T + 13, (x + w) * T - 1, y * T + 17], fill=COLOURS['ink'] + (89,))
    room.alpha_composite(shade)
    for name, x, y, w in FURNITURE:
        im = frames[name]
        room.alpha_composite(im, (x * T + (w * T - im.width) // 2, (y + 1) * T - im.height))
    lit = preview.light(
        room, 'ambnight',
        lights=[(56, 30, 102, 'lightwarm', 0.7), (184, 30, 102, 'lightwarm', 0.7), (312, 30, 60, 'lightwarm', 0.7),
                (56, 124, 40, 'lightwarm', 0.45), (120, 182, 52, 'lightmoon', 0.6), (296, 62, 78, 'lightfire', 0.8),
                (296, 52, 20, 'lightglow', 0.5), (328, 62, 40, 'lightfire', 0.4)],
        shafts=[(136, 32, 'lightmoon', 0.3), (200, 32, 'lightmoon', 0.3)],
        glows=[(56, 12, 10, 'lightwarm', 0.5), (184, 12, 10, 'lightwarm', 0.5), (312, 12, 10, 'lightwarm', 0.5),
               (56, 121, 6, 'lightwarm', 0.5), (296, 62, 10, 'lightfire', 0.6), (296, 52, 10, 'lightglow', 0.5)],
    )
    return {'shop_mock': preview.enlarge(lit, 3), 'shop_mock_flat': preview.enlarge(room, 3)}
