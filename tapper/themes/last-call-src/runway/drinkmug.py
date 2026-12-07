"""The guests' drinking pictures with our glass mug in place of the board's.

    python3 runway/drinkmug.py THEME_DIR SHEET_PNG --pieces PIECES_DIR [--approved COPY_THEME_DIR]
    python3 runway/drinkmug.py THEME_DIR SHEET_PNG --glass --pieces PIECES_DIR [--approved COPY_THEME_DIR]

PIECES_DIR holds each board picture it reads, drawn from the person's own romset at the
game's size, one file a picture, outside any repo:

    gp theme look piece --game tapper sprite-customer-CODE --scale 1 -o PIECES_DIR/sprite-customer-CODE.png
    gp theme look piece --game tapper sprite-player-41 --scale 1 -o PIECES_DIR/sprite-player-41.png

for every CODE of DRINK (runway/drinkers.py). It reads no contact sheet: the kit's sheets now
draw each pose as its whole figure with its words above it, so a cell's top left 64 pixels are
no longer the picture (the bartender's mug corner came out 10 rows low, and seven guests failed
the corner check, which would have dropped their cuts from art.txt).

A whole run writes the rules in art.txt, the bands, and the glass pictures art.txt names
(glass-1f for the attract demo's guest, glass-24 for every guest in play, glass-player-41);
the other guests' glasses are drawn on SHEET_PNG only. With --glass it writes only the three
glass pictures, the bands and SHEET_PNG with the cowboy and the bartender holding theirs, and
leaves art.txt as it is. With --approved (either way), the hand cut out of the bartender's
glass is the approved picture's in that copy of the theme (the person's, under
~/.gameprinter/work/themes/last-call/theme), which the page draws in place of the board's;
glass-1f and glass-24 are cut for the board's cowboy, as only board bodies wear them (APPROVED).

How the board draws a guest drinking: his picture holds the mug's left part in its corner
(its own pixels x 22 to 31, y 3 to 11: BOX), a second picture beside him (code 24) is the
mug's right part, and the drink is a stack of up to six thin bands (bonus_object 15, each
2 pixels above the last, at his x + 33 to 41 and y + 6 to 21) that go one by one as he
drinks. So the drink going down is the game's own, in step on every level.

Ours: the board's mug is left out of his picture (`#+ recolor`, every colour number as
nothing in BOX, and the handle's two blues under his hand), picture 24 is drawn as nothing,
and an empty glass (mug-23 with its drink taken out, at the board's mug's size) is drawn
over him (`also`) where the board's mug was, its body round the bands and its handle on the
face toward us, in his fist. The bands are drawn as our amber (beer-15.png, and beer-15-left.png in the ballpark
where the board draws them on his other side), after him, so they fill the glass and
drain as the game takes them away. The glass has a hole wherever his own picture has a
pixel from the hand's rows down, so his hand holds it in front.

The check: a guest passes when at most 2 pixels of his own (a colour that is not the mug's
black, blues, red or white) lie in BOX. One that fails is left as the board draws him and
is named. SHEET_PNG shows every guest before and after (with four bands of drink), made
here from the same rules, to look at before the game is.
"""
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from drinkers import DRINK  # noqa: E402

