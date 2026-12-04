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
N bands show (`#+ with` his picture, `also` lines with from= and to=). The beer is player_beer.py's.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from drinkmug import ART_W, BAND_ROWS, BAND_X  # noqa: E402
from player_beer import beer, inside  # noqa: E402

BANDS = 6
EVERY = 7                          # game frames a band stays
BAND_DX = 12                       # game pixels: the bands from him


def figure(path):
    """His own pixels in the glass's art (two a game pixel): his 32 by 32 picture at its 0,0."""
    a = Image.open(path).convert('RGBA').resize((64, 64), Image.NEAREST)
    m = np.zeros((64, ART_W * 2), bool)
    m[:, :64] = np.asarray(a)[..., 3] > 0
    return m


def pictures(glass_path, fig):
    glass = Image.open(glass_path).convert('RGBA')
    room = inside(glass) & ~fig
    x1 = BAND_DX * 2 + BAND_X[0]
    out = {}
    for n in range(1, BANDS + 1):
        im = Image.new('RGBA', glass.size, (0, 0, 0, 0))
        p = im.load()
        for k in range(1, n + 1):
            top = BAND_ROWS[0] - 4 * (k - 1)
            for j in range(BAND_ROWS[1] - BAND_ROWS[0]):
                y = top + j
                if not 0 <= y < glass.size[1]:
                    continue
                for x in range(x1):
                    if room[y, x]:
                        p[x, y] = beer(x, j)
        out[n] = im
    return out


def write(theme, glass, fig_path, name):
    """Write the six pictures into THEME/art/drink from GLASS, cut round the picture FIGURE."""
    for n, im in pictures(glass, figure(fig_path)).items():
        im.save(f'{theme}/art/drink/beer-{name}-{n}.png')
        print(f'beer-{name}-{n}.png: {int((np.asarray(im)[..., 3] > 0).sum())} pixels of beer')


def art_lines(body, glass_pic, name):
    """art.txt's lines: the glass and the six pictures, while the guest shows BODY. They name the glass's
    banked picture, so the bank needs its own clear-all `#+ recolor GLASS@K` (the plain one no longer holds
    there, and the board's glass showed)."""
    lines = f'#+ with {body} also {glass_pic} art/drink/glass-24.png {ART_W} 32 -32 0\n'
    for n in range(BANDS, 0, -1):
        a = EVERY * (BANDS - n)
        lines += f'#+ with {body} also {glass_pic} art/drink/beer-{name}-{n}.png {ART_W} 32 -32 0 from={a} to={a + EVERY}\n'
    return lines


if __name__ == '__main__':
    theme, glass, fig, name = sys.argv[1:5]
    write(theme, glass, fig, name)
