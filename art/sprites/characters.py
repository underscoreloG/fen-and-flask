"""Characters (specs/wp/WP15): the player, the customers, the mudlet, the toads and the bubbles.

Every person is one body (BODY, LEGS, arms) dressed by a Look: colours, a hat per direction and what
they wear or carry. Light falls from the top left. The side view faces right; the game flips it.
The game also mirrors the player's front and back stride, so those stay even above the legs.
"""
import random
from dataclasses import dataclass, field

from PIL import Image, ImageChops, ImageOps

from lib import preview
from lib.draw import outline, px, rect, spr
from lib.family import Family
from lib.materials import flagstones, planks
from lib.palette import COLOURS

DIRS = ('down', 'up', 'side')
TYPES = ('traveller', 'courier', 'haggler', 'herbalist')
REACTIONS = ('delighted', 'happy', 'grumbling', 'refuses')

EXPECTED = [
    *(f'player_{d}_{p}' for d in DIRS for p in ('0', '1', 'swing', 'swing_copper')),
    *(f'customer_{t}_{d}_{f}' for t in TYPES for d in DIRS for f in (0, 1)),
    *(f'face_{t}' for t in TYPES),
    *(f'mudlet_{f}' for f in (0, 1)),
    *(f'toad_{t}_{f}' for t in ('counter', 'counter2', 'garden', 'basket', 'basket2') for f in (0, 1)),
    *(f'bubble_{r}' for r in REACTIONS), 'bubble_wait',
    *(f'react_{r}' for r in REACTIONS),
]

family = Family()


# --- The body ---------------------------------------------------------------------------------
# h H hair, s S skin, e eye, a collar, D c C coat dark to light, l belt, t trousers, b B boots.

BODY_TOP = 6
BODY = {
    'down': [
        '....hSSSSSSh....',
        '....hsessesh....',
        '....sSssssSs....',
        '.....ssssSS.....',
        '.....aaaaaA.....',
        '....CCccccDD....',
        '.....DccccD.....',
        '.....DCcccD.....',
        '.....DCcccD.....',
        '.....DccccD.....',
        '.....llllll.....',
        '....CcccccDD....',
        '....CcDccDcD....',
        '...CccDcDDcDD...',
    ],
    'up': [
        '....hHHhhhhh....',
        '....hHHhhhhh....',
        '....hHhhhhhh....',
        '.....hSSSSh.....',
        '.....aaaaaA.....',
        '....CCccccDD....',
        '.....CCcccD.....',
        '.....CccccD.....',
        '.....CccccD.....',
        '.....DccccD.....',
        '.....llllll.....',
        '....CcccccDD....',
        '....CccDccDD....',
        '...CccDDcccDD...',
    ],
    'side': [
        '....hhhhSSSS....',
        '....Hhhssses....',
        '....hhSssssss...',
        '.....hssssS.....',
        '.....aaaaA......',
        '....CCccccD.....',
        '....CcccccDD....',
        '....CcccccDD....',
        '....CcccccDD....',
        '....CcccccD.....',
        '.....llllll.....',
        '....CcccccD.....',
        '...CCcccccDD....',
        '...CcDDcccDD....',
    ],
}

LEGS_TOP = 20
LEGS = {
    ('front', 'stand'): ['.....tt..tt.....', '....Bbb..Bbb....', '....Bbb..Bbb....'],
    # The game never mirrors a customer: one foot is behind when standing, so that the feet take turns.
    ('customer', 'stand'): ['....Bbb..tt.....', '....Bbb..Bbb....', '.........Bbb....'],
    # The stride sinks the body 1 px: the hem hides the first row.
    ('front', 'stride'): ['................', '....Bbb..Bbb....', '....Bbb.........'],
    ('side', 'stand'): ['......tttt......', '......Bbbb......', '......Bbbbb.....'],
    ('side', 'stride'): ['................', '....Bbt..tBb....', '....Bb....Bbb...'],
}

# Side view, over the body: the near arm hanging, and swung forward.
ARM_TOP = 12
ARM = {
    'stand': ['......DCcD......', '......DCcD......', '......DccD......', '.......ss.......', '.......sS.......'],
    'stride': ['......CCc.......', '......CcccD.....', '......DcccDss...', '.......DDDDsS...'],
}


