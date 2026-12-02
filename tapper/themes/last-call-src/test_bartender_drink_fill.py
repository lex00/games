# The bartender's beer fills his glass while he drinks, the half at his face
# too, and goes down with the bands (row last-call-bartender-mug-half-empty-
# when-drinking; the owner, 2026-12-01: 'when the bartender drinks, only the
# bottom half of his mug shows the beer, the half of the mug near his face has
# no beer in it', then of a glass whose face half was always full: 'only the
# lower half drains, the upper half remains full').
#
# How the game draws his drink (gp theme look where, clips tapper.l1.001 frames
# 202 to 225 and tapper.l2.001 frames 229 to 252): his picture (player 41) at
# 0,0, its right part (bartender_part 24) at 32,-2, and the beer as six bands
# (bonus_object 15) at 12,-2k for k 1 to 6. The top band goes every 4 frames:
# six bands on his picture's frames 0 to 3, five on 4 to 7, one on 20 to 23.
# band.png, which every drinker's bands share, starts right of the fist
# (runway/drinkmug.py, BAND_X), so the glass's inside between his face and the
# bands holds the beer of its own: one picture for each count of bands
# (art/drink/beer-player-41-N.png), drawn over the clear glass by an `also`
# line with the frames that count shows (runway/player_beer.py).
#
# The frames are built from art.txt's own lines and pictures, in the page's
# order (by the console's sprite table, as the board draws: the bands under
# him, his glass over him): no ROM is needed.
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import unittest

import numpy as np
from PIL import Image

THEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme')
SCALE = 2                                  # art pixels to a game pixel
PAD = 16                                   # game pixels round him the canvas reaches
BANDS = 6
EVERY = 4                                  # game frames a band stays
PART = (32, -2)                            # bartender_part 24 from player 41
BAND_AT = [(12, -2 * k) for k in range(1, BANDS + 1)]   # bottom band first
GLASS = 'art/drink/glass-player-41.png'


def rules():
    with open(os.path.join(THEME, 'art.txt')) as f:
        text = f.read()
    pic = {n: (a, int(w), int(h), int(x), int(y)) for n, a, w, h, x, y in
           re.findall(r'^pic (sprite-\S+) (\S+) (\d+) (\d+) (-?\d+) (-?\d+)', text, flags=re.M)}
    also = []
    for a, w, h, x, y, rest in re.findall(
            r'^(?:#\+ )?also sprite-player-41 (\S+) (\d+) (\d+) (-?\d+) (-?\d+)(.*)$', text, flags=re.M):
        opts = dict(re.findall(r'(\w+)=(\d+)', rest))
        also.append(((a, int(w), int(h), int(x), int(y)),
                     int(opts.get('from', 0)), int(opts['to']) if 'to' in opts else None))
    return pic, also


def picture(line):
    art, w, h, dx, dy = line
    a = Image.open(os.path.join(THEME, art)).convert('RGBA').resize((w * SCALE, h * SCALE), Image.NEAREST)
    return np.asarray(a), dx, dy


