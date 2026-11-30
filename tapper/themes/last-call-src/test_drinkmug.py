# A whole run of runway/drinkmug.py leaves Last Call as it is (row
# drinkmug-reads-moved-kit-sheets). The script cut each drinking guest and the
# bartender out of the kit's contact sheets, whose layout changed: the sheets
# now draw each pose as its whole figure with its words above it, so a whole run
# put the bartender's mug corner 10 rows low, failed seven guests' corner check
# and would have dropped their cuts from art.txt. It now reads each picture as
# `gp theme look piece --scale 1` draws it from the person's own romset
# (--pieces), and cuts the three glasses held in a fist for the approved
# pictures of the person's copy of the theme (--approved), as the --glass run
# that wrote them did.
#
# The run is on a scratch copy of the theme's art.txt, art/obj/mug-23.png and
# art/drink; art.txt must come out byte for byte, each picture of art/drink
# pixel for pixel, with no picture added.
#
# Needs the pieces, which come from the person's ROM and are never in a repo:
#     gp theme look piece --game tapper sprite-customer-CODE --scale 1 -o PIECES_DIR/sprite-customer-CODE.png
#     gp theme look piece --game tapper sprite-player-41 --scale 1 -o PIECES_DIR/sprite-player-41.png
# for each CODE of DRINK (runway/drinkers.py). Without them it is skipped.
#
# Run: python3 -I -B tapper/themes/last-call-src/test_drinkmug.py [PIECES_DIR [APPROVED_COPY]]
# (defaults ~/.gameprinter/work/pieces/drinkmug and ~/.gameprinter/work/themes/last-call/theme).
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, '..', 'last-call', 'theme')
PIECES = os.path.expanduser('~/.gameprinter/work/pieces/drinkmug')
APPROVED = os.path.expanduser('~/.gameprinter/work/themes/last-call/theme')
sys.path.insert(0, os.path.join(HERE, 'runway'))
from drinkers import DRINK  # noqa: E402


def wanted():
    return [f'sprite-customer-{c}.png' for c in DRINK] + ['sprite-player-41.png']


class WholeRun(unittest.TestCase):
    def test_a_whole_run_leaves_the_rules_and_the_glasses_as_they_are(self):
        missing = [n for n in wanted() if not os.path.exists(os.path.join(PIECES, n))]
        if missing:
            self.skipTest(f'no pieces drawn from a romset in {PIECES} ({len(missing)} missing)')
        scratch = tempfile.mkdtemp(prefix='drinkmug-', dir=HERE)
        try:
            os.makedirs(os.path.join(scratch, 'art', 'obj'))
            shutil.copy(os.path.join(THEME, 'art.txt'), scratch)
            shutil.copy(os.path.join(THEME, 'art', 'obj', 'mug-23.png'), os.path.join(scratch, 'art', 'obj'))
            shutil.copytree(os.path.join(THEME, 'art', 'drink'), os.path.join(scratch, 'art', 'drink'))
            run = subprocess.run(
                [sys.executable, '-I', '-B', os.path.join(HERE, 'runway', 'drinkmug.py'), scratch,
                 os.path.join(scratch, 'sheet.png'), '--pieces', PIECES, '--approved', APPROVED],
                capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            with open(os.path.join(THEME, 'art.txt')) as f:
                before = f.read().splitlines()
            with open(os.path.join(scratch, 'art.txt')) as f:
                after = f.read().splitlines()
            changed = [f'-{b}\n+{a}' for b, a in zip(before, after) if a != b]
            self.assertEqual(len(after), len(before), f'art.txt went from {len(before)} lines to {len(after)}')
            self.assertEqual(changed, [], 'art.txt changed:\n' + '\n'.join(changed[:10]))
            drink = sorted(os.listdir(os.path.join(THEME, 'art', 'drink')))
            self.assertEqual(sorted(os.listdir(os.path.join(scratch, 'art', 'drink'))), drink)
            for name in drink:
                a = np.asarray(Image.open(os.path.join(THEME, 'art', 'drink', name)).convert('RGBA'))
                b = np.asarray(Image.open(os.path.join(scratch, 'art', 'drink', name)).convert('RGBA'))
                self.assertEqual(a.shape, b.shape, name)
                off = int((a != b).any(axis=-1).sum())
                self.assertEqual(off, 0, f'art/drink/{name}: {off} pixels differ')
        finally:
            shutil.rmtree(scratch, ignore_errors=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        PIECES = sys.argv.pop(1)
        if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
            APPROVED = sys.argv.pop(1)
    unittest.main()
