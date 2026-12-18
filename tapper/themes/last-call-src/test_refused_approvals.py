# Two of the pose editor's approval cards for Last Call were refused at the games
# commit hook on 2026-12-04, by a stale scan-reviewed.toml entry for theme/art.txt
# that gp 1fbfcc79 has since fixed (row last-call-pose-approvals-refused-by-the-stale-scan-entry):
# cards 1796448122971-6b6cdd51 (the second-room guests DN01-DO02, ER01-ET04) and
# 1796448688894-85decde2 (DP01-DM02, EV01-EV05, EU03, and DL02 approved again with
# another picture). A card landed between them, so neither patch applied as made.
# This checks that every one of those approvals is in the repo: the pose's record
# approved with the picture the person picked, that picture kept, and art.txt
# drawing each fitted picture, the file being the one the fit's frame checks checked
# (once frame-checks.txt, on the records since gameprinter#208: each actor's, room's and
# theme.toml's [[frame_checks]] lines).
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import tomllib
import unittest

from test_character_art import RUN, THEME, art_lines, content_sha

# Each pose and the first 12 hex digits of the picture the person picked for it.
PICKED = {
    'DN01': 'bc579d0c89d6', 'DN02': 'a6b7e413adf2', 'DO01': '9faff0b31c7d', 'DO02': '4c149cb562a1',
    'ER01': 'eecd9e3b226b', 'ER02': '92935fe49aec', 'ER03': 'c4a7223e87a9', 'ER04': 'aa7f911661a2',
    'ER05': '838cbb92e969', 'ES01': '5516333802a5', 'ES02': 'a6dedc5213b3', 'ES03': 'ffe7ae725d32',
    'ES04': '42c4bfe695fb', 'ET01': '300f1535d2ab', 'ET02': 'f5aa9c56f27b', 'ET03': '5d1f243e4191',
    'ET04': '280a8031587f',
    'DP01': 'a6643acd5f27', 'DP02': '171950a9804a', 'DL02': '5fa9404f1715', 'DM01': '288a287d8b24',
    'DM02': '591e0af1a3ad', 'EV01': 'df3b5db31a8f', 'EV02': 'cd64d62b7d7d', 'EV03': '6add1c107550',
    'EV04': 'db659fcda8d1', 'EV05': '45cd2dcf13a2', 'EU03': 'd838d23dfd33',
}

# The game pictures the two cards fitted, as art.txt names them.
DRAWN = [
    'sprite-customer-b4@0', 'sprite-customer-b5@0', 'sprite-customer-b6@0', 'sprite-customer-b7@0',
    'sprite-customer-b8@0', 'sprite-customer-b9@0', 'sprite-customer-ba@0',
    'sprite-customer-b4@1', 'sprite-customer-b5@1', 'sprite-customer-b6@1', 'sprite-customer-b7@1',
    'sprite-customer-b8@1', 'sprite-customer-b9@1', 'sprite-customer-bc@1', 'sprite-customer-bd@1',
    'sprite-customer-be@1', 'sprite-legend-be@1', 'sprite-customer-bf@1',
    'sprite-customer-c0@1', 'sprite-customer-c1@1', 'sprite-customer-c4@1', 'sprite-customer-c5@1',
    'sprite-customer-c6@0', 'sprite-customer-c6@1', 'sprite-customer-c7@1', 'sprite-customer-c8@0',
    'sprite-customer-c8@1', 'sprite-customer-c9@1', 'sprite-customer-ca@1',
]


def frame_checks():
    """PICTURE -> SHA256 of the fit's frame checks, read from the records that hold
    their lines (gp theme build makes frame-checks.txt from them)."""
    here = os.path.dirname(os.path.abspath(__file__))
    files = [os.path.join(here, 'theme.toml')]
    for folder in ('actors', 'rooms'):
        d = os.path.join(here, folder)
        files += [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith('.toml')]
    checks = {}
    for path in files:
        with open(path, 'rb') as f:
            record = tomllib.load(f)
        chunks = record.get('build', record).get('frame_checks', [])
        for chunk in chunks:
            for line in chunk['lines'].split('\n'):
                words = line.split()
                if len(words) >= 3 and not line.startswith('#'):
                    checks[words[0]] = words[2]
    return checks


class RefusedApprovals(unittest.TestCase):
    def test_each_pose_is_approved_with_its_picked_picture_kept(self):
        for cell, sha in PICKED.items():
            path = os.path.join(RUN, 'poses', cell + '.toml')
            self.assertTrue(os.path.exists(path), f'{cell}: no record in pose-run')
            with open(path) as f:
                text = f.read()
            self.assertRegex(text, r'(?m)^approved = true$', f'{cell}: not approved')
            m = re.search(r'^picked = "([0-9a-f]{64})"$', text, re.M)
            self.assertIsNotNone(m, f'{cell}: no picked picture')
            self.assertTrue(m.group(1).startswith(sha), f'{cell}: picked {m.group(1)[:12]}, not {sha}')
            kept = os.path.join(RUN, 'kept', m.group(1) + '.png')
            self.assertTrue(os.path.exists(kept), f'{cell}: picked picture not kept')
            self.assertEqual(content_sha(kept), m.group(1), f'{kept}: not the picture its name says')

    def test_art_txt_draws_each_fitted_picture(self):
        files = {}
        for line in art_lines():
            words = line.split()
            if len(words) >= 3 and words[0] == 'pic':
                files[words[1]] = words[2]
        checks = frame_checks()
        for pic in DRAWN:
            self.assertIn(pic, files, f'art.txt has no pic line for {pic}')
            path = os.path.join(THEME, files[pic])
            self.assertTrue(os.path.exists(path), f'{pic}: {files[pic]} is not in the repo')
            if pic in checks:
                self.assertEqual(content_sha(path), checks[pic], f'{pic}: not the picture the frame checks checked')


if __name__ == '__main__':
    unittest.main()