def put(canvas, line, x, y):
    a, dx, dy = picture(line)
    x0, y0 = (PAD + x + dx) * SCALE, (PAD + y + dy) * SCALE
    region = canvas[y0:y0 + a.shape[0], x0:x0 + a.shape[1]].astype(float)
    al = a[..., 3:4] / 255.0
    region[..., :3] = region[..., :3] * (1 - al) + a[..., :3] * al
    region[..., 3:4] = np.maximum(region[..., 3:4], a[..., 3:4])
    canvas[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = region.astype(np.uint8)


def frame(age):
    """His drink on his picture's frame `age` as the page draws it (the bands
    left, under him, then him and the `also` pictures that hold then), on a
    grey backdrop, with a mask of what hides the glass's inside: his own pixels
    (player 41 and part 24) and the glass's walls and handle (its picture's
    pixels more than half solid)."""
    pic, also = rules()
    bands = BANDS - age // EVERY
    size = (64 + 2 * PAD) * SCALE
    canvas = np.zeros((size, size, 4), np.uint8)
    canvas[..., :3] = (96, 96, 104)
    hid = np.zeros((size, size, 4), np.uint8)
    put(hid, pic['sprite-player-41'], 0, 0)
    put(hid, pic['sprite-bartender_part-24'], *PART)
    walls = np.zeros((size, size, 4), np.uint8)
    put(walls, next(l for l, a, b in also if l[0] == GLASS), 0, 0)
    for x, y in BAND_AT[:bands]:
        put(canvas, pic['sprite-bonus_object-15'], x, y)
    put(canvas, pic['sprite-player-41'], 0, 0)
    for line, a, b in also:
        if a <= age and (b is None or age < b):
            put(canvas, line, 0, 0)
    put(canvas, pic['sprite-bartender_part-24'], *PART)
    return canvas, (hid[..., 3] > 0) | (walls[..., 3] > 128)


def band_rows(k):
    """The canvas rows band k (1 the bottom one) fills."""
    pic, _ = rules()
    b, _, bdy = picture(pic['sprite-bonus_object-15'])
    rows = np.nonzero((b[..., 3] > 0).any(axis=1))[0]
    y = (PAD + BAND_AT[k - 1][1] + bdy) * SCALE
    return y + rows.min(), y + rows.max()


def glass_cols():
    """The glass's inside across in the canvas: its picture's drawn box less
    its rim (two art pixels a side)."""
    _, also = rules()
    line = next(l for l, a, b in also if l[0] == GLASS)
    a, dx, _ = picture(line)
    xs = np.nonzero((a[..., 3] > 0).any(axis=0))[0]
    off = (PAD + dx) * SCALE
    return off + xs.min() + 2, off + xs.max() - 2


def amber(px):
    r, g, b = px[..., 0].astype(int), px[..., 1].astype(int), px[..., 2].astype(int)
    return (r > g + 40) & (g > b + 40) & (r > 150)


def fills(age):
    """On frame `age`: the share of the glass's inside in the rows of the bands
    left, where neither he nor the glass's walls hide it, that is beer, the
    half at his face and the half at the base; and the beer pixels seen in the
    rows of the bands gone."""
    canvas, him = frame(age)
    bands = BANDS - age // EVERY
    x0, x1 = glass_cols()
    mid = (x0 + x1) // 2
    top, bottom = band_rows(bands)[0], band_rows(1)[1]
    out = []
    for a, b in ((x0, mid), (mid, x1 + 1)):
        seen = ~him[top:bottom + 1, a:b]
        beer = amber(canvas[top:bottom + 1, a:b]) & seen
        out.append(beer.sum() / max(1, seen.sum()))
    gone = 0
    if bands < BANDS:
        g0 = band_rows(BANDS)[0]
        gone = int((amber(canvas[g0:top, x0:x1 + 1]) & ~him[g0:top, x0:x1 + 1]).sum())
    return out[0], out[1], gone


# Where you can see into it, the half at his face is at least this share as full as the base half
# (2026-12-01: 0% on main at every count of bands; 100% where the base half is 96 to 100% after).
FACE_SHARE = 0.8


class BartenderDrinkFill(unittest.TestCase):
    def test_the_half_at_his_face_holds_beer(self):
        face, base, _ = fills(0)
        self.assertGreater(base, 0.5, f'the base half is only {base:.0%} beer')
        self.assertGreaterEqual(face, FACE_SHARE * base,
                                f'six bands: the half at his face is {face:.0%} beer where the base half is {base:.0%}')

    def test_it_goes_down_with_the_bands(self):
        for bands in range(BANDS - 1, 0, -1):
            for age in (EVERY * (BANDS - bands), EVERY * (BANDS - bands + 1) - 1):
                face, base, gone = fills(age)
                self.assertEqual(gone, 0, f'{bands} bands (frame {age}): {gone} beer pixels in the gone bands\' rows')
                self.assertGreaterEqual(face, FACE_SHARE * base,
                                        f'{bands} bands (frame {age}): the half at his face is {face:.0%} beer '
                                        f'where the base half is {base:.0%}')


if __name__ == '__main__':
    unittest.main()
