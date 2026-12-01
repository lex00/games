# Last Call's breaking glass falls the right way up, and the level end's burst
# sits on the glass (row breaking-glass-fall-drawn-upside-down). Found
# 2026-11-30 on tapper.clear-stage.001 frames 44-55: the board runs the break's
# codes 13 12 11 12 13, and the falling 12 and 13 are the rising ones drawn
# flipped top to bottom. The page flips the theme's picture with the board's
# sprite, and its offset across the 32 by 32 box with it, so break-fall.png
# (its spill along its bottom edge, the shards above) came out with the spill
# along the top and the shards hanging below the box.
#
# Each fall rule (`timed ... after=`, the falling 12 and 13, in play and at the
# level's end) must name a picture that is break-fall.png turned top to bottom,
# placed so that the board's flip lands it centred across the box and standing
# on the box's bottom row. The level end's burst (the bonus objects' 11 after
# 13), thrown beside the bartender, must be centred on the box and no more than
# 64 across, so it no longer hides most of him.
#
# Run: python3 -I -B tapper/themes/last-call-src/test_break.py
import os
import re
import unittest

from PIL import Image, ImageChops

THEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme')
CELL = 32
FALLS = [('sprite-mug-12', 'sprite-mug-12'), ('sprite-mug-13', 'sprite-mug-11'),
         ('sprite-bonus_object-12', 'sprite-bonus_object-12'),
         ('sprite-bonus_object-13', 'sprite-bonus_object-11')]
TIMED = re.compile(r'timed (\S+) \d+ \d+ (\S+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) after=(\S+)\s*$')


def timed(name, after):
    """Every `timed NAME ... after=AFTER` rule of art.txt: (file, w, h, dx, dy)."""
    found = []
    with open(os.path.join(THEME, 'art.txt')) as f:
        for line in f:
            m = TIMED.match(line)
            if m and m.group(1) == name and m.group(7) == after:
                found.append((m.group(2),) + tuple(int(m.group(i)) for i in range(3, 7)))
    return found


class Break(unittest.TestCase):
    def test_fall_is_the_right_way_up_under_the_boards_flip(self):
        fall = Image.open(os.path.join(THEME, 'art', 'obj', 'break-fall.png')).convert('RGBA')
        for name, after in FALLS:
            rules = timed(name, after)
            self.assertTrue(rules, f'art.txt has no fall rule for {name} after {after}')
            for path, w, h, dx, dy in rules:
                im = Image.open(os.path.join(THEME, path)).convert('RGBA')
                turned = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                self.assertEqual(turned.size, fall.size, f'{name}: {path}')
                self.assertIsNone(ImageChops.difference(turned, fall).getbbox(),
                                  f'{name}: {path}, as the board flips it, is not break-fall.png the right way up')
                # The flip mirrors the offset across the box: drawn from CELL-dy-h to CELL-dy.
                self.assertEqual(CELL - dy, CELL, f'{name}: under the flip it stands {dy} off the box\'s bottom row')
                self.assertEqual(2 * dx + w, CELL, f'{name}: not centred across the box')

    def test_level_end_burst_is_centred_on_the_box(self):
        rules = timed('sprite-bonus_object-11', 'sprite-bonus_object-13')
        self.assertTrue(rules, 'art.txt has no burst rule for the level end')
        for path, w, h, dx, dy in rules:
            self.assertEqual(path, 'art/obj/break-burst.png')
            self.assertEqual((2 * dx + w, 2 * dy + h), (CELL, CELL), f'burst {w}x{h} at {dx},{dy} is not centred on the box')
            self.assertLessEqual(max(w, h), 64, f'burst {w}x{h} is bigger than 64 across')


if __name__ == '__main__':
    unittest.main()