@dataclass
class Look:
    """What makes a person of the shared body. All maps are 16 wide, on the standing pose."""
    colours: dict
    hat: dict  # direction -> rows from row 1
    over: dict = field(default_factory=dict)  # direction -> (first row, rows), over the body
    under: dict = field(default_factory=dict)  # the same, behind it
    elbows: int = 0  # how far they stick out


def ramp(coat, hair, hat, collar, belt='wood1', boots=('wood2', 'wood4'), trousers='wood0', **more):
    return {
        **dict(zip('DcC', coat)), **dict(zip('hH', hair)), **dict(zip('123', hat)), **dict(zip('Aa', collar)),
        **dict(zip('bB', boots)), 'l': belt, 't': trousers, 's': 'skin', 'S': 'skinshade', 'e': 'ink',
        **more,
    }


def arms(im, look, lift, right=True):
    """Front and back view: sleeves bowed out from the shoulder, hands in at the hips, the left lifted."""
    c = look.colours
    for side, x, hand in ((-1, 3, 15 - lift), (1, 11, 15))[:1 + right]:
        for y in range(12, hand):
            out = side * look.elbows if y > 12 else 0
            px(im, c['C'], (x + out, y))
            px(im, c['c'] if side < 0 else c['D'], (x + 1 + out, y))
        px(im, 'skin', (x - side, hand), (x - side + 1, hand), (x - side, hand + 1))
        px(im, 'skinshade', (x - side + 1, hand + 1))


def person(im, look, direction, pose, blade=None):
    """pose: stand, stride or swing; a swing takes the two colours of the sickle's blade."""
    front = 'side' if direction == 'side' else 'front'
    swing = pose == 'swing'
    stride = pose == 'stride' or (swing and front == 'side')
    body = Image.new('RGBA', im.size)
    for y, rows in (look.under.get(direction, (0, [])), (BODY_TOP, BODY[direction])):
        spr(body, 0, y, rows, look.colours)
    if front == 'front':
        arms(body, look, int(stride), right=not swing)
    spr(body, 0, *look.over.get(direction, (0, [])), look.colours)
    if front == 'side' and not swing:
        spr(body, 0, ARM_TOP, ARM[pose], look.colours)
    spr(body, 0, 1, look.hat[direction], look.colours)
    planted = 'customer' if look is not PLAYER and front == 'front' and not stride else front
    spr(im, 0, LEGS_TOP, LEGS[planted, 'stride' if stride else 'stand'], look.colours)
    im.alpha_composite(body, (0, 1) if stride else (0, 0))
    if swing:
        tool = Image.new('RGBA', im.size)
        y, rows = SWING[direction]
        spr(tool, 0, y, rows, {**look.colours, 'T': blade[0], 'd': blade[1], 'o': 'wood4'})
        # Its outline shows on the body only: the last outline closes the figure.
        halo = tool.copy()
        outline(halo)
        im.paste(halo, (0, 0), ImageChops.multiply(halo.getchannel('A'), im.getchannel('A')))
        im.alpha_composite(tool)
    outline(im)


# The arm that swings and the sickle in its hand, over the body, with an outline of its own.
SWING = {
    'down': (12, [
        '...........Cc...', '...........cc...', '..........ccD...', '.........ssD....', '.........sS.....', '..T......oo.....',
        '..TT.....oT.....', '..dTT...TTd.....', '...dTTTTTd......', '....ddddd.......',
    ]),
    'up': (1, [
        '..........TTT...', '.........Td.TT..', '............dT..', '............dT..', '............oo..', '............ss..',
        '............sS..', '............cD..', '...........CcD..', '...........CcD..', '...........cD...',
    ]),
    'side': (13, [
        '......CCc....T..', '......Cccc..oTT.', '......DcccDss.T.', '.......DDDDsS.T.', '.............TT.', '............TTd.', '..........TTdd..',
    ]),
}