# The theme's scale: art pixels a game pixel, THEME_SCALE in the environment, 2 when it is not set. The art
# pixel numbers below were written for scale 2; K multiplies each for another even scale. What only main()
# and the sheet use (held, board_picture, the checks' prints) is as written for scale 2.
S = int(os.environ.get('THEME_SCALE', '2'))
K = S // 2
BOX = (22, 3, 31, 11)
HAND_ROW = 12                      # from this row down his own pixels stay in front
BACK = (0x60, 0x60, 0x68)
MUG = {(0, 0, 0), (0, 0x92, 0xff), (0x24, 0x92, 0xff), (255, 0, 0), (255, 255, 255), (0, 0x49, 0x92)}
DEMO = ['1f']                      # the guests the attract demo shows drinking, as bonus_objects
ARM = {'ed': (22, 1, 31, 8)}       # guests whose own picture crosses the mug's corner: the corner's box
PLAYER_BOX = (22, 0, 31, 8)      # the mug's corner in the bartender's drinking picture
PLAYER_HAND_ROW = 9
ART_W = 48                         # game pixels of the art's width: 16 past the picture's right edge
# The glass's box in the guest's own pixels. The board's mug lies on its side, its mouth at
# his face and its base to the right (the owner, 2026-11-24: 'the original mug was sideways
# while they drink', of a first try that stood it upright): ours is mug-23 turned a quarter
# left, mouth at the box's left, base at its right.
GLASS = (22, 2, 45, 24)
# Its handle. The board's mug has its handle on the face toward the viewer, a loop his fist
# closes round (the corner of his picture, x 23 to 31 and y 3 to 12, his fist below it). A
# turned mug-23 put its side handle under the glass at the far end (the owner, 2026-11-30, of
# the cowboy: 'the original has the handle facing us / the update has our mug with handle
# facing down / that is the problem'). So mug-23's handle is taken off before it is turned, and
# a loop of glass is drawn on the body's near face, round his fist: his knuckles sit in its
# opening and his fingers, drawn in front of it, wrap its bars (the person, 2026-11-30, of a
# try whose loop sat above the fist: 'his hand holds nothing ... put the loop where his fist
# is'). The fists are read from the approved pictures of the person's copy of the theme
# (gp theme's pose editor, GENERATE and APPROVE), not from the board's box: the cowboy's
# (customer 1f with 24 beside it, bank 3) covers his own pixels x 25 to 34, y 12 to 18, the
# bartender's (player 41) x 24 to 31, y 9 to 15. Each loop is the fist's box and a game pixel
# more on every side, in the guest's own pixels.
FIST = (25, 12, 34, 18)
PLAYER_FIST = (24, 9, 31, 15)
HANDLE = (FIST[0] - 1, FIST[1] - 1, FIST[2] + 1, FIST[3] + 1)
PLAYER_HANDLE = (PLAYER_FIST[0] - 1, PLAYER_FIST[1] - 1, PLAYER_FIST[2] + 1, PLAYER_FIST[3] + 1)
# The approved pictures in a copy of the theme (--approved DIR, DIR/art/NAME.png, 32 game
# pixels a side at 2 art pixels each), with where each lies in the glass's art: his own and
# the one the board draws 32 to his right. Only the glasses a fitted picture still wears: the
# cowboy's (customer and scene_customer 1f and 24, bank 3) hold his own mug, drawn in them
# (runway/own_mug.py, test_held_mug.py), and art.txt lays no glass over them, so glass-1f and
# glass-24 are worn only by the board's own bodies and are cut for the board's picture.
APPROVED = {
    'glass-player-41': (('sprite-player-41', 0), ('sprite-bartender_part-24', 32 * S)),
}
HANDLE_BAR = 2                     # game pixels: the loop's thickness
HANDLE_EDGE = (58, 74, 100, 255)   # the glass's dark rim
HANDLE_LIT = (226, 236, 248)       # its lit glass, top left
HANDLE_SHADE = (138, 158, 186)     # its shaded glass, bottom right
# The drink's bands inside it: each a strip 2 game pixels high, as far apart as the board
# stacks them, so six fill the glass's inside and the top one goes first. In a band's own
# cell (which the board puts 12 right of the guest, or 22 left of him where it mirrors him).
BAND_ROWS = (30 * K, 34 * K)               # art pixels: a game pixel inside the glass's top wall
# Across, the drink lies between the loop and the base, as the original's lies between his
# fist and the mug's far end: the bands are drawn after him and the glass, so a band from the
# mouth's rim lay over the loop and his fist (2026-11-30, power-on frames 726 and 740).
BAND_X = ((HANDLE[2] + 1 - 12) * S, 60 * K)          # art pixels, the guest unmirrored
BAND_X_LEFT = (22 * K, 22 * K + 60 * K - BAND_X[0])          # art pixels, the guest mirrored: the same span


def emptied(mug):
    """mug-23 with no drink and no head: the amber and the foam turned to clear glass."""
    a = np.asarray(mug).astype(float).copy()
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    ys = np.arange(a.shape[0])[:, None] * np.ones((1, a.shape[1]))
    amber = (r > g + 25) & (g > b + 25) & (al > 0)
    foam = (r > 200) & (g > 190) & (b > 150) & (al > 0) & (ys < 22 * K)
    # The page draws the drink's bands under the glass, so the glass's inside is nearly clear
    # (at 104 of 255 the amber washed out); what makes it read as a mug is its rim, drawn
    # dark in glass_art (with a clear inside and no rim the owner saw the drink with no mug).
    glass = np.array([196, 222, 246, 46.0])
    for c in range(3):
        a[..., c] = np.where(amber | foam, glass[c] + (a[..., c] - glass[c]) * 0.1, a[..., c])
    a[..., 3] = np.where(amber | foam, glass[3], a[..., 3])
    a[:9 * K, :, 3] = np.where(foam[:9 * K], 0, a[:9 * K, :, 3])
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    return out.crop(out.getbbox())


