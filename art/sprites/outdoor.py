"""The marsh outside (specs/wp/WP16): ground, water, shores, plants, garden beds, hut, signpost.

By day the game puts no light on it, so these colours are what the player sees. Light falls from
the top left. The ground has no outline and little contrast: `waterlight` is as bright as `grass`,
so it makes damp places that change the hue and nothing else.
"""
import math

from PIL import Image, ImageDraw, ImageOps

from lib import preview
from lib.draw import outline, px, rect, spr, threshold
from lib.family import Family
from lib.palette import COLOURS

EXPECTED = [
    'grass_0', 'grass_1', 'grass_2', 'road_0', 'road_1', 'water_0', 'water_1',
    'shore_top', 'shore_left', 'shore_right', 'shore_corner_tl', 'shore_corner_tr',
    'bank_front', 'bank_corner_bl', 'bank_corner_br',
    'node_mintbush', 'node_glowcaps', 'node_reedclump', 'node_stump', 'node_emberplant',
    'bed_empty', *(f'bed_{s}_{c}' for s in ('sprout', 'ready') for c in ('mint', 'glowcap', 'emberroot')),
    'hut', 'hut_board', 'hut_lantern', 'signpost',
]

family = Family()
T = 16


# --- Ground -----------------------------------------------------------------------------------

def blades(im, *marks):
    """(x, foot y, height, token): upright blades of grass that wrap over the tile's edges."""
    for x, y, h, token in marks:
        px(im, token, *((x % T, (y - i) % T) for i in range(h)))


TUFT = ['..l..', 'l.l.l', '.lml.', '.mmm.']
GRASS = {'l': 'grasslight', 'm': 'moss', 'g': 'grass', 'w': 'waterlight'}


@family.frame('grass_0', 16, 16)
def grass_0(im):
    """Half of the field is this tile: nothing in it may catch the eye."""
    rect(im, 0, 0, T, T, 'grass')
    blades(im, (2, 3, 2, 'waterlight'), (13, 6, 2, 'waterlight'), (6, 9, 1, 'waterlight'), (10, 13, 2, 'waterlight'),
           (1, 12, 1, 'waterlight'), (3, 3, 1, 'grasslight'), (14, 15, 1, 'moss'))


def streaks(im, token, *rows):
    """(x, y, width): level streaks that run on into the next tile."""
    for x, y, w in rows:
        px(im, token, *(((x + i) % T, y) for i in range(w)))


@family.frame('grass_1', 16, 16)
def grass_1(im):
    """Dry ground: bare peat shows, and a tuft is going to straw."""
    rect(im, 0, 0, T, T, 'grass')
    streaks(im, 'plaster1', (8, 11, 4), (7, 12, 8), (10, 13, 6), (14, 4, 3), (12, 5, 5))
    spr(im, 2, 9, TUFT, GRASS)
    px(im, 'reed', (4, 9), (2, 10), (6, 10))
    spr(im, 10, 2, ['l.l', 'mlm'], GRASS)
    blades(im, (0, 8, 2, 'waterlight'), (6, 1, 1, 'waterlight'))


@family.frame('grass_2', 16, 16)
def grass_2(im):
    """Waterlogged ground with rushes."""
    rect(im, 0, 0, T, T, 'grass')
    streaks(im, 'waterlight', (13, 3, 5), (8, 6, 4), (6, 7, 7), (5, 8, 10), (9, 9, 6), (14, 11, 6), (1, 12, 4), (5, 15, 3))
    blades(im, (3, 8, 4, 'moss'), (4, 8, 2, 'moss'), (6, 8, 3, 'moss'), (12, 14, 2, 'moss'), (3, 4, 1, 'grasslight'),
           (6, 5, 1, 'grasslight'), (13, 14, 1, 'grasslight'))


def road(im, stones, wet):
    """A worn track: two ruts at the same height in both tiles, grass hanging over its far side."""
    rect(im, 0, 0, T, T, 'plaster1')
    for y in (6, 11):
        rect(im, 0, y, T, 1, 'mud')
        for x, w in ((1, 5), (9, 4)):
            rect(im, (x + y) % 9, y - 1, w, 1, 'plaster0')
            rect(im, (x + 2 * y) % 10, y + 1, w, 1, 'plaster0')
    for x, y in wet:
        px(im, 'mud', (x, y))
    for x, y, token in stones:
        px(im, token, (x, y))
    rect(im, 0, 0, T, 1, 'grass')
    rect(im, 0, 1, T, 1, 'mud')