STRAW = [
    '.....333222.....',
    '....33222221....',
    '....32222221....',
    '..334444444421..',
    '.33222222222221.',
    '..122222222211..',
]
# Lit evenly: the game mirrors every other stride of the front and back view.
STRAW_EVEN = [
    '.....233332.....',
    '....23333332....',
    '....22222222....',
    '..224444444422..',
    '.12222222222221.',
    '..112222222211..',
]
PLAYER = Look(
    ramp(('water', 'waterlight', 'mint'), ('wood1', 'wood2'), ('coinshade', 'reed', 'wood7'), ('clay', 'ember'), **{'4': 'red2', '$': 'coin', 'w': 'plaster4'}),
    {'down': STRAW_EVEN, 'up': STRAW_EVEN, 'side': STRAW},
    over={'down': (11, ['......wwww......', '.......ww.......', '................', '................', '................', '.......$$.......'])},
)

FELT = [
    '.....33.222.....',
    '.....332222.....',
    '..3..322221..1..',
    '..3344444442211.',
    '...3222222221...',
]
CAP = [
    '......3322......',
    '.....332222.....',
    '....33222221....',
    '....32222221....',
    '....22222211....',
]
BOWLER = [
    '.....332222.....',
    '....33222221....',
    '....32222221....',
    '...344444442....',
    '...2222222211...',
]
POINTED = [
    '.........222....',
    '.......3222.1...',
    '......32222.....',
    '.....3444441....',
    '..332222222211..',
]
CUSTOMERS = {
    # Orange coat, brown felt hat with a pale band, a pack with a blanket roll.
    'traveller': Look(
        ramp(('red2', 'clay', 'ember'), ('wood2', 'wood4'), ('wood', 'woodlight', 'wood6'), ('plaster3', 'plaster4'),
             **{'4': 'bone', 'p': 'wood', 'P': 'wood4', 'q': 'wood2', 'r': 'wood5', 'R': 'wood6'}),
        {'down': FELT, 'up': FELT, 'side': FELT},
        over={
            'down': (11, ['.....q....q.....'] * 4),
            'up': (10, ['...RRRRRRRrr....', '...rrqrrrqrr....', '....PPPPPPp.....', '....PqqqqqP.....', '....PpPPpPp.....', '....qppppppq....']),
        },
        under={
            'down': (10, ['...R........r...', '..Rr........rr..']),
            'side': (10, ['.RRr............', '.Rrr............', '.PPP............', '.PPp............', '.Ppp............', '.qpp............']),
        },
    ),
    # Blue jacket, red cap, a satchel on a pale strap.
    'courier': Look(
        ramp(('night1', 'night', 'night3'), ('wood4', 'wood5'), ('red1', 'red2', 'heart'), ('boneshade', 'bone'),
             **{'v': 'red0', '$': 'coin', 'r': 'boneshade', 'p': 'wood4', 'P': 'wood6', 'q': 'wood2'}),
        {
            'down': [*CAP[:3], '....322$$221....', '....22222211....', '...vvvvvvvvvv...'],
            'up': CAP,
            'side': [*CAP[:4], '....222222211...', '.......vvvvvvv..'],
        },
        over={
            'down': (11, ['.....r..........', '......r.........', '.......r........', '........r.......', '.........r......', '.........PPPp...', '.........Pqqp...', '.........pppq...']),
            'up': (11, ['..........r.....', '.........r......', '........r.......', '.......r........', '......r.........', '...PPPp.........', '...Pqqp.........', '...pppq.........']),
            'side': (11, ['........r.......', '.......r........', '......r.........', '.....r..........', '.....r..........', '...PPPp.........', '...Pqqp.........', '...pppq.........']),
        },
    ),
    # Gold coat over a red waistcoat, brown bowler, a moustache, elbows out.
    'haggler': Look(
        ramp(('coinshade', 'coin', 'emberhot'), ('wood2', 'wood4'), ('wood1', 'wood2', 'wood'), ('boneshade', 'bone'),
             **{'4': 'heart', 'v': 'red2', 'V': 'red1', 'm': 'wood1'}),
        {'down': BOWLER, 'up': BOWLER, 'side': BOWLER},
        over={
            'down': (8, ['.....mmmmmm.....', '................', '......aaaA......', '......vaAV......', '......vvvV......', '......vcvV......', '......vvvV......', '......vcvV......']),
            'side': (8, ['.........mmm....', '................', '................', '.........vV.....', '..........vV....', '..........vV....', '..........vV....', '..........vV....']),
        },
        elbows=1,
    ),
    # Green robe, pointed hat, long white hair, a pale apron.
    'herbalist': Look(
        ramp(('moss', 'grass', 'grasslight'), ('boneshade', 'bone'), ('leaf0', 'leaf1', 'moss'), ('grasslight', 'leaf5'),
             **{'4': 'leaf5', 'w': 'plaster4', 'W': 'plaster3', 'g': 'leaf1'}),
        {'down': POINTED, 'up': POINTED, 'side': POINTED},
        over={
            'down': (8, ['....H......h....', '....H......h....', '....Hh....hh....', '....H......h....', '......w..W......', '......wwwW......', '......wwwW......', '......wwwW......', '.....llllll.....', '......wwwW......', '......wgwW......', '......wwWW......']),
            'up': (7, ['....HHhWhhhh....', '....HhhWhhWh....', '.....ShHhhS.....', '.......HW.......', '.......hH.......', '.......HW.......', '.......hH.......', '.......44.......', '.......Hh.......']),
            'side': (9, ['....Hh..........', '....Hhh.........', '....Hh..........', '....hh....wW....', '..........wW....', '..........wW....', '................', '................', '.........wW.....', '.........wwW....', '.........wwW....']),
        },
    ),
}