def fitted(img, w, h):
    pre = np.asarray(img).astype(np.float32)
    al = pre[..., 3] / 255
    f = lambda ch: np.asarray(Image.fromarray(np.ascontiguousarray(ch), 'F').resize((w, h), Image.BOX))
    a = f(al)
    o = np.zeros((h, w, 4), np.uint8)
    for c in range(3):
        o[..., c] = np.clip(np.where(a > 0, f(pre[..., c] * al) / np.maximum(a, 1e-6), 0), 0, 255)
    o[..., 3] = np.where(a >= 0.4, np.clip(f(pre[..., 3]), 0, 255), 0)
    return Image.fromarray(o, 'RGBA')


def handleless(mug):
    """The mug with its side handle taken off: every column left of its body's wall (the first
    column solid over three quarters of its height) made clear. The picture keeps its size, so
    the body is fitted and placed as it was."""
    a = np.asarray(mug).copy()
    solid = a[..., 3] > 0
    wall = int(np.argmax(solid.sum(axis=0) >= 0.75 * a.shape[0]))
    a[:, :wall, 3] = 0
    return Image.fromarray(a, 'RGBA')


def ring_mask(box, dy=0):
    """The loop's pixels in the glass's art (two a game pixel) for a box in the guest's own
    pixels moved dy art pixels down: a rounded ring HANDLE_BAR thick. Gives the ring and its
    opening, each a mask the art's size."""
    x0, y0, x1, y1 = box[0] * S, box[1] * S + dy, box[2] * S + S - 1, box[3] * S + S - 1 + dy
    t = HANDLE_BAR * S
    ys, xs = np.mgrid[0:32 * S, 0:ART_W * S]

    def rounded(a0, b0, a1, b1, r):
        m = (xs >= a0) & (xs <= a1) & (ys >= b0) & (ys <= b1)
        for cx, cy, sx, sy in ((a0 + r, b0 + r, -1, -1), (a1 - r, b0 + r, 1, -1), (a0 + r, b1 - r, -1, 1), (a1 - r, b1 - r, 1, 1)):
            m &= ~(((xs - cx) ** 2 + (ys - cy) ** 2 > r * r) & (sx * (xs - cx) > 0) & (sy * (ys - cy) > 0))
        return m
    opening = rounded(x0 + t, y0 + t, x1 - t, y1 - t, 2 * K)
    return rounded(x0, y0, x1, y1, 4 * K) & ~opening, opening


def draw_handle(art, box, dy=0):
    """The loop on the glass's near face: the ring of ring_mask, lit at its top left and shaded
    at its bottom right, with the dark rim on its outside and its inside, the glass seen
    through its opening."""
    ring, _ = ring_mask(box, dy)
    x0, y0, x1, y1 = box[0] * S, box[1] * S + dy, box[2] * S + S - 1, box[3] * S + S - 1 + dy
    inner = ring
    for _ in range(K):
        pad = np.pad(inner, 1)
        inner = inner & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    edge = ring & ~inner
    px = art.load()
    for y, x in zip(*np.nonzero(ring)):
        if edge[y, x]:
            px[int(x), int(y)] = HANDLE_EDGE
            continue
        k = ((x - x0) / (x1 - x0) + (y - y0) / (y1 - y0)) / 2
        px[int(x), int(y)] = tuple(int(l + (s - l) * k) for l, s in zip(HANDLE_LIT, HANDLE_SHADE)) + (255,)


def hangs_below(base):
    """Art pixels of the whole glass (before any hole) more than a game pixel below its body's
    bottom wall, the lowest row solid over two fifths of the glass's width: where mug-23's side
    handle hung once it was turned."""
    a = np.asarray(base)[..., 3] > 0
    wide = np.nonzero(a.sum(axis=1) >= 0.4 * (GLASS[2] - GLASS[0]) * S)[0]
    return int(a[int(wide.max()) + 1 + S:].sum()) if len(wide) else int(a.sum())


def board_figure(him):
    """His own pixels in the glass's art (two a game pixel), from a board picture at the
    game's size on BACK: a mask the art's size."""
    m = np.zeros((32 * S, ART_W * S), bool)
    for y in range(32):
        for x in range(32):
            if him[x, y] != BACK:
                m[y * S:y * S + S, x * S:x * S + S] = True
    return m


