"""The beer in the half of the bartender's glass at his face, one picture for each count of bands.

    python3 runway/player_beer.py THEME_DIR

How the game draws his drink (gp theme look where, clips tapper.l1.001 frames 202 to 225 and
tapper.l2.001 frames 229 to 252): his picture (player 41) and six bands of beer (bonus_object
15) at 12 right and 2k up of him, k 1 to 6; the top band goes every 4 frames, so six show on his
picture's frames 0 to 3, five on 4 to 7, and one on 20 to 23. band.png, which every drinker's
bands share, starts right of the fist (drinkmug.py, BAND_X), so the glass's inside left of where
the bands start, between his face and them, had no beer (the owner, 2026-12-01: 'the half of the
mug near his face has no beer in it'); painted into glass-player-41.png it never went down
('only the lower half drains, the upper half remains full').

So that part of the drink is its own picture for each count of bands, N 1 to 6:
art/drink/beer-player-41-N.png, the beer in the rows of the bottom N bands, in the glass's inside
(clear pixels with the glass drawn on both sides across and down), left of the bands, where
neither of his approved pictures (player 41 at 0,0, bartender_part 24 at 32,-2) has a pixel, so
his face and his fist stay in front. art.txt draws picture N over the clear glass while he has
shown his picture for the frames N bands show (an `also` line with from= and to=; the last one
holds on). Reads glass-player-41.png and his pictures from THEME_DIR; writes the six pictures
and prints the art.txt lines. drinkmug.py, which writes the glass, runs it after the glass and
writes the lines into art.txt itself.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from drinkmug import ART_W, BAND_ROWS, BAND_X, K, S  # noqa: E402  (S: art pixels a game pixel, 2 by default; K: S / 2)

BANDS = 6
EVERY = 4                          # game frames a band stays
BAND_DX = 12                       # game pixels: the bands from him
PART = (32, -2)                    # bartender_part 24 from player 41, game pixels


def beer(x, j):
    """The bands' amber at the mouth's end of a band (drinkmug.write_bands), on row j of a band's four (at
    scale 2; x and j are art pixels, K of them to one of those)."""
    x, j = x // K, j // K
    k = 1.04 * (1.1 if j == 0 else 1.0)
    if j == 2 and x % 11 == 5:
        return (255, 214, 120, 255)
    return (min(255, int(238 * k)), min(255, int(156 * k)), min(255, int(30 * k)), 255)


def figure(theme):
    """His own pixels in the glass's art (two a game pixel), from the approved pictures in a theme
    folder (the theme's own, or the person's copy): a mask the art's size; None when the folder
    lacks one."""
    names = (('sprite-player-41', (0, 0)), ('sprite-bartender_part-24', PART))
    if not all(os.path.exists(f'{theme}/art/{n}.png') for n, _ in names):
        return None
    m = np.zeros((32 * S, ART_W * S), bool)
    for name, (dx, dy) in names:
        a = Image.open(f'{theme}/art/{name}.png').convert('RGBA').resize((32 * S, 32 * S), Image.NEAREST)
        a = np.asarray(a)[..., 3] > 0
        x0, y0 = dx * S, dy * S
        for y in range(32 * S):
            if 0 <= y + y0 < 32 * S:
                w = min(32 * S, ART_W * S - x0)
                m[y + y0, x0:x0 + w] |= a[y, :w]
    return m


def inside(glass):
    """The glass's clear inside: no pixel of its own, with its pixels on both sides across and down."""
    solid = np.asarray(glass)[..., 3] > 0
    left, up = np.cumsum(solid, axis=1) > 0, np.cumsum(solid, axis=0) > 0
    right = np.cumsum(solid[:, ::-1], axis=1)[:, ::-1] > 0
    down = np.cumsum(solid[::-1], axis=0)[::-1] > 0
    return ~solid & left & right & up & down


def pictures(theme, fig):
    glass = Image.open(f'{theme}/art/drink/glass-player-41.png').convert('RGBA')
    room = inside(glass) & ~fig
    x1 = BAND_DX * S + BAND_X[0]
    out = {}
    for n in range(1, BANDS + 1):
        im = Image.new('RGBA', glass.size, (0, 0, 0, 0))
        p = im.load()
        for k in range(1, n + 1):
            top = BAND_ROWS[0] - 2 * S * k
            for j in range(BAND_ROWS[1] - BAND_ROWS[0]):
                y = top + j
                if not 0 <= y < glass.size[1]:
                    continue
                for x in range(x1):
                    if room[y, x]:
                        p[x, y] = beer(x, j)
        out[n] = im
    return out


COMMENT = ("# His glass's beer from his face to the bands, a picture for each count of bands on the frames "
           "the game shows it (runway/player_beer.py).\n")


def write(theme, fig=None):
    """Write the six pictures from THEME's glass-player-41.png, cut round his figure (a mask the
    art's size; left out, figure(THEME))."""
    if fig is None:
        fig = figure(theme)
    if fig is None:
        sys.exit(f'player_beer.py: {theme}/art has no sprite-player-41.png and sprite-bartender_part-24.png')
    for n, im in pictures(theme, fig).items():
        im.save(f'{theme}/art/drink/beer-player-41-{n}.png')
        print(f'beer-player-41-{n}.png: {int((np.asarray(im)[..., 3] > 0).sum())} pixels of beer')


def art_lines():
    """art.txt's lines for the six pictures, with their comment (drinkmug.py writes them after the
    glass's own line and takes the old ones out first)."""
    lines = COMMENT
    for n in range(BANDS, 0, -1):
        a = EVERY * (BANDS - n)
        to = '' if n == 1 else f' to={a + EVERY}'
        lines += f'#+ also sprite-player-41 art/drink/beer-player-41-{n}.png {ART_W} 32 0 0 from={a}{to}\n'
    return lines


if __name__ == '__main__':
    write(sys.argv[1])
    print(art_lines(), end='')