def register(prefix, look):
    for direction in DIRS:
        for frame, pose in ((0, 'stand'), (1, 'stride')):
            family.frame(f'{prefix}_{direction}_{frame}', 16, 24, look=look, direction=direction, pose=pose)(person)


register('player', PLAYER)
for facing in DIRS:
    for tool, blade in (('swing', ('bone', 'boneshade')), ('swing_copper', ('ember', 'clay'))):
        family.frame(f'player_{facing}_{tool}', 16, 24, look=PLAYER, direction=facing, pose='swing', blade=blade)(person)
for kind, their in CUSTOMERS.items():
    register(f'customer_{kind}', their)


# --- Faces for the notebook, on its dark panel ------------------------------------------------

FACES = {
    'traveller': ['..33.22.', '..33222.', '3.4444.1', '33222211', '.sesses.', '.SsssSS.', '..ssSS..', '.CaaaaD.'],
    'courier': ['..3322..', '.332222.', '.32$$21.', 'vvvvvvvv', '.sesses.', '.SsssSS.', '..ssSS..', '.CaaaaD.'],
    'haggler': ['..3322..', '.332222.', '.444444.', '22222211', '.sesses.', '.smmmmS.', '..ssSS..', '.CavvaD.'],
    'herbalist': ['....222.', '...322.1', '..44444.', '33222221', 'Hsessesh', 'HSsssSSh', 'H.ssSS.h', 'HCaaaaDh'],
}


def face(im, kind):
    spr(im, 0, 0, FACES[kind], CUSTOMERS[kind].colours)
    outline(im)


for kind in TYPES:
    family.frame(f'face_{kind}', 8, 8, kind=kind)(face)


# --- The mudlet: a heavy drop of plum mud with a sprout, looking right ------------------------

PLUM = {
    'd': 'plum0', 'P': 'plum1', 'p': 'plum', 'L': 'plumlight', 'b': 'bone', 'k': 'ink', 'g': 'grass', 'G': 'grasslight',
}
MUDLET = [
    [
        '................', '.......gG.......', '.....ppgppp.....', '...pLLpppppp....', '..pLLpppppppp...', '..pLpbbppbbpPP..',
        '.ppppbkppbkppPP.', '.ppppppkkkpppPP.', '.PpppppppppPPPP.', '.dPPPPPPPPPPPPd.', '..dddddddddddd..', '................',
    ],
    [
        '................', '......gG........', '.....ppgpp......', '....pLLpppp.....', '...pLLpppppP....', '...pLbbppbbPP...',
        '...ppbkppbkPP...', '...ppppppppPP...', '..ppppkkkppPPP..', '..PpppppPPPPPd..', '....dPP..PPd....', '................',
    ],
]


@family.frame('mudlet_0', 16, 12, pose=0)
@family.frame('mudlet_1', 16, 12, pose=1)
def mudlet(im, pose):
    spr(im, 0, 0, MUDLET[pose], PLUM)
    outline(im)


# --- The helper toads: green and brown; the second frame blinks and puffs its throat ----------