@family.frame('road_0', 16, 16)
def road_0(im):
    road(im, [(3, 3, 'plaster2'), (4, 3, 'plaster2'), (11, 8, 'plaster2'), (7, 14, 'plaster2')], [(9, 7), (10, 7), (2, 9), (13, 4)])
    blades(im, (1, 1, 1, 'grass'), (2, 2, 2, 'grass'), (6, 1, 1, 'grass'), (9, 1, 1, 'grass'), (10, 2, 2, 'grass'),
           (14, 1, 1, 'grass'), (4, 0, 1, 'grasslight'), (11, 0, 1, 'moss'))


@family.frame('road_1', 16, 16)
def road_1(im):
    road(im, [(13, 3, 'plaster2'), (6, 8, 'plaster2'), (5, 8, 'plaster2'), (1, 14, 'plaster2')], [(3, 7), (4, 7), (11, 9), (8, 4)])
    blades(im, (0, 1, 1, 'grass'), (4, 1, 1, 'grass'), (5, 2, 2, 'grass'), (8, 1, 1, 'grass'), (12, 2, 2, 'grass'),
           (13, 1, 1, 'grass'), (7, 0, 1, 'grasslight'), (14, 0, 1, 'moss'))


# --- Water ------------------------------------------------------------------------------------

# x, y, width, token, and how far the ripple drifts to the second frame.
RIPPLES = [
    (2, 1, 7, 'water', 2), (4, 2, 3, 'water', 2), (12, 3, 5, 'teal0', -1), (11, 6, 6, 'water', 3), (13, 5, 2, 'waterlight', 3),
    (3, 8, 5, 'teal0', 1), (5, 10, 8, 'water', 1), (7, 11, 4, 'water', 1), (14, 13, 4, 'water', -2), (8, 14, 4, 'teal0', 1),
]


@family.frame('water_0', 16, 16, frame=0)
@family.frame('water_1', 16, 16, frame=1)
def water(im, frame):
    rect(im, 0, 0, T, T, 'teal1')
    for x, y, w, token, drift in RIPPLES:
        px(im, token, *(((x + i + drift * frame) % T, y) for i in range(w)))


# --- Shores: drawn over the moving water, so they stay clear where it shows ----------------------

# How far the edge of the land wanders, pixel by pixel along it.
WANDER = (0, 0, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0)


def waterside(im, depth):
    """depth(x, y): pixels into the land; below 0 it is water."""
    for y in range(T):
        for x in range(T):
            d = math.floor(depth(x, y))
            if d >= 1:
                px(im, 'grasslight' if d == 1 and threshold(x, y) < 0.7 else 'grass', (x, y))
            elif d == 0:
                px(im, 'moss', (x, y))
            elif d == -1 and (x + y) % 7 < 5:
                px(im, 'waterlight', (x, y))
            elif d >= -3 and threshold(x, y) < 0.9 + d * 0.2:
                px(im, 'water', (x, y))


@family.frame('shore_top', 16, 16)
def shore_top(im):
    waterside(im, lambda x, y: y - 13 + WANDER[x])
    blades(im, (1, 13, 4, 'moss'), (3, 13, 8, 'moss'), (4, 13, 3, 'moss'), (6, 13, 6, 'moss'), (11, 13, 3, 'moss'), (13, 13, 6, 'moss'),
           (3, 6, 1, 'grass'), (6, 9, 1, 'grass'), (13, 9, 1, 'grass'))


def flipped(im, draw):
    left = Image.new('RGBA', im.size)
    draw(left)
    im.paste(ImageOps.mirror(left))


@family.frame('shore_left', 16, 16)
def shore_left(im):
    waterside(im, lambda x, y: x - 13 + WANDER[y])
    blades(im, (11, 7, 5, 'moss'), (12, 8, 4, 'moss'), (11, 2, 1, 'grass'))


family.frame('shore_right', 16, 16, draw=shore_left)(flipped)


def lily(im, x, y):
    spr(im, x, y, ['.Ggg.', 'Gg.gm', '.ggm.'], {'G': 'grasslight', 'g': 'grass', 'm': 'moss'})


