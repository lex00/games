# The mug he fills under the tap has its handle, held behind his fist (row
# pour-glass-has-no-handle). In a pour the board draws the mug as part of the
# bartender's own sprites (bartender_part-05 beside player-04, bartender_part-02
# beside player-01), and art.txt lays a mug picture over each with an `also`
# line. The approved pour poses draw his fist closed and empty, so the mug's
# handle is ours to draw, by the owner's rule for a held mug: the handle never
# outside his hand, his hand always seen. For each pour sprite this reads his
# fist from the approved picture art.txt's pic line draws (its opaque pixels
# below the gap under his raised arm) and checks the mug picture laid over it:
#   - handle pixels (left of the glass's body) above the fist's top row and
#     below its bottom row: the handle's two ends show;
#   - no mug pixel on any pixel of his picture: his whole fist (and arm) is in
#     front of the mug;
#   - in the fist's rows, no mug pixel left of the fist: the handle does not
#     stick out behind his knuckles.
# On main before this row's work it fails: the pour picture was the glass with
# no handle.
#
# Run: python3 -I -B tapper/themes/last-call-src/test_pour_mug.py [THEME_DIR]
# (default the repo's tapper/themes/last-call/theme; the person's copy is
# ~/.gameprinter/work/themes/last-call/theme).
import os
import re
import sys
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, '..', 'last-call', 'theme')
BODY_LEFT = 12   # the glass's body starts at x 12 of a 64-pixel cell (the theme's scale 2); a mug pixel left of it is
                 # its handle. check() multiplies it for the picture's own size: at scale 8 the cell is 256 pixels, and
                 # read as 12 of 256 this took nearly all of the handle for body, so both tests failed from the day
                 # the theme went to scale 8 until 2026-12-14.


def opaque(path):
    return np.asarray(Image.open(path).convert('RGBA'))[..., 3] > 0


def art_lines(theme):
    with open(os.path.join(theme, 'art.txt')) as fh:
        return fh.read()


def his_picture(theme, name):
    """The pixels of his approved picture, the one art.txt's pic line draws for the sprite."""
    pics = re.findall(rf'^pic {re.escape(name)} (\S+) ', art_lines(theme), flags=re.M)
    assert len(pics) == 1, f'{name}: {len(pics)} pic lines'
    return opaque(os.path.join(theme, pics[0]))


def fist(m):
    """His fist: the picture's opaque pixels below the lowest empty row under his raised arm."""
    rows = np.nonzero(m.any(axis=1))[0]
    gap = [y for y in range(rows[0], rows[-1]) if not m[y].any()]
    f = m.copy()
    f[:gap[-1] + 1] = False
    return f


def mug_for(theme, name):
    return re.findall(rf'^also {re.escape(name)} (\S+) ', art_lines(theme), flags=re.M)


class PourMug(unittest.TestCase):
    def check(self, name):
        mugs = mug_for(THEME, name)
        self.assertEqual(len(mugs), 1, f'{name}: art.txt lays {len(mugs)} pictures over it')
        mug = opaque(os.path.join(THEME, mugs[0]))
        him = his_picture(THEME, name)
        f = fist(him)
        fy = np.nonzero(f.any(axis=1))[0]
        top, bottom = int(fy[0]), int(fy[-1])
        left = BODY_LEFT * mug.shape[1] // 64
        handle = mug.copy()
        handle[:, left:] = False
        handle[:10 * mug.shape[1] // 64] = False
        hy = np.nonzero(handle.any(axis=1))[0]
        self.assertGreater(int(mug[:, left:].sum()), 500, f'{name}: {mugs[0]} has no glass body')
        self.assertGreater(int(handle[:top].sum()), 0,
                           f'{name}: {mugs[0]} shows no handle above his fist (rows {top}-{bottom})')
        self.assertGreater(int(handle[bottom + 1:].sum()), 0,
                           f'{name}: {mugs[0]} shows no handle below his fist (rows {top}-{bottom}); handle rows {list(hy)}')
        on = mug & him
        self.assertEqual(int(on.sum()), 0,
                         f'{name}: {mugs[0]} draws {int(on.sum())} pixels over his picture, first at {np.argwhere(on)[:3].tolist()}')
        left = [(y, int(x)) for y in range(top, bottom + 1) if f[y].any()
                for x in np.nonzero(mug[y, :np.nonzero(f[y])[0][0]])[0]]
        self.assertEqual(left, [], f'{name}: {mugs[0]} shows handle left of his fist at (y, x) {left[:5]}')

    def test_the_hole_of_the_handle_is_not_filled_white(self):
        """Inside the handle nothing is near-white (the owner, 2026-12-14: 'white pixels above his hand holding the
        mug'). The mug was made on white and the cut left the handle's opening white; since 2026-12-14 the
        mug is the element mug-empty's, made on magenta. The hole is columns 26 to 47 and rows 111 to 170 of the
        256-pixel picture, inside the handle's outline: filled, 1,281 of its pixels were near-white in
        glass-pour.png, and 441 and 507 in the pour pictures, where his fist covers the rest."""
        for name in ('art/obj/glass-pour.png', 'art/obj/pour-02.png', 'art/obj/pour-05.png'):
            a = np.asarray(Image.open(os.path.join(THEME, name)).convert('RGBA')).astype(int)
            k = a.shape[1] // 256
            box = a[111 * k:171 * k, 26 * k:48 * k]
            white = int(((box[..., 3] > 200) & (box[..., :3].min(axis=-1) > 235)).sum())
            self.assertLess(white, 40 * k * k, f'{name}: {white} near-white pixels inside the handle, a filled hole')

    def test_the_mug_by_player_04_has_its_handle_behind_his_fist(self):
        self.check('sprite-bartender_part-05')

    def test_the_mug_by_player_01_has_its_handle_behind_his_fist(self):
        self.check('sprite-bartender_part-02')


if __name__ == '__main__':
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        THEME = sys.argv.pop(1)
    unittest.main()