def approved_figure(copy, glass):
    """His own pixels in the glass's art from the approved pictures of a copy of the theme
    (APPROVED), a mask the art's size; None when the copy has none of them."""
    m = np.zeros((32 * S, ART_W * S), bool)
    found = False
    for name, x in APPROVED[glass]:
        p = f'{copy}/art/{name}.png'
        if not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 0
        w = min(a.shape[1], ART_W * S - x)
        m[:, x:x + w] |= a[:32 * S, :w]
        found = True
    return m if found else None


def holed(art, fig, hand_row):
    """The glass made clear wherever his own picture (a mask of board_figure or
    approved_figure) has a pixel from the hand's rows down, so his hand holds it in front:
    his fingers over the loop's bars."""
    a = np.asarray(art).copy()
    cut = fig.copy()
    cut[:hand_row * S] = False
    a[cut] = 0
    return Image.fromarray(a, 'RGBA')


def handle_check(name, art, fig, box, hand_row, hanging, dy=0):
    """The row's measure, on a glass as written and the figure it was cut for: his knuckles
    fill at least three fifths of the loop's opening, the loop still shows on at least a
    quarter of its ring, above his fist and to its right (so it reads as round his hand), and
    nothing of the glass hangs below its body. Prints the result and gives it."""
    ring, opening = ring_mask(box, dy)
    a = np.asarray(art)[..., 3] > 0
    knuckles = (opening & fig).sum() / max(1, opening.sum())
    shown = ring & a
    share = shown.sum() / max(1, ring.sum())
    top, right = box[1] * S + dy + HANDLE_BAR * S, box[2] * S + S - 1 - HANDLE_BAR * S
    above = int(shown[:top].sum())
    beside = int(shown[:, right:].sum())
    ok = knuckles >= 0.6 and share >= 0.25 and above > 0 and beside > 0 and hanging == 0
    print(f"{name}: {'handle at the fist' if ok else 'handle NOT at the fist'} "
          f"(his knuckles fill {knuckles:.0%} of the loop's opening, the loop shows on {share:.0%} of its ring, "
          f"{above} pixels of it above his fist and {beside} right of it, "
          f"glass pixels hanging below its body {hanging})")
    return ok


def glass_art(mug23):
    g = fitted(handleless(emptied(mug23)).transpose(Image.ROTATE_90), (GLASS[2] - GLASS[0]) * S, (GLASS[3] - GLASS[1]) * S)
    # A dark rim one pixel wide (at scale 2; K wide) round the glass's outline, so it shows on any room's backdrop.
    a = np.asarray(g).copy()
    solid = a[..., 3] > 0
    inner = solid
    for _ in range(K):
        pad = np.pad(inner, 1)
        inner = inner & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    rim = solid & ~inner
    a[rim] = (58, 74, 100, 255)
    g = Image.fromarray(a, 'RGBA')
    art = Image.new('RGBA', (ART_W * S, 32 * S), (0, 0, 0, 0))
    art.alpha_composite(g, (GLASS[0] * S, GLASS[1] * S))
    return art


def with_handle(base):
    art = base.copy()
    draw_handle(art, HANDLE)
    return art


def shared_glass(base, fig):
    """The glass of a guest in play, on picture 24, which the board draws 32 pixels to his
    right: one glass for every guest alike. Its body is clear from the hand's rows down where it
    would lie over his own picture, so any guest's body stays in front; its loop is kept there,
    round the fist, cut where the figure it is made for (the cowboy's) has his hand."""
    shared = base.copy()
    sp = shared.load()
    for y in range(HAND_ROW * S, 32 * S):
        for x in range(32 * S):
            sp[x, y] = (0, 0, 0, 0)
    draw_handle(shared, HANDLE)
    return holed(shared, fig, HAND_ROW)


# The bartender's glass lies two game pixels higher than a guest's.
PLAYER_GLASS_DY = -4 * K


def piece(name):
    """A board picture from PIECES_DIR (`--pieces`), PIECES_DIR/NAME.png, at the game's size
    with its magenta backdrop (or clear pixels) as BACK; None when the folder has no such file."""
    if '--pieces' not in sys.argv:
        sys.exit('drinkmug.py: --pieces PIECES_DIR is needed (see the top of this file)')
    p = os.path.join(sys.argv[sys.argv.index('--pieces') + 1], f'{name}.png')
    if not os.path.exists(p):
        return None
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    if a.shape[:2] != (32, 32):
        sys.exit(f"drinkmug.py: {p} is {a.shape[1]}x{a.shape[0]}, not the game's 32x32 (draw it with --scale 1)")
    back = (a[..., :3] == (255, 0, 255)).all(axis=-1) | (a[..., 3] == 0)
    a = a[..., :3].copy()
    a[back] = BACK
    return Image.fromarray(a, 'RGB')