GREEN = {
    'a': 'leaf1', 'm': 'moss', 'g': 'grass', 'G': 'grasslight', 'Y': 'leaf5', '$': 'coin', 'k': 'ink',
    's': 'plaster3', 'S': 'plaster2', 'w': 'wood4', 'W': 'wood5', 'v': 'wood2',
}
TOAD = [
    '................', '..GGGg....gggm..', '..G$kgg..gg$km..', '..G$kgGGgggkkm..', '..Ggggggggggwm..', '.gaggGgggggwmam.',
    '.ggaaaaaaaaaamm.', '..ggssssssssmm..', '..gssssssssssm..', '.gGgssssssssgmm.', '.gGgSssssssSgmm.', '.gGmaSSSSSSagmm.',
    '..gg.m....g.mm..', '................',
]
TOAD_PUFF = [
    '................', '..GGGg....gggm..', '..Gggggggggggm..', '..GaagGGgggaam..', '..Ggggggggggwm..', '.gaggGgggggwmam.',
    '.ggaaaaaaaaaamm.', '.gssssssssssssm.', '.gsssssssssssSm.', '.gGssssssssssmm.', '.gGgSssssssSgmm.', '.gGmaSSSSSSagmm.',
    '..gg.m....g.mm..', '................',
]
TOAD_CAP = ['................', '......WWww......', '.....WWwwwv.....', '.....WwwwwvG....', '....vvvvvvvv....']
SPROUT = ['................', '.....YY..YY.....', '......YGGY......', '.......GG.......', '.......GG.......']

HERBS = {
    'g': 'grass', 'G': 'grasslight', 'm': 'moss', 'n': 'mint', 'r': 'reed', 'o': 'wood', 'e': 'ember',
}


def toad(im, frame, top=0, on_head=()):
    spr(im, 0, top, (TOAD, TOAD_PUFF)[frame], GREEN)
    spr(im, 0, 0, on_head, GREEN)