@family.frame('shore_corner_tl', 16, 16)
def shore_corner_tl(im):
    waterside(im, lambda x, y: 4 - math.hypot(17 - x, 17 - y))
    lily(im, 3, 9)
    lily(im, 8, 4)


family.frame('shore_corner_tr', 16, 16, draw=shore_corner_tl)(flipped)


def bank(im, x0):
    """The side of the land that faces us, from x0 to the right: grass, wet earth, the waterline."""
    w = T - x0
    rect(im, x0, 0, w, 1, 'grass')
    rect(im, x0, 1, w, 1, 'grasslight')
    rect(im, x0, 2, w, 2, 'mud')
    rect(im, x0, 4, w, 2, 'wood2')
    rect(im, x0, 6, w, 1, 'wood1')
    for x in range(x0, T):
        if threshold(x, 3) < 0.4:
            px(im, 'plaster0', (x, 3))
        if (x + 1) % 7 < 5:
            px(im, 'waterlight', (x, 7))
        if threshold(x, 8) < 0.7:
            px(im, 'water', (x, 8))
        if threshold(x, 9) < 0.35:
            px(im, 'water', (x, 9))


@family.frame('bank_front', 16, 16)
def bank_front(im):
    bank(im, 0)
    for x, h in ((1, 2), (2, 3), (5, 1), (7, 2), (10, 1), (11, 3), (12, 1), (15, 2)):
        rect(im, x, 1, 1, h, 'grass')
        px(im, 'moss', (x, 1 + h))
    px(im, 'plaster1', (4, 4), (9, 5), (13, 3))


@family.frame('bank_corner_bl', 16, 16)
def bank_corner_bl(im):
    bank(im, 13)
    for y in range(8):
        px(im, 'moss' if y < 2 else 'wood1', (12, y))
        if y % 7 < 5:
            px(im, 'waterlight', (11, y))
        if threshold(10, y) < 0.7:
            px(im, 'water', (10, y))
    lily(im, 5, 10)


family.frame('bank_corner_br', 16, 16, draw=bank_corner_bl)(flipped)


# --- Plants and the stump: outlined, feet on row 14 ----------------------------------------------

LEAF = {'H': 'glowhot', 'M': 'mint', 'w': 'waterlight', 'd': 'leaf1', 'D': 'leaf0', 'm': 'moss', 'g': 'grass', 'G': 'grasslight'}


@family.frame('node_mintbush', 16, 16)
def node_mintbush(im):
    """Five pale leaves on a dark heart: green on green, so the brightness has to tell it."""
    spr(im, 0, 0, [
        '................',
        '.......M........',
        '......HMM.......',
        '..M...HMg...M...',
        '.HMM.dHMgd.HMM..',
        '.HMMMdMMgdHMMMg.',
        '.MHMMMdMdHMMMgg.',
        '..gMHMMddMMMgg..',
        '...ggMMddMgggd..',
        '..HMMdgddgdHMM..',
        '.HMMMMMddHMMMMg.',
        '.MMHHMMgdMMHMMg.',
        '..gMMMggDgMMMg..',
        '...ggggDDDggg...',
        '....DDDDDDDD....',
        '................',
    ], LEAF)
    outline(im)


@family.frame('node_glowcaps', 16, 16)
def node_glowcaps(im):
    spr(im, 0, 0, [
        '................',
        '.....hhcc.......',
        '...hhhccccc.....',
        '..hhcchhccccw...',
        '..hccchhcccww...',
        '..ccccccchcww...',
        '..wwwwwwwwwww...',
        '...tbsbsbst.hc..',
        '.....bbsS..hhcc.',
        '.....bbsS..hccw.',
        '.hc..bbsS..wwww.',
        '.ccw.bbsS...bs..',
        '.wwt.bbsS...bs..',
        '..bsmbbsSmm.bsm.',
        '.mmmmmmmmmmmmm..',
        '................',
    ], {'h': 'glowhot', 'c': 'glow', 'w': 'waterlight', 't': 'water', 'b': 'bone', 's': 'boneshade', 'S': 'plaster2', 'm': 'moss'})
    outline(im)