def needed(name):
    im = piece(name)
    if im is None:
        sys.exit(f'drinkmug.py: PIECES_DIR has no {name}.png')
    return im


def guests():
    """Each drinking guest of DRINK that PIECES_DIR has, by code."""
    return {c: im for c in DRINK if (im := piece(f'sprite-customer-{c}')) is not None}


def player_cell():
    """The bartender's drinking picture (player 41), at the game's size on BACK."""
    return needed('sprite-player-41')


def player_glass(base, fig):
    art = Image.new('RGBA', (ART_W * S, 32 * S), (0, 0, 0, 0))
    art.alpha_composite(base, (0, PLAYER_GLASS_DY))
    draw_handle(art, PLAYER_HANDLE)
    return holed(art, fig, PLAYER_HAND_ROW)


def held(pictures, art, band=None):
    """A preview of him holding the art: his pictures (each an RGBA image 64 art pixels a side
    and its x in the art) under it, and four bands of drink over it where the board stacks
    them, 5 times the game's size on the theme's grey."""
    big = Image.new('RGBA', (ART_W * 2, 64), (96, 96, 104, 255))
    for im, x in pictures:
        big.alpha_composite(im, (x, 0))
    big.alpha_composite(art)
    for k in range(2, 6) if band else ():
        big.alpha_composite(band.crop((0, max(0, (10 - 2 * k) * 2), 64, 64)), (12 * 2, max(0, (-10 + 2 * k) * 2)))
    return big.resize((ART_W * 2 * 5 // 2, 32 * 5), Image.NEAREST)


def board_picture(him, box, extra=()):
    """A board picture at the game's size as the theme draws it: BACK clear, the mug's corner
    (box) and the extra pixels left out, at the art's scale."""
    im = him.convert('RGBA')
    px = im.load()
    for y in range(32):
        for x in range(32):
            if px[x, y][:3] == BACK or (box[0] <= x <= box[2] and box[1] <= y <= box[3]) or (x, y) in extra:
                px[x, y] = (0, 0, 0, 0)
    return im.resize((64, 64), Image.NEAREST)


def approved_copy():
    return sys.argv[sys.argv.index('--approved') + 1] if '--approved' in sys.argv else None


def glasses(theme, base, cow, him, copy):
    """Write the three glass pictures art.txt names (glass-1f, glass-24, glass-player-41), each
    cut for the approved pictures of the copy (else for the board's: the cowboy cow, the
    bartender him), and check their handles. Gives the arts, his pictures under each and
    whether every handle passed."""
    hanging = hangs_below(with_handle(base))
    cp = cow.load()
    blues = {(x, y) for y in range(13, 17) for x in range(23, 28) if cp[x, y] in ((0, 0x92, 0xff), (0x24, 0x92, 0xff))}
    board = {'glass-1f': ([(board_picture(cow, BOX, blues), 0)], board_figure(cp)),
             'glass-24': ([(board_picture(cow, BOX, blues), 0)], board_figure(cp)),
             'glass-player-41': ([(board_picture(him, PLAYER_BOX), 0)], board_figure(him.load()))}
    figs, pictures = {}, {}
    for g, (pics, fig) in board.items():
        mine = approved_figure(copy, g) if copy and g in APPROVED else None
        if mine is None:
            figs[g], pictures[g] = fig, pics
            print(f'{g}: cut for the board\'s picture')
        else:
            figs[g] = mine
            pictures[g] = [(Image.open(f'{copy}/art/{n}.png').convert('RGBA'), x)
                           for n, x in APPROVED[g] if os.path.exists(f'{copy}/art/{n}.png')]
            print(f'{g}: cut for the approved pictures in {copy}')
    arts = {'glass-1f': holed(with_handle(base), figs['glass-1f'], HAND_ROW),
            'glass-24': shared_glass(base, figs['glass-24']),
            'glass-player-41': player_glass(base, figs['glass-player-41'])}
    for g, art in arts.items():
        art.save(f'{theme}/art/drink/{g}.png')
    # The beer in his glass between his face and the bands, which go one by one (player_beer.py).
    # Cut round the approved pictures as they are drawn (part 24 two pixels up), else the board's.
    from player_beer import figure as player_figure, write as write_player_beer
    fig = player_figure(copy) if copy else None
    write_player_beer(theme, fig if fig is not None else figs['glass-player-41'])
    ok = [handle_check(g, arts[g], figs[g], *((PLAYER_HANDLE, PLAYER_HAND_ROW) if g == 'glass-player-41' else (HANDLE, HAND_ROW)), hanging)
          for g in arts]
    return arts, pictures, all(ok)


def glass_only():
    """Write the three glass pictures (glasses) and the bands, and draw SHEET_PNG: the cowboy
    (1f) with glass-1f and with the shared glass-24, and the bartender with glass-player-41."""
    theme, sheet_out = sys.argv[1], sys.argv[2]
    base = glass_art(Image.open(f'{theme}/art/obj/mug-23.png').convert('RGBA'))
    arts, pictures, ok = glasses(theme, base, needed('sprite-customer-1f'), player_cell(), approved_copy())
    write_bands(theme)
    band = Image.open(f'{theme}/art/drink/band.png').convert('RGBA')
    # glass-24 hangs on picture 24, 32 to his right: drawn 32 to its left, as at his own place
    shots = [held(pictures[g], arts[g], band if g != 'glass-player-41' else None) for g in arts]
    out = Image.new('RGB', (sum(s.size[0] + 6 for s in shots), shots[0].size[1]), (70, 110, 60))
    x = 0
    for s in shots:
        out.paste(s.convert('RGB'), (x, 0))
        x += s.size[0] + 6
    out.save(sheet_out)
    sys.exit(0 if ok else 1)


def write_bands(theme):
    """The bands' pictures: an amber strip, darker at its ends and toward the mug's base, with a
    lighter line along its top (the drink's surface on the top band, a faint layer below it)
    and a bubble or two, the same in every band."""
    for name, (x0, x1), base_right in (('band', BAND_X, True), ('band-left', BAND_X_LEFT, False)):
        strip = Image.new('RGBA', (32 * S, 32 * S), (0, 0, 0, 0))
        sp = strip.load()
        for y in range(BAND_ROWS[0], BAND_ROWS[1]):
            for x in range(x0, x1):
                edge = min(x - x0, x1 - 1 - x)
                along = (x - x0) / (x1 - 1 - x0)
                deep = along if base_right else 1 - along
                k = (0.78 if edge < 2 * K else 1.0) * (1.04 - 0.16 * deep)
                if (y - BAND_ROWS[0]) // K == 0:
                    k *= 1.1
                c = (min(255, int(238 * k)), min(255, int(156 * k)), min(255, int(30 * k)), 255)
                if (y - BAND_ROWS[0]) // K == 2 and ((x - x0) // K) % 11 == 5:
                    c = (255, 214, 120, 255)
                sp[x, y] = c
        strip.save(f'{theme}/art/drink/{name}.png')


def main():
    theme, sheet_out = sys.argv[1], sys.argv[2]
    pics = guests()
    him = player_cell()
    mug23 = Image.open(f'{theme}/art/obj/mug-23.png').convert('RGBA')
    os.makedirs(f'{theme}/art/drink', exist_ok=True)
    write_bands(theme)
    band = Image.open(f'{theme}/art/drink/band.png').convert('RGBA')
    for f in os.listdir(f'{theme}/art/drink'):
        if f.startswith('mug-'):
            os.unlink(f'{theme}/art/drink/{f}')
    base = glass_art(mug23)
    passed, failed = [], []
    for c in DRINK:
        if c not in pics:
            failed.append((c, -1))
            continue
        im = pics[c].load()
        own = sum(1 for y in range(BOX[1], BOX[3] + 1) for x in range(BOX[0], BOX[2] + 1) if im[x, y] != BACK and im[x, y] not in MUG)
        (failed if own > 2 else passed).append((c, own))
    print('pass:', ' '.join(c for c, _ in passed))
    print("fail (his own pixels in the mug's corner, -1 not in PIECES_DIR):", ' '.join(f'{c}:{n}' for c, n in failed) or 'none')
    # each guest's glass, for SHEET_PNG: the hole where his own pixels are, from the hand's rows
    # down. A guest in play takes the shared glass on picture 24 and the attract demo's guest
    # glass-1f, which glasses() writes below; no other guest's glass is a file.
    arts = {}
    for c, _ in passed:
        arts[c] = holed(with_handle(base), board_figure(pics[c].load()), HAND_ROW)
    # the rules
    p = f'{theme}/art.txt'
    a = open(p).read()
    # A picture the pose editor fitted (`pic NAME art/sprite-...`, gp theme fit --large) is drawn
    # whole from the theme's own art: it is left as it is, and the board's mug is not cut out
    # of it (the fit turns such a cut into a `# fit-cut recolor` comment).
    fitted = set(re.findall(r'^pic (\S+) art/sprite-', a, flags=re.M))
    a = re.sub(r'^# (?:A drinking guest|The drink.s bands).*\n', '', a, flags=re.M)
    a = re.sub(r'^(?:#\+ recolor|also) sprite-(?:customer|bonus_object|scene_customer)-(?:' + '|'.join(DRINK) + r') .*\n', '', a, flags=re.M)
    a = re.sub(r'^pic sprite-(?:customer|bonus_object|scene_customer)-24 (?!art/sprite-).*\n', '', a, flags=re.M)
    a = re.sub(r'^(?:#\+ on screen_69a1 )?pic sprite-bonus_object-15 .*\n', '', a, flags=re.M)
    lines = "# A drinking guest holds our empty glass where the board's mug was (runway/drinkmug.py).\n"
    nums = ' '.join(f'{n}=-' for n in range(1, 16))
    # The attract demo's guest is a scene_customer in the model as it is now, and was a
    # bonus_object in older builds of the page: both names take the same glass.
    names = [(f'sprite-customer-{c}', c) for c, _ in passed]
    names += [(f'sprite-{kind}-{c}', c) for kind in ('scene_customer', 'bonus_object') for c in DEMO if c in arts]
    for n, c in names:
        lines += f'#+ recolor {n} box={BOX[0]},{BOX[1]},{BOX[2]},{BOX[3]} {nums}\n'
        lines += f'#+ recolor {n} box=23,13,27,16 2=- 10=-\n'
        # In play a guest and the mug's right part (24) are one body, and the theme dresses
        # the last of a body's pictures it knows, which is 24: the glass is hung on 24 below.
        # The attract demo's guest is a body of his own and takes the glass himself.
        if not n.startswith('sprite-customer-'):
            lines += f'also {n} art/drink/glass-{c}.png {ART_W} 32 0 0\n'
    # A guest whose own picture crosses the mug's corner (ARM: the fourth alien, whose arm lies
    # over it) can't lose the whole corner. The board's mug is left out of his picture a row
    # at a time, each run of pixels that are not his: his are every colour that is not the
    # mug's, and the black pixels beside one (his outline). The glass, hung on picture 24 for
    # every guest alike, is then drawn over the arm where they cross, as a mug held in front.
    a = re.sub(r'^#\+ recolor sprite-customer-(?:' + '|'.join(ARM) + r') .*\n', '', a, flags=re.M)
    for c, (x0, y0, x1, y1) in ARM.items():
        if c not in pics:
            continue
        im = pics[c].load()
        his = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and im[x, y] != BACK and im[x, y] not in MUG
        kept = lambda x, y: his(x, y) or (im[x, y] == (0, 0, 0) and any(his(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))))
        runs = 0
        for y in range(y0, y1 + 1):
            x = x0
            while x <= x1:
                if kept(x, y) or im[x, y] == BACK:
                    x += 1
                    continue
                e = x
                while e + 1 <= x1 and not kept(e + 1, y) and im[e + 1, y] != BACK:
                    e += 1
                lines += f'#+ recolor sprite-customer-{c} box={x},{y},{e},{y} {nums}\n'
                runs += 1
                x = e + 1
        print(f'{c}: the mug left out in {runs} runs, his arm kept')
    # The three glasses held in a fist (glass-1f, glass-24 and glass-player-41), cut for the
    # approved pictures of --approved. glass-24 is the glass of a guest in play, on picture 24,
    # which the board draws 32 pixels to his right: the same art 32 to its left.
    if '1f' not in pics:
        sys.exit('drinkmug.py: PIECES_DIR has no sprite-customer-1f.png')
    _, _, ok = glasses(theme, base, pics['1f'], him, approved_copy())
    a = re.sub(r'^also sprite-customer-24 .*\n', '', a, flags=re.M)
    lines += f'also sprite-customer-24 art/drink/glass-24.png {ART_W} 32 -32 0\n'
    # The bartender's own drink when a level is cleared (player 41): the same mug two pixels
    # higher, its right part his picture 24, the same bands (its glass written above).
    a = re.sub(r'^(?:#\+ recolor|also|#\+ also) sprite-player-41 .*\n', '', a, flags=re.M)
    a = re.sub(r"^# His glass's beer .*\n", '', a, flags=re.M)
    a = re.sub(r'^(?:#\+ recolor sprite-bartender_part-24 |pic sprite-bartender_part-24 (?!art/sprite-)).*\n', '', a, flags=re.M)
    b = PLAYER_BOX
    if 'sprite-player-41' not in fitted:
        lines += f'#+ recolor sprite-player-41 box={b[0]},{b[1]},{b[2]},{b[3]} {nums}\n'
    lines += f'also sprite-player-41 art/drink/glass-player-41.png {ART_W} 32 0 0\n'
    from player_beer import art_lines as player_beer_lines
    lines += player_beer_lines()
    # The mug's right part (24) is left out with `#+ recolor`, every colour number as nothing,
    # and never with a `pic` line: in play a guest and the pictures drawn with him are one
    # body, a theme dresses one picture of a body, and a `pic` for 24 made that the dressed
    # one, so the glass's `also` on the guest's own picture never ran (the owner, 2026-11-24:
    # 'the mug still VANISHES while he drinks'; the attract demo, whose pictures are bodies of
    # their own, showed it and hid the fault).
    a = re.sub(r'^(?:#\+ recolor sprite-(?:customer|bonus_object|scene_customer|bartender_part)-24 |pic sprite-(?:customer|bonus_object|scene_customer|bartender_part)-24 (?!art/sprite-)).*\n', '', a, flags=re.M)
    for kind in ('customer', 'bonus_object', 'scene_customer', 'bartender_part'):
        if f'sprite-{kind}-24' not in fitted:
            lines += f'#+ recolor sprite-{kind}-24 {nums}\n'
    # The attract demo slides its empty mug back as a bonus_object: our empty mug there too.
    a = re.sub(r'^pic sprite-bonus_object-(?:10|14|17) art/obj/mug-.*\n', '', a, flags=re.M)
    for code in ('10', '14', '17'):
        lines += f'pic sprite-bonus_object-{code} art/obj/mug-{code}.png 32 32 0 0\n'
    lines += "# The drink's bands, which the board stacks in the mug and takes away as he drinks: our amber.\n"
    lines += 'pic sprite-bonus_object-15 art/drink/band.png 32 32 0 0\n'
    lines += '#+ on screen_69a1 pic sprite-bonus_object-15 art/drink/band-left.png 32 32 0 0\n'
    k = a.index('pic letter-A ')
    a = a[:k] + lines + a[k:]
    open(p, 'w').write(a)
    # the sheet: each guest before and after
    s = 5
    out = Image.new('RGB', (4 * (ART_W * s + 6), ((len(DRINK) + 3) // 4) * 2 * (32 * s + 6)), (70, 110, 60))
    for r, c in enumerate(DRINK):
        if c not in pics:
            continue
        im = pics[c].convert('RGBA')
        px = im.load()
        for y in range(32):
            for x in range(32):
                if px[x, y][:3] == BACK:
                    px[x, y] = (0, 0, 0, 0)
        x0, y0 = (r % 4) * (ART_W * s + 6), (r // 4) * 2 * (32 * s + 6)
        before = Image.new('RGBA', (ART_W, 32), (70, 110, 60, 255))
        before.alpha_composite(im)
        out.paste(before.resize((ART_W * s, 32 * s), Image.NEAREST).convert('RGB'), (x0, y0))
        if c not in arts:
            continue
        cut = im.copy()
        cp = cut.load()
        for y in range(BOX[1], BOX[3] + 1):
            for x in range(BOX[0], BOX[2] + 1):
                cp[x, y] = (0, 0, 0, 0)
        for y in range(13, 17):
            for x in range(23, 28):
                if cp[x, y][:3] in ((0, 0x92, 0xff), (0x24, 0x92, 0xff)):
                    cp[x, y] = (0, 0, 0, 0)
        big = Image.new('RGBA', (ART_W * 2, 64), (70, 110, 60, 255))
        g = Image.new('RGBA', (ART_W, 32), (0, 0, 0, 0))
        g.alpha_composite(cut)
        big.alpha_composite(g.resize((ART_W * 2, 64), Image.NEAREST))
        big.alpha_composite(arts[c])
        for k in range(2, 6):                       # four bands left, as the board stacks them
            big.alpha_composite(band, (12 * 2, (-10 + 2 * k) * 2))
        out.paste(big.resize((ART_W * s, 32 * s), Image.NEAREST).convert('RGB'), (x0, y0 + 32 * s + 6))
    out.save(sheet_out)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    if '--glass' in sys.argv[3:]:
        glass_only()
    main()
