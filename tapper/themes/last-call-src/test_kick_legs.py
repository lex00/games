"""His legs in the kick at a level's end are one picture that meets his torso (runway/kick_legs.py).

    python3 -m pytest test_kick_legs.py
"""
import os
import re
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(os.path.dirname(HERE), 'last-call', 'theme')


class KickLegs(unittest.TestCase):
    def test_the_legs_meet_the_torso_and_part_45_draws_nothing(self):
        """The owner, 2026-12-14: 'During celebration after kicking glass his body separates'. Before, the legs'
        top row was 4 rows under the torso's last row and their waist 4 pixels to one side of his vest."""
        art = open(os.path.join(THEME, 'art.txt')).read()
        held = re.findall(r'^#\+ with (.*?) pic (sprite-bartender_part-4[56]) (\S+) (\d+) (\d+) (-?\d+) (-?\d+)$', art, flags=re.M)
        held = {h[1]: h for h in held if 'sprite-player-43' in h[0].split()}
        self.assertEqual(sorted(held), ['sprite-bartender_part-45', 'sprite-bartender_part-46'])
        for h in held.values():
            for mug in ('17', '10', '11', '12', '13'):
                self.assertIn(f'sprite-bonus_object-{mug}', h[0].split(), 'the rule lets go as the mug passes his legs')
        self.assertEqual(held['sprite-bartender_part-45'][2], 'art/obj/blank.png')
        _, _, file, w, h, dx, dy = held['sprite-bartender_part-46']
        w, h, dx, dy = int(w), int(h), int(dx), int(dy)
        self.assertEqual(w, 32 - 2 * dx, 'the picture must be as wide each side of the sprite: he kicks facing both ways')
        legs = np.asarray(Image.open(os.path.join(THEME, file)).convert('RGBA'))[..., 3] > 127
        k = legs.shape[1] // w
        torso = np.asarray(Image.open(os.path.join(THEME, 'art/sprite-player-43.png')).convert('RGBA'))[..., 3] > 127
        # Unturned, the board draws part 46 10 right of and 32 below the torso (theme look where, tapper.clear-stage.001).
        top = next(y for y in range(legs.shape[0]) if legs[y].sum() > 8 * k)
        self.assertLessEqual((32 + dy) * k + top, 32 * k + k, 'a slit between his vest and his legs')
        waist = np.nonzero(legs[top + k])[0]
        vest = np.nonzero(torso[-1])[0]
        legs_mid = (10 + dx) * k + (waist[0] + waist[-1]) / 2
        vest_mid = (vest[0] + vest[-1]) / 2
        self.assertLess(abs(legs_mid - vest_mid), 3 * k, f'his waist is {abs(legs_mid - vest_mid) / k:.1f} game pixels to one side of his vest')


if __name__ == '__main__':
    unittest.main()