@family.frame('node_reedclump', 16, 16)
def node_reedclump(im):
    """Two cattails in a stand of upright straw blades, green in the gaps."""
    spr(im, 0, 0, [
        '................',
        '....o...........',
        '...ow....y.o....',
        '...ow.y..yow....',
        '...ow.y.yyow.y..',
        '.y.ow.yyygow.y..',
        '.yy.r.yygyow.yy.',
        '..yyrgyygyr.yy..',
        '..gyrgyyyyrgyy..',
        '..gyrygyygrgyg..',
        '..gyyrygyyryyg..',
        '...gyrygyyrygg..',
        '...gsyrsyrssg...',
        '..gGssrsgrssgG..',
        '.gGggsgggsggGgg.',
        '................',
    ], {'o': 'wood2', 'w': 'wood4', 'r': 'wood5', 'y': 'reed', 's': 'wood4', 'g': 'moss', 'G': 'grasslight'})
    outline(im)


@family.frame('node_stump', 16, 16)
def node_stump(im):
    spr(im, 0, 0, [
        '................',
        '................',
        '....7777766.....',
        '..7766666666G...',
        '..765555556GGg..',
        '..765677656gGg..',
        '..7656556566g4..',
        '..56655556654...',
        '..45566666542...',
        '..44455554421...',
        '..4w42w442w21...',
        '..4w42w4w2w21...',
        '..4w42wwww221G..',
        '.4ww2ww22w221g..',
        '.w22.22..w2.221.',
        '................',
    ], {'7': 'wood7', '6': 'wood6', '5': 'wood5', '4': 'wood4', 'w': 'wood', '2': 'wood2', '1': 'wood1', 'G': 'grasslight', 'g': 'grass'})
    outline(im)


@family.frame('node_emberplant', 16, 16)
def node_emberplant(im):
    """Three glowing buds on dark leaves."""
    spr(im, 0, 0, [
        '................',
        '.......f........',
        '......fEe.......',
        '......Eee..f....',
        '..f..eEeec.Ee...',
        '..Ee.eeec.eEec..',
        '.eEec.cc..eeec..',
        '.eeec.G...ccG...',
        '..cc..gG..gg....',
        '.GGg.ggd.ggdGGg.',
        '.dgGGggdgGGgggd.',
        '..dggggdgggggd..',
        '.GGddgggggddGGg.',
        '.dgggdggdgggggd.',
        '..dddd.dd.dddd..',
        '................',
    ], {'f': 'flame', 'E': 'emberhot', 'e': 'ember', 'c': 'clay', 'G': 'grasslight', 'g': 'moss', 'd': 'leaf1'})
    outline(im)


# --- Garden -------------------------------------------------------------------------------------

SPOTS = {'sprout': ((3, 3), (9, 3), (3, 7), (9, 7)), 'ready': ((2, 1), (8, 1), (5, 6))}
CROPS = {
    ('sprout', 'mint'): ['M..M', 'gMMg', '.dd.'],
    ('sprout', 'glowcap'): ['hccw', '.bs.', '.dd.'],
    ('sprout', 'emberroot'): ['G..G', '.gg.', '.ee.'],
    ('ready', 'mint'): ['..HM..', '.HMMg.', 'HMMMMg', 'MMgMMg', '.gMMg.', '..dd..'],
    ('ready', 'glowcap'): ['..hc..', '.hhcc.', 'hccccw', 'wwwwww', '..bs..', '..bs..'],
    ('ready', 'emberroot'): ['G.G..G', '.gGgG.', '.dggd.', '.EEee.', '.Eeec.', '..ec..'],
}
CROP_INK = {**LEAF, 'h': 'glowhot', 'c': 'glow', 'b': 'bone', 's': 'boneshade', 'e': 'ember', 'E': 'emberhot'}


