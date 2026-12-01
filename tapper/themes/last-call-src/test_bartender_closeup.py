# Last Call's bartender close-up in the bonus round (row
# bonus-bartender-closeup-look). The owner, 2026-11-30, of the first close-up:
# 'bartender also doesn't look like the other sprites he went back to the mario
# look'. Two tries of his head (pose editor cell W02) are made: 18a199a3, with
# the approved wording and R01 as the look ('it's not bad'), and 95bca605, made
# with his face from R13 as @face. Watching the bonus round on 2026-12-01 the
# owner saw 'bartender here is still original sprite': W02 has no picked and
# approved picture, so the room still draws the board's close-up.
#
# Done when the owner has picked one of the two in the pose editor and approved
# it: W02.toml has approved = true and picked = one of them. Ignored until then;
# the landing of his APPROVE takes the skip off.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import tomllib
import unittest

POSE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose-run', 'poses', 'W02.toml')

TRIES = {
    '18a199a312338dd7321ea94f164889679d47762468499685621bd7302d6e2692': 'without the face reference',
    '95bca6053b23631d49af3382122364a60ea05cf03a63977830ef33af859ac1a2': 'with the face from R13',
}


class BartenderCloseup(unittest.TestCase):
    @unittest.skip('waits on the owner picking a W02 try in the pose editor')
    def test_w02_is_one_of_the_two_tries_and_approved(self):
        with open(POSE, 'rb') as f:
            pose = tomllib.load(f)
        self.assertEqual(pose.get('cell'), 'W02')
        self.assertIn(pose.get('picked'), TRIES, 'W02 picks neither try the owner was shown')
        self.assertTrue(pose.get('approved'), 'W02 is not approved: the room still draws the board close-up')


if __name__ == '__main__':
    unittest.main()
