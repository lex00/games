# Last Call's cowboy holds his own mug, drawn into his drinking picture (row
# glass-handle-hidden-in-the-hand; the owner, 2026-11-30: YES, drop the pasted
# glass, each drinker's redrawn picture holds its own mug, clear glass, hand in
# front, the handle's ends above and below his fingers).
#
# The board draws a guest drinking as his picture (1f) and the one 32 to its
# right (24), and stacks the drink as up to six bands at his x + 33 to 41 and
# y + 6 to 21, which go one by one as he drinks (runway/drinkmug.py). So the
# mug in his own picture must be where that drink is: its glass reaches round
# the bands' box, or the drink hangs out of it.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import unittest

import numpy as np
from PIL import Image

THEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme')
PAIRS = {
    'in play': ('sprite-customer-1f@3', 'sprite-customer-24@3'),
    'attract demo': ('sprite-scene_customer-1f@3', 'sprite-scene_customer-24@3'),
}
DRINK = (33, 6, 41, 21)          # game pixels of the pair, the bands' box
SLACK = 1                        # game pixels the glass may fall short of it on a side


def pictures():
    with open(os.path.join(THEME, 'art.txt')) as f:
        rules = f.read()
    return rules, dict(re.findall(r'^pic (\S+) (art/\S+\.png)', rules, flags=re.M))


def glass(a):
    """The pixels of clear glass: light, nearly grey or bluish, not skin, hat or shirt."""
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    return (al > 0) & (b >= r - 8) & (g >= r - 16) & (r >= 150) & (np.abs(g - b) < 50)


class HeldMug(unittest.TestCase):
    def test_no_pasted_glass_is_laid_over_the_cowboy(self):
        rules, _ = pictures()
        for one, two in PAIRS.values():
            for name in (one, two):
                lines = re.findall(r'^also ' + re.escape(name) + r' (\S+)', rules, flags=re.M)
                self.assertEqual([f for f in lines if 'drink/glass-' in f], [], f'{name}: a pasted glass is laid over him')

    def test_his_own_glass_holds_the_drink(self):
        _, pics = pictures()
        for where, (one, two) in PAIRS.items():
            pair = np.zeros((64, 128, 4), np.uint8)
            for name, x in ((one, 0), (two, 64)):
                self.assertIn(name, pics, f'{where}: no picture for {name}')
                a = np.asarray(Image.open(os.path.join(THEME, pics[name])).convert('RGBA'))
                pair[:a.shape[0], x:x + a.shape[1]] = a[:64, :64]
            m = glass(pair)
            m[:, :40] = False            # his face and hat: the glass is right of x 20
            ys, xs = np.nonzero(m)
            self.assertGreater(len(xs), 40, f'{where}: no glass drawn in his picture ({len(xs)} pixels)')
            x0, y0, x1, y1 = xs.min() // 2, ys.min() // 2, xs.max() // 2, ys.max() // 2
            box = f'his glass covers x {x0} to {x1}, y {y0} to {y1}; the drink is at x {DRINK[0]} to {DRINK[2]}, y {DRINK[1]} to {DRINK[3]}'
            self.assertLessEqual(x0, DRINK[0], f'{where}: {box}')
            self.assertGreaterEqual(x1, DRINK[2] - SLACK, f'{where}: {box}')
            self.assertLessEqual(y0, DRINK[1] + SLACK, f'{where}: {box}')
            self.assertGreaterEqual(y1, DRINK[3] - SLACK, f'{where}: {box}')


if __name__ == '__main__':
    unittest.main()
