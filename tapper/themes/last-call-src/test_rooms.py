# Last Call's rooms name the sets they are drawn on (row
# rbtapper-black-holes-on-page). The rooms are built on the background tile
# codes of tapper, tapperg and tappera, which share one pair of background
# chips. rbtapper and sutapper lay their screens out in codes of their own,
# and a room built over them left black cells all over the Root Beer set's
# canvas, so every room names its sets and leaves those two out: there the
# board's own screens show.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import unittest

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme', 'art.txt')
DRAWN_ON = ('tapper', 'tapperg', 'tappera')
OWN_CODES = ('rbtapper', 'sutapper')


class Rooms(unittest.TestCase):
    def test_every_room_names_its_sets_and_leaves_out_root_beer(self):
        with open(ART) as f:
            rooms = [line.rstrip('\n') for line in f if line.startswith('#+ room ')]
        self.assertGreaterEqual(len(rooms), 9, 'Last Call has nine rooms or more')
        for room in rooms:
            words = [w[len('sets='):] for w in room.split() if w.startswith('sets=')]
            self.assertEqual(len(words), 1, f'{room}: names its sets once')
            sets = words[0].split(',')
            for s in DRAWN_ON:
                self.assertIn(s, sets, f'{room}: {s} left out')
            for s in OWN_CODES:
                self.assertNotIn(s, sets, f"{room}: built on {s}'s own codes")


if __name__ == '__main__':
    unittest.main()
