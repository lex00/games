# Last Call's trickster stays behind the bonus round's counter as he rises (row
# trickster-drawn-in-front-of-the-bar). The owner, 2026-11-30: 'trickster floats
# in front of the bar when animated he should be behind the bar'. On the board,
# while he rises the board draws picture 4e at the counter's top (y 224, x 10
# mod 16) over him, and 4e lets the counter show through, so nothing of him is
# seen below the counter's top edge. Last Call's 4e was empty, so all of him was
# drawn over the counter.
#
# The picture art.txt draws for sprite-bonus_object-4e must cover its whole box
# (64 by 64 art pixels, nothing see-through) and be the counter top as the room
# lays it there: pieces/saloon/btop2.png from art column 20 (runway/counter_mask.py).
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import unittest

from PIL import Image

THEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme')


def picture(name):
    """The file art.txt's last plain `pic NAME FILE ...` line draws for NAME."""
    found = None
    with open(os.path.join(THEME, 'art.txt')) as f:
        for line in f:
            m = re.match(r'pic (\S+) (\S+) ', line)
            if m and m.group(1) == name:
                found = m.group(2)
    return found


class CounterMask(unittest.TestCase):
    def test_4e_is_the_counter_top_over_the_rising_trickster(self):
        path = picture('sprite-bonus_object-4e')
        self.assertIsNotNone(path, 'art.txt draws no picture for sprite-bonus_object-4e')
        im = Image.open(os.path.join(THEME, path)).convert('RGBA')
        self.assertEqual(im.size, (64, 64), path)
        px = im.load()
        clear = sum(1 for y in range(64) for x in range(64) if px[x, y][3] < 255)
        self.assertEqual(clear, 0, f'{path}: {clear} of 4096 pixels let him show through the counter')
        piece = Image.open(os.path.join(THEME, 'pieces', 'saloon', 'btop2.png')).convert('RGBA')
        pp = piece.load()
        w = piece.size[0]
        off = sum(1 for y in range(64) for x in range(64) if px[x, y] != pp[(20 + x) % w, y])
        self.assertEqual(off, 0, f"{path}: {off} pixels differ from the counter top it lies on")


if __name__ == '__main__':
    unittest.main()