def basket(im, x, y, w, h):
    """Woven, a pale rim, the bottom corners cut."""
    for j in range(h):
        inset = 1 if j == h - 1 else 0
        for i in range(inset, w - inset):
            over = (i // 2 + j) % 2 == 0
            px(im, ('wood5' if over else 'wood') if i < w * 2 // 3 else ('wood4' if over else 'wood2'), (x + i, y + j))
    rect(im, x, y, w, 1, 'wood6')
    rect(im, x + 1, y + 1, w - 2, 1, 'wood2')


for f in (0, 1):
    @family.frame(f'toad_counter_{f}', 16, 14, frame=f)
    @family.frame(f'toad_counter2_{f}', 16, 16, frame=f, top=2, on_head=TOAD_CAP)
    @family.frame(f'toad_garden_{f}', 16, 16, frame=f, top=2, on_head=SPROUT)
    def sitting(im, frame, top=0, on_head=()):
        toad(im, frame, top, on_head)
        outline(im)

    @family.frame(f'toad_basket_{f}', 26, 16, frame=f)
    def small_basket(im, frame):
        toad(im, frame, 2)
        spr(im, 16, 7, ['..G..n..', '.Gg.nn.r', 'GgmGgnro'], HERBS)
        basket(im, 16, 10, 8, 5)
        outline(im)

    @family.frame(f'toad_basket2_{f}', 26, 16, frame=f)
    def big_basket(im, frame):
        toad(im, frame, 2)
        load = Image.new('RGBA', im.size)
        spr(load, 15, 1, ['...G...o..', '..Gg.n.r..', '.Ggmnn.re.', 'GgmGgnGree', 'gGgmnGgmeg'], HERBS)
        basket(load, 15, 6, 10, 9)
        outline(load)
        im.alpha_composite(load)
        outline(im)


# --- Bubbles: bone, with a tail; they sit above the light, so they are seen as they are --------

GLYPH = {
    'h': 'heart', 'H': 'bone', 'r': 'red2', 'm': 'moss', 'c': 'clay', 'x': 'red1',
}
BIG = {
    'delighted': ['.hh..hh.', 'hHhhhhhr', 'hhhhhhhr', '.hhhhhr.', '..hhhr..', '...hr...'],
    'happy': ['.mm..mm.', '.mm..mm.', '........', 'm......m', 'mm....mm', '.mmmmmm.'],
    'grumbling': ['cc....cc', '.cc..cc.', '..c..c..', '........', '.cccccc.', 'cc....cc'],
    'refuses': ['.xx..xx.', '..xxxx..', '...xx...', '..xxxx..', '.xx..xx.'],
}
SMALL = {
    'delighted': ['......', 'hh..hh', 'hhhhhh', '.hhhr.', '..hr..'],
    'happy': ['......', '.m..m.', '......', 'm....m', '.mmmm.'],
    'grumbling': ['c....c', '.c..c.', '......', '.cccc.', 'c....c'],
    'refuses': ['xx..xx', '.xxxx.', '..xx..', '.xxxx.', 'xx..xx'],
}


def bubble(im, h):
    """A rounded box 12 wide and h high, its tail in the 2 rows under it."""
    rect(im, 2, 0, 8, h, 'outline')
    rect(im, 1, 1, 10, h - 2, 'outline')
    rect(im, 0, 2, 12, h - 4, 'outline')
    rect(im, 2, 1, 8, h - 2, 'bone')
    rect(im, 1, 2, 10, h - 4, 'bone')
    rect(im, 2, h - 2, 8, 1, 'boneshade')
    spr(im, 3, h - 1, ['.b.', 'kbk', '.k.'], {'b': 'boneshade', 'k': 'outline'})


@family.frame('bubble_wait', 12, 14)
def bubble_wait(im):
    """The game draws the 8x8 item over columns 2-9, rows 1-8."""
    bubble(im, 11)


def reaction(im, kind):
    bubble(im, 10)
    spr(im, 2, 2, BIG[kind], GLYPH)


def react(im, kind):
    rect(im, 1, 0, 6, 7, 'outline')
    rect(im, 0, 1, 8, 5, 'outline')
    rect(im, 1, 1, 6, 5, 'bone')
    spr(im, 1, 6, ['kbk', '.k.'], {'b': 'bone', 'k': 'outline'})
    spr(im, 1, 1, SMALL[kind], GLYPH)


for kind in REACTIONS:
    family.frame(f'bubble_{kind}', 12, 12, kind=kind)(reaction)
    family.frame(f'react_{kind}', 8, 8, kind=kind)(react)


# --- Previews ---------------------------------------------------------------------------------

# Two walk frames, in ms: walkFrameTicks in src/data/tuning.ts, 9 for the player, 10 for customers.
PLAYER_MS, CUSTOMER_MS = 150, 170


def walk(frames, name, mirrored):
    """Down, up, side and side flipped, walking on the spot like in the game."""
    steps = []
    for step in range(4):
        out = Image.new('RGB', (4 * 20, 28), COLOURS['floor4'])
        for i, direction in enumerate((*DIRS, 'left')):
            im = frames[f'{name}_{"side" if direction == "left" else direction}_{step % 2}']
            if direction == 'left' or (mirrored and step == 3 and direction != 'side'):
                im = ImageOps.mirror(im)
            out.paste(im, (i * 20 + 2, 2), im)
        steps.append(preview.enlarge(out, 4))
    return steps


def on_floor(frames):
    """Every figure on both floors in the evening light: above with a lantern, below without."""
    names = [n for n in EXPECTED if n.startswith(('player', 'customer', 'mudlet', 'toad'))]
    half, rows = 176, 176
    room = Image.new('RGBA', (2 * half, rows))
    planks(room, random.Random('planks'), 0, 0, half, rows)
    flagstones(room, random.Random('stones'), half, 0, 2 * half, rows)
    for left in (0, half):
        x, y = left + 2, 28
        for name in names:
            im = frames[name]
            if x + im.width > left + half:
                x, y = left + 2, y + 28
            room.alpha_composite(im, (x, y - im.height))
            x += im.width + 1
    lanterns = [(x, 30, 102, 'lightwarm', 0.7) for x in (half // 2, half + half // 2)]
    out = Image.new('RGB', (2 * half, 2 * rows))
    out.paste(preview.light(room, 'ambnight', lanterns), (0, 0))
    out.paste(preview.light(room, 'ambnight'), (0, rows))
    return preview.enlarge(out, 3)


def previews(frames, screens):
    out = {'characters_on_floor': on_floor(frames), 'walk_player': (walk(frames, 'player', True), PLAYER_MS)}
    for kind in TYPES:
        out[f'walk_{kind}'] = (walk(frames, f'customer_{kind}', False), CUSTOMER_MS)
    return out
