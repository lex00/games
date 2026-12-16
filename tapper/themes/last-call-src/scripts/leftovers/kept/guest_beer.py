"""The beer in the half of a guest's glass at his face, one picture for each count of bands.

    python3 runway/guest_beer.py THEME_DIR GLASS FIGURE NAME

How the game draws a guest's drink (gp theme look where, clip tapper.drink-far-end.001 frames 368 to
416, the guest in the big green hat): his body (customer 31) and his glass (customer 24, 32 right of
him) on 49 frames, and six bands of beer (bonus_object 15) at 12 right of him and 2(k-1) up, k 1 to 6,
from the glass's first frame; the top band goes every 7 frames, so six show on frames 0 to 6, five on 7
to 13, one on 35 to 41 and none from 42. band.png starts right of the fist (drinkmug.py, BAND_X), and
the guests' glass (glass-24.png, drawn from his top left: `also sprite-customer-24 ... -32 0`) is empty,
so the half of the glass at his face had no beer (the owner, 2026-12-04: 'his drinking pose has no
liquid in half the mug'). The bartender's glass had the same gap and player_beer.py fills it; this is
the same for a guest.

So that part of the drink is its own picture for each count of bands, N 1 to 6:
art/drink/beer-NAME-N.png, the beer in the rows of the bottom N bands, in the glass's inside (clear
pixels with the glass drawn on both sides across and down), left of where the bands start, where the
guest's drinking picture FIGURE (his body's sprite, at the glass's 0,0) has no pixel, so his face and
his fist stay in front. art.txt draws picture N with the glass while his glass has shown for the frames
N or more of his bands show (`#+ with` lines that count the band, NAME*N). The beer is player_beer.py's.

A guest in play (a FIGURE given) holds the whole glass's beer in each picture, the band columns too: his
glass, his beer and his bands are one nested sprite of his (scripts/nested_beer.py), which claims the
board's bands, so nothing else draws them, and frame N of his beer is picture N (the owner, 2026-12-16,
of the red-hat guest at tapper.beer-drinks.008 frame 568: '568 approved'). The attract mode's one set
(FIGURE `none`) still stops where the bands start, as the bands draw their own picture there.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from drinkmug import ART_W, BAND_ROWS, BAND_X, HANDLE, K, S  # noqa: E402  (S: art pixels a game pixel, 2 by default; K: S / 2)
from player_beer import beer, inside  # noqa: E402

BANDS = 6
EVERY = 7                          # game frames a band stays
BAND_DX = 12                       # game pixels: the bands from him
BAND_DX_LEFT = 22                  # facing left, his bands this far left of him (level 14, where)


def figure(path):
    """His own pixels in the glass's art (two a game pixel): his 32 by 32 picture at its 0,0. `none`: no
    figure, for the attract mode's one set every drinker shares."""
    m = np.zeros((32 * S, ART_W * S), bool)
    if path == 'none':
        return m
    a = Image.open(path).convert('RGBA').resize((32 * S, 32 * S), Image.NEAREST)
    m[:, :32 * S] = np.asarray(a)[..., 3] > 0
    return m