def bed(im, stage=None, crop=None):
    """Tilled rows in a frame of boards."""
    rect(im, 1, 2, 14, 12, 'wood4')
    rect(im, 1, 2, 14, 1, 'wood6')
    rect(im, 1, 3, 1, 9, 'wood5')
    rect(im, 14, 3, 1, 9, 'wood')
    rect(im, 1, 12, 14, 2, 'wood')
    rect(im, 1, 12, 14, 1, 'wood5')
    rect(im, 2, 3, 12, 9, 'wood2')
    for y in (3, 6, 9):
        rect(im, 2, y, 12, 1, 'wood1')
    for x, y in ((3, 4), (6, 4), (11, 4), (5, 7), (8, 7), (12, 7), (3, 10), (9, 10), (10, 10)):
        px(im, 'wood', (x, y))
    if stage:
        for i, (x, y) in enumerate(SPOTS[stage]):
            art = CROPS[stage, crop]
            legend = {**CROP_INK, 'c': 'clay'} if crop == 'emberroot' else CROP_INK
            for dx, dy in ((-1, 0), (1, 0), (0, 1)) if stage == 'ready' else ():
                spr(im, x + dx, y + dy, art, dict.fromkeys(legend, 'outline'))
            spr(im, x, y, art, legend)
    outline(im)


family.frame('bed_empty', 16, 16)(bed)
for stage, crop in CROPS:
    family.frame(f'bed_{stage}_{crop}', 16, 16, stage=stage, crop=crop)(bed)


# --- The hut and the signpost ----------------------------------------------------------------------

THATCH = ('wood2', 'wood4', 'wood5', 'reed', 'wood7')


