# Last Call's drinking glass has its handle in the drinker's fist (row
# drinking-glass-handle-faces-us). The board's mug has its handle on the face
# toward us and the drinker's fist closes round it. Our glass was mug-23 turned
# on its side, so its handle hung under the glass at the far end (the owner,
# 2026-11-30: 'the original has the handle facing us / the update has our mug
# with handle facing down'); a second try drew a loop on the near face but above
# the fist, with the hand holding nothing. runway/drinkmug.py now draws the loop
# round the fist read from the approved pictures: the cowboy's at his own pixels
# x 25 to 34, y 12 to 18, the bartender's at x 24 to 31, y 9 to 15.
#
# Each glass picture (48 by 32 game pixels at the theme's scale, S art pixels each) must show the
# loop's lit glass above the fist and right of it, and nothing under the
# glass's far end where the old handle hung. The loop's parts over his fist are
# cut out (his fingers are drawn in front), so they are not looked for.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
# or python3 -I -B tapper/themes/last-call-src/test_glass.py [DRINK_DIR] for another copy.
import os
import sys
import unittest

from PIL import Image

DRINK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme', 'art', 'drink')
RIM = (58, 74, 100)
# The theme's scale, from its art.txt: 8 since 2026-12-07. The counts below were written at 2 and grow with it.
S = next((int(l.split()[1]) for l in open(os.path.join(DRINK, '..', '..', 'art.txt')) if l.startswith('scale ')), 2)
# name: the fist's box in his own pixels
FISTS = {
    'glass-1f': (25, 12, 34, 18),
    'glass-24': (25, 12, 34, 18),
    'glass-player-41': (24, 9, 31, 15),
}


def lit(p):
    """A pixel of the loop's glass: opaque, bluish white to grey blue, not the dark rim."""
    r, g, b, a = p
    return a == 255 and (r, g, b) != RIM and b >= r and 130 <= r <= 235 and b >= 180


class Glass(unittest.TestCase):
    def test_the_loop_is_round_the_fist_and_nothing_hangs_under_the_glass(self):
        for name, (x0, y0, x1, y1) in FISTS.items():
            im = Image.open(os.path.join(DRINK, f'{name}.png')).convert('RGBA')
            self.assertEqual(im.size, (48 * S, 32 * S), name)
            px = im.load()
            count = lambda xs, ys: sum(1 for y in ys for x in xs if lit(px[x, y]))
            # the loop's top bar: the game pixel above the fist, over its columns
            above = count(range(x0 * S, x1 * S + S), range(y0 * S - S, y0 * S))
            # its right bar: the game pixel right of the fist, down its rows
            right = count(range(x1 * S + S, x1 * S + 2 * S), range(y0 * S, y1 * S + S))
            self.assertGreaterEqual(above, 2 * S * S, f"{name}: no loop above the fist ({above} pixels of lit glass)")
            self.assertGreaterEqual(right, S * S, f"{name}: no loop right of the fist ({right} pixels of lit glass)")
            # nothing of the glass two game pixels or more below the loop, where the old
            # handle hung under the glass's far end
            below = sum(1 for y in range(y1 * S + 3 * S, 32 * S) for x in range(48 * S) if px[x, y][3] > 0)
            self.assertEqual(below, 0, f'{name}: {below} pixels of glass hang below it')


if __name__ == '__main__':
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        DRINK = sys.argv.pop(1)
    unittest.main()