def handle(glass):
    """The handle's ring under the mug, round the fist: inside(glass) takes it for the mug's inside, as it
    has the glass on every side, but it is open to the picture's edge, not the mug. From the handle's top
    bar (the first row below the rim where the glass runs 12 pixels unbroken left of the mug's own wall)
    down, every pixel the picture's edge reaches without crossing the glass."""
    solid = np.asarray(glass)[..., 3] > 0
    h, w = solid.shape
    out = np.zeros_like(solid)
    q = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    for y, x in q:
        if not solid[y, x]:
            out[y, x] = True
    while q:
        y, x = q.pop()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < h and 0 <= xx < w and not solid[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True
                q.append((yy, xx))
    # That row is the loop's top (drinkmug.HANDLE), which is where the search for it by the words above ended at
    # scale 2 (row 22). The row is named, not searched for: at scale 8 the glass's own shading has a line as long
    # higher up, and the search stopped there and left the beer out of the mouth's end (2026-12-07).
    top = HANDLE[1] * S
    out[:top] = False
    return out


def pictures(glass_path, fig, full=False):
    """The six pictures; with `full`, across the whole glass, the band columns too."""
    glass = Image.open(glass_path).convert('RGBA')
    room = inside(glass) & ~fig & ~handle(glass)
    x1 = glass.size[0] if full else BAND_DX * S + BAND_X[0]
    out = {}
    for n in range(1, BANDS + 1):
        im = Image.new('RGBA', glass.size, (0, 0, 0, 0))
        p = im.load()
        for k in range(1, n + 1):
            top = BAND_ROWS[0] - 2 * S * (k - 1)
            for j in range(BAND_ROWS[1] - BAND_ROWS[0]):
                y = top + j
                if not 0 <= y < glass.size[1]:
                    continue
                for x in range(x1):
                    if room[y, x]:
                        p[x, y] = beer(x, j)
        # Under the bottom band, down to the glass's floor, across the whole
        # glass: the band stops a row short of it, and that row showed empty
        # (the owner, 2026-12-04: 'the lower half of his mug has 1/2 band
        # missing').
        for y in range(BAND_ROWS[1], glass.size[1]):
            for x in range(glass.size[0]):
                if room[y, x] and room[BAND_ROWS[1] - 1, x]:
                    p[x, y] = beer(x, BAND_ROWS[1] - BAND_ROWS[0] - 1)
        out[n] = im
    return out


def write(theme, glass, fig_path, name, full=None):
    """Write the six pictures into THEME/art/drink from GLASS, cut round the picture FIGURE: across the whole
    glass for a guest in play (`full` None: whenever a FIGURE is given), else left of the bands."""
    if full is None:
        full = fig_path != 'none'
    for n, im in pictures(glass, figure(fig_path), full).items():
        im.save(f'{theme}/art/drink/beer-{name}-{n}.png')
        print(f'beer-{name}-{n}.png: {int((np.asarray(im)[..., 3] > 0).sum())} pixels of beer')


# The board's band, one sprite a band: a `#+ with` line counts the drinker's (`NAME*N`).
BAND = 'sprite-bonus_object-15'


GLASS_DX = 32                      # game pixels: his glass from him, either way


def glasses(body):
    """The names his glass can be drawn by: in his bank, and plain."""
    bank = body.rsplit('@', 1)[1] if '@' in body else None
    return ([f'sprite-customer-24@{bank}'] if bank else []) + ['sprite-customer-24']


def art_lines(body, name):
    """art.txt's lines for one guest in play: the six pictures on his drinking body BODY
    (`sprite-customer-CODE@K`), placed as his glass is (32 right of him, the art drawn from his left),
    picture N while the board draws at least N of his bands. Counted, not timed: a guest drinks at his own
    pace, from 1 frame a band to 11 (where, every clip), and timed lines ran behind a quick drink (the
    owner, 2026-12-04: 'on a quick drink it looks wrong'). The bands are counted where his own stand, 12
    right of him (`*N+12`), with his glass 32 right of him (`&...*1+32`): on a crowded level another guest
    stands nearer them (level 6, two drinkers 2 apart, one took the other's bands; the owner: 'its because
    of the level speed'). A guest facing left (the second and third saloons, where guests come in from the
    right) has his glass 32 left of him and his bands 22 left (beer-drinks.008, frame 330): a second set
    counts those, the picture turning with him. The glass on the same side keeps another guest facing the
    other way, whose bands stand at his other side, from being counted as his (beer-drinks.008, frame 393).
    Picture N holds every picture below it, so the ones under it drawn too change nothing."""
    lines = ''
    for dx, gx in ((BAND_DX, GLASS_DX), (-BAND_DX_LEFT, -GLASS_DX)):
        for n in range(BANDS, 0, -1):
            when = ' '.join(f'{BAND}*{n}{dx:+d}&{g}*1{gx:+d}' for g in glasses(body))
            lines += f'#+ with {when} also {body} art/drink/beer-{name}-{n}.png {ART_W} 32 0 0\n'
    return lines


def attract_lines(name='guest'):
    """art.txt's lines for the attract mode: one set every drinker shares, on the attract mode's glass
    (`sprite-scene_customer-24`, in every bank), counted from the bands as in play, 20 left of the glass."""
    return ''.join(f'#+ with {BAND}*{n}{BAND_DX - 32:+d} also sprite-scene_customer-24{b} art/drink/beer-{name}-{n}.png {ART_W} 32 -32 0\n'
                   for b in ['', '@0', '@1', '@2', '@3'] for n in range(BANDS, 0, -1))


if __name__ == '__main__':
    theme, glass, fig, name = sys.argv[1:5]
    write(theme, glass, fig, name)