def thatch(im):
    """Courses of straw from the ridge (row 3) to the eaves (row 28), the light side on the left."""
    for y in range(3, 29):
        left = round(13 - 12 * ((y - 3) / 25) ** 0.85)
        for x in range(left, 48 - left):
            course, row = divmod(y - 3 + (x * 5 + x // 3) % 7 // 5, 5)
            strand = (x * 7 + course * 5 + (x // 2 + course) % 3) % 13
            tone = (1, 2, 3, 3, 4)[row]
            if strand < 3:
                tone -= 1
            elif strand == 7 and row == 3:
                tone = 4
            elif row == 4 and strand > 8:
                tone = 3
            if x > 35 - (y - 3) // 6:
                tone -= 1
            px(im, THATCH[1 if x in (left, 47 - left) else max(tone, 0)], (x, y))
    # The ridge: a rolled bundle, tied down.
    rect(im, 13, 2, 22, 1, 'wood7')
    rect(im, 12, 3, 24, 2, 'wood5')
    rect(im, 12, 5, 24, 1, 'wood2')
    for x in range(15, 35, 5):
        px(im, 'wood2', (x, 2), (x + 1, 3), (x, 4))
    # Moss where the roof stays wet.
    for x, y, w in ((38, 23, 4), (37, 24, 7), (40, 25, 5), (41, 26, 3), (4, 25, 3), (3, 26, 5), (30, 11, 3), (31, 12, 6)):
        rect(im, x, y, w, 1, 'grass')
        px(im, 'grasslight', (x + 1, y))
        px(im, 'moss', (x + w - 1, y))
    # The eaves hang over the wall in tufts.
    for x in range(2, 46):
        n = (x * 5 + x // 4) % 7
        px(im, 'wood4' if n < 4 else 'wood5', (x, 29))
        if n in (0, 3, 5):
            px(im, 'wood2', (x, 30))


def chimney(im):
    rect(im, 33, 2, 6, 10, 'stone3')
    rect(im, 32, 1, 8, 2, 'stone4')
    rect(im, 32, 1, 8, 1, 'stone5')
    rect(im, 34, 1, 4, 1, 'stone0')
    for x, y, w in ((33, 5, 3), (36, 7, 3), (33, 9, 4)):
        rect(im, x, y, w, 1, 'stone2')
        px(im, 'stone4', (x + 1, y + 1))
    rect(im, 38, 3, 1, 9, 'stone2')
    rect(im, 33, 11, 6, 1, 'wood2')


def hut_window(im, x):
    """7 px wide, lamplight inside, a sill with herbs."""
    rect(im, x, 32, 7, 8, 'wood1')
    rect(im, x + 1, 33, 5, 5, 'emberhot')
    rect(im, x + 1, 33, 2, 2, 'flame')
    rect(im, x + 1, 37, 5, 1, 'ember')
    rect(im, x + 3, 33, 1, 5, 'wood2')
    rect(im, x + 1, 35, 5, 1, 'wood2')
    rect(im, x - 1, 39, 9, 1, 'wood5')
    rect(im, x - 1, 40, 9, 1, 'wood2')
    spr(im, x, 37, ['G..g..G', 'gGrgGrg'], {**GRASS, 'G': 'grasslight', 'r': 'heart'})


@family.frame('hut', 48, 48)
@family.frame('hut_board', 48, 48, board=True)
@family.frame('hut_lantern', 48, 48, board=True, lantern=True)
def hut(im, board=False, lantern=False):
    """The door (columns 19-28) and the base line are where the game and its light expect them."""
    # Plaster between posts over a wainscot, like the shop inside.
    rect(im, 4, 29, 40, 16, 'plaster3')
    for x, y, w in ((7, 34, 1), (13, 38, 2), (5, 36, 1), (34, 34, 1), (41, 37, 2), (30, 36, 1), (17, 36, 1)):
        rect(im, x, y, w, 1, 'plaster4')
        rect(im, x, y + 2, w, 1, 'plaster2')
    rect(im, 4, 29, 40, 2, 'plaster0')
    rect(im, 4, 31, 40, 1, 'plaster2')
    rect(im, 4, 41, 40, 4, 'wood')
    rect(im, 4, 41, 40, 1, 'wood5')
    for x in range(7, 44, 4):
        rect(im, x, 42, 1, 3, 'wood2')
    for x in (4, 15, 31, 42):
        rect(im, x, 30, 2, 15, 'wood')
        rect(im, x, 31, 1, 14, 'wood4')
        rect(im, x, 30, 2, 1, 'wood1')
    rect(im, 3, 45, 42, 2, 'stone2')
    for x in range(3, 45, 5):
        rect(im, x, 45, 4, 1, 'stone4' if x % 2 else 'stone3')
        rect(im, x, 46, 4, 1, 'stone3' if x % 2 else 'stone2')
    for x in (5, 6, 12, 33, 40, 41):
        px(im, 'grass', (x, 45))
        px(im, 'moss', (x, 46))
    hut_window(im, 7)
    hut_window(im, 34)
    # Door.
    rect(im, 19, 33, 10, 13, 'wood1')
    rect(im, 20, 34, 8, 12, 'wood')
    for x in (20, 23, 26):
        rect(im, x, 34, 1, 12, 'wood4')
    for x in (22, 25):
        rect(im, x, 34, 1, 12, 'wood2')
    rect(im, 22, 36, 4, 4, 'wood1')
    rect(im, 23, 36, 2, 4, 'emberhot')
    rect(im, 22, 37, 4, 2, 'emberhot')
    px(im, 'flame', (23, 37))
    px(im, 'coin', (26, 41))
    rect(im, 18, 46, 12, 1, 'stone5')
    thatch(im)
    chimney(im)
    # The awning wears the red of the shop's tablecloths.
    for i in range(6):
        x = 18 + 2 * i
        light, dark = ('red2', 'red1') if i % 2 == 0 else ('bone', 'boneshade')
        rect(im, x, 30, 2, 3, light)
        rect(im, x, 33, 2, 1, dark)
    rect(im, 18, 29, 12, 1, 'wood1')
    if board:
        rect(im, 14, 18, 20, 9, 'outline')
        rect(im, 15, 19, 18, 7, 'wood4')
        rect(im, 15, 19, 18, 1, 'wood6')
        rect(im, 16, 20, 16, 5, 'teal1')
        spr(im, 16, 20, [
            '.b..bbb.bbb.b..b',
            '.b..b...b...bb.b',
            '.g..bb..bb..b.bb',
            'ghg.b...b...b..b',
            'ggg.b...bbb.b..b',
        ], {'b': 'bone', 'g': 'ember', 'h': 'flame'})
    if lantern:
        # As on the shop's walls; its flame is where LIGHTING.at.hutLantern lights it (35, 25).
        rect(im, 34, 19, 3, 1, 'stone1')
        rect(im, 35, 20, 1, 1, 'stone1')
        rect(im, 33, 21, 5, 1, 'stone2')
        rect(im, 32, 22, 7, 6, 'stone1')
        rect(im, 33, 22, 5, 6, 'ember')
        rect(im, 34, 22, 3, 6, 'emberhot')
        rect(im, 35, 23, 1, 4, 'flame')
        rect(im, 32, 28, 7, 1, 'stone1')
        rect(im, 34, 29, 3, 1, 'stone2')
    outline(im)


@family.frame('signpost', 16, 24)
def signpost(im):
    """Land for sale to the right: a coin and an arrow."""
    rect(im, 6, 11, 3, 11, 'wood')
    rect(im, 6, 11, 1, 11, 'wood5')
    rect(im, 8, 11, 1, 11, 'wood2')
    spr(im, 1, 2, [
        '666666666666..',
        '5bbbbbbbbbbs..',
        '5b$$bbbbrbbbs.',
        '5$$c$rrrrrbbbs',
        '5b$$bbbbrbbbs.',
        '5bbbbbbbbbbs..',
        '444444444444..',
    ], {'6': 'wood6', '5': 'wood5', '4': 'wood', 'b': 'bone', 's': 'boneshade', '$': 'coin', 'c': 'coinshade', 'r': 'red2'})
    rect(im, 6, 9, 3, 1, 'wood2')
    spr(im, 3, 20, ['...g..g..', '.Ggg.gGg.', 'gGgggggGg'], {'G': 'grasslight', 'g': 'moss'})
    outline(im)


# --- Previews -------------------------------------------------------------------------------------

def variant(names, x, y):
    """pick() of src/render/scenes/GameScene.ts, so that the mix is the game's."""
    def imul(a, b):
        return a * b & 0xffffffff
    h = imul(x, 374761393) + imul(y, 668265263) & 0xffffffff
    signed = h - (h >> 31 << 32)
    h = imul((h ^ signed >> 13) & 0xffffffff, 1274126177)
    return names[(h ^ h >> 16) % len(names)]


def previews(frames, screens):
    """12x8 tiles: a small island with every piece of shore, by day and at dusk."""
    field = Image.new('RGBA', (12 * T, 8 * T))
    grass = ['grass_0'] * 5 + ['grass_1'] * 2 + ['grass_2'] * 3
    side = {(0, 0): 'shore_corner_tl', (11, 0): 'shore_corner_tr', (0, 7): 'bank_corner_bl', (11, 7): 'bank_corner_br'}
    for y in range(8):
        for x in range(12):
            if 0 < x < 11 and 0 < y < 7:
                names = [variant(['road_0', 'road_1'] if y == 6 else grass, x + 9, y + 5)]
            else:
                edge = 'shore_top' if y == 0 else 'bank_front' if y == 7 else 'shore_left' if x == 0 else 'shore_right'
                names = ['water_0', side.get((x, y), edge)]
            for name in names:
                field.alpha_composite(frames[name], (x * T, y * T))
    things = [('hut_lantern', 1, 3, 3), ('bed_empty', 4, 2, 1), ('bed_sprout_mint', 5, 2, 1), ('bed_sprout_glowcap', 6, 2, 1),
              ('bed_sprout_emberroot', 4, 3, 1), ('bed_ready_mint', 5, 3, 1), ('bed_ready_glowcap', 6, 3, 1), ('bed_ready_emberroot', 7, 3, 1),
              ('player_down_0', 2, 4, 1), ('node_mintbush', 8, 1, 1), ('node_glowcaps', 9, 2, 1), ('node_reedclump', 4, 5, 1),
              ('node_stump', 6, 5, 1), ('node_emberplant', 8, 5, 1), ('mudlet_0', 9, 4, 1), ('signpost', 10, 4, 1)]
    shade = Image.new('RGBA', field.size)
    for name, x, y, w in things:
        if not name.startswith('bed'):
            ImageDraw.Draw(shade).ellipse([x * T, y * T + 13, (x + w) * T - 1, y * T + 17], fill=COLOURS['ink'] + (89,))
    field.alpha_composite(shade)
    for name, x, y, w in things:
        im = frames[name]
        field.alpha_composite(im, (x * T + (w * T - im.width) // 2, (y + 1) * T - im.height))
    lamp, caps = (16 + 35, 16 + 25), (9 * T + 8, 2 * T + 9)
    dusk = preview.light(field, 'ambdusk', [(2 * T + 8, 4 * T + 8, 84, 'lightwarm', 0.85), (*lamp, 80, 'lightwarm', 0.8), (*caps, 30, 'lightglow', 0.5)],
                         glows=[(*caps, 6, 'lightglow', 0.5)])
    return {'outdoor_field': preview.enlarge(field, 3), 'outdoor_field_dusk': preview.enlarge(dusk, 3)}
