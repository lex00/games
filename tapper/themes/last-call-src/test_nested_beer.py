# Every drinking guest's glass, beer and bands are one nested sprite of his (scripts/nested_beer.py,
# gameprinter issue 169), drawn after him and the guests before him, so a guest beside him no longer empties
# his mug (the owner, 2026-12-16, of the red-hat guest at tapper.beer-drinks.008 frame 568: '568 approved').
#
# What is checked, without a render:
# - every drink pose of the sheets has a block anchored on its body, but the three whose drinking pose was
#   never made (GA01, GB01, GC01: the README's glass check), and each block claims his glass, counts his
#   bands and holds the whole glass and a beer sprite by the count;
# - each beer sprite has frames 1 to 6, each picture there and 48 by 32 game pixels at the theme's scale;
# - the beer's level follows the bands: picture N's top row, in the band columns, is the top of the N-th band
#   (drinkmug.BAND_ROWS, 2 game pixels a band), its beer grows with N, and it fills those columns from there
#   down as far as the glass's inside reaches;
# - no line of the older forms is left (beer or glass pieces on the bands, beer on the body counted by the
#   bands, glass-back, glass-front, glass-patch pictures), and a second run of the script changes nothing;
# - the script turns a made-up guest's body lines (guest_beer.art_lines) into his block.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import sys
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, '..', 'last-call', 'theme')
ART_TXT = os.path.join(THEME, 'art.txt')
S = next((int(l.split()[1]) for l in open(ART_TXT) if l.startswith('scale ')), 2)
os.environ.setdefault('THEME_SCALE', str(S))
sys.path.insert(0, os.path.join(HERE, 'runway'))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import guest_beer  # noqa: E402
import mug_check  # noqa: E402
import nested_beer  # noqa: E402

NEVER_MADE = {'GA01', 'GB01', 'GC01'}


def lines():
    with open(ART_TXT) as f:
        return f.read().split('\n')


def alpha(path):
    return np.asarray(Image.open(os.path.join(THEME, path)).convert('RGBA'))[..., 3] > 0


class NestedBeer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.theme = mug_check.Theme(os.path.join(THEME, '..'))
        cls.drinks = [(c, b) for c, b, h, k in mug_check.poses() if k == 'drink']

    def test_every_drink_has_a_block(self):
        missing, have = [], set()
        for cell, body in self.drinks:
            nest = self.theme.nested_drink(body)
            if nest is None:
                missing.append(cell)
                continue
            glass, counts, top = nest
            have.add(body)
            self.assertTrue(glass, f'{top}: no glass in the mug')
            self.assertEqual(sorted(counts), list(range(1, 7)), f'{top}: beer frames')
        self.assertEqual(set(missing), NEVER_MADE, 'drink poses with no nested sprite')
        self.assertEqual(len(have), len(self.drinks) - len(NEVER_MADE))

    def test_each_block_claims_glass_and_counts_bands(self):
        for top, ins in self.theme.inputs.items():
            if not top.startswith('guest-drink-'):
                continue
            self.assertEqual(ins.get('glass'), ('claim', 'sprite-customer-24'), top)
            self.assertEqual(ins.get('bands'), ('count', 'sprite-bonus_object-15'), top)

    def test_frames_there_at_scale(self):
        for cell, body in self.drinks:
            nest = self.theme.nested_drink(body)
            if nest is None:
                continue
            for n, rule in nest[1].items():
                self.assertIsNone(self.theme.file_fault(rule), f'{body} frame {n}')
                self.assertEqual(rule[1:3], (48, 32), f'{body} frame {n}')

    def test_level_follows_bands(self):
        x1 = guest_beer.BAND_DX * S + guest_beer.BAND_X[0]
        cols = slice(x1, x1 + 6 * S)
        names = sorted({m.group(1) for l in lines() for m in [re.match(r'^#\+ sprite_frame beer-(\S+) 1 ', l)] if m})
        self.assertGreater(len(names), 20)
        for name in names:
            last = 0
            for n in range(1, 7):
                a = alpha(f'art/drink/beer-{name}-{n}.png')
                band_top = guest_beer.BAND_ROWS[0] - 2 * S * (n - 1)
                rows = np.where(a[:, cols].any(1))[0]
                self.assertTrue(len(rows), f'beer-{name}-{n}: no beer in the band columns')
                self.assertEqual(rows.min(), band_top, f'beer-{name}-{n}: top row in the band columns')
                self.assertTrue(a[band_top:guest_beer.BAND_ROWS[1], cols].any(1).all(),
                                f'beer-{name}-{n}: a row of the bands with no beer in the band columns')
                self.assertGreater(a.sum(), last, f'beer-{name}-{n}: no more beer than {n - 1} bands')
                last = a.sum()

    def test_no_older_form_left(self):
        old = re.compile(r'also sprite-bonus_object-15 art/drink/|art/drink/glass-(back|front|patch)-|'
                         r'^#\+ with sprite-bonus_object-15\*\d[+-]\d+&sprite-customer-24.*'
                         r'also sprite-customer-[0-9a-f]+@\d art/drink/beer-')
        left = [l[:120] for l in lines() if old.search(l)]
        self.assertEqual(left, [])
        self.assertEqual(nested_beer.rewrite(lines())[0], lines(), 'a second run changes something')
        for f in os.listdir(os.path.join(THEME, 'art', 'drink')):
            self.assertIsNone(re.match(r'glass-(back|front|patch)-|beer-.*-left\.png$', f), f)

    def test_turns_a_made_up_guest(self):
        body, name = 'sprite-customer-ab@2', 'testguest'
        art = ['#+ with sprite-customer-ab@2 sprite-customer-cd@2 also sprite-customer-24@2 art/drink/glass-24.png 48 32 -32 0',
               '#+ with sprite-customer-ab@2 pic sprite-customer-24@2 art/sprite-customer-24-with-ab-bank2.png 32 32 0 0',
               '# the made-up guest'] + guest_beer.art_lines(body, name).rstrip('\n').split('\n')
        out, todo = nested_beer.rewrite(art)
        self.assertEqual(todo, {body: name})
        self.assertIn('#+ with sprite-customer-cd@2 also sprite-customer-24@2 art/drink/glass-24.png 48 32 -32 0', out)
        self.assertIn('#+ sprite_anchor guest-drink-ab-bank2 sprite-customer-ab@2', out)
        self.assertIn('#+ sprite_slot guest-drink-ab-bank2/mug beer beer-testguest under at -32 0 frame bands', out)
        self.assertIn('#+ sprite_slot guest-drink-ab-bank2/mug arm arm-sprite-customer-24-with-ab-bank2 under at 0 0', out)
        self.assertIn('#+ sprite_frame beer-testguest 6 art/drink/beer-testguest-6.png 48 32 0 0', out)
        self.assertFalse([l for l in out if 'bonus_object-15*' in l])
        # Each sprite is defined before a slot names it.
        seen = set()
        for l in out:
            w = l.split()
            if l.startswith('#+ sprite '):
                seen.add(w[2])
            elif l.startswith('#+ sprite_slot '):
                self.assertIn(w[4], seen, l)
        self.assertEqual(nested_beer.rewrite(out)[0], out)


if __name__ == '__main__':
    unittest.main()
