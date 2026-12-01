# Last Call's characters are in the repo (row last-call-working-copy-into-the-repo).
# The pose editor on gp serve's page writes its approvals into the person's
# working copy of the theme (~/.gameprinter/work/themes/last-call) and its run
# folder (~/.gameprinter/work/theme-runs/tapper/last-call); until 2026-11-30
# none of it was in git. The fitted character pictures now live in
# ../last-call/theme/art beside the lines that draw them, and the pose run's
# records (each pose's words, its candidates, the picked picture) in
# pose-run/, since a pose can only be made again from them.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import glob
import hashlib
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, '..', 'last-call', 'theme')
RUN = os.path.join(HERE, 'pose-run')
HOME = os.environ.get('GP_HOME') or os.path.join(os.path.expanduser('~'), '.gameprinter')
COPY = os.path.join(HOME, 'work', 'themes', 'last-call', 'theme')

# The working copy drew 65 game pictures from fitted character sprites on 2026-11-30;
# 64 since bonus_object 4e, fitted as the trickster's (empty) lower half, is drawn as
# the counter top instead (art/obj/counter-4e.png, test_counter_mask.py). A picture drawn only
# beside another (`#+ with HEAD pic ...`, the bank-3 hands) counts as drawn.
FITTED_AT_LEAST = 64
# 30 poses were approved when the run first came in; the owner reopens a pose to make it again (the
# trickster's A02 and A03 that evening), so the floor leaves room for a few open at once.
APPROVED_AT_LEAST = 25


def content_sha(path):
    """sha256 of a file's content, read from its Git LFS pointer when the checkout holds one."""
    with open(path, 'rb') as f:
        data = f.read()
    if data.startswith(b'version https://git-lfs'):
        m = re.search(rb'^oid sha256:([0-9a-f]{64})$', data, re.M)
        return m.group(1).decode()
    return hashlib.sha256(data).hexdigest()


def art_lines():
    with open(os.path.join(THEME, 'art.txt')) as f:
        return [line.rstrip('\n') for line in f]


class CharacterArt(unittest.TestCase):
    def test_the_fitted_characters_are_drawn_from_files_in_the_repo(self):
        drawn = []
        for line in art_lines():
            words = line.split()
            if words[:2] == ['#+', 'with'] and len(words) >= 4:
                words = words[3:]
            if len(words) >= 3 and words[0] in ('pic', 'also') and words[2].startswith('art/sprite-'):
                drawn.append(words[2])
                self.assertTrue(os.path.exists(os.path.join(THEME, words[2])), f'{line}: no such file')
        self.assertGreaterEqual(len(drawn), FITTED_AT_LEAST, 'the fitted character sprites are drawn by art.txt')

    def test_every_approved_pose_keeps_its_picked_picture(self):
        approved = 0
        for path in sorted(glob.glob(os.path.join(RUN, 'poses', '*.toml'))):
            with open(path) as f:
                text = f.read()
            if not re.search(r'^approved = true$', text, re.M):
                continue
            approved += 1
            m = re.search(r'^picked = "([0-9a-f]{64})"$', text, re.M)
            self.assertIsNotNone(m, f'{path}: approved with no picked picture')
            cell = os.path.basename(path)[:-len('.toml')]
            # The run that first came in kept every candidate in kept/; the pose editor's
            # APPROVE keeps only the picked one, beside the pose's frame in poses/CELL/.
            places = [os.path.join(RUN, 'kept', m.group(1) + '.png'),
                      os.path.join(RUN, 'poses', cell, m.group(1) + '.png')]
            kept = [p for p in places if os.path.exists(p)]
            self.assertTrue(kept, f'{path}: picked picture not kept')
            for picture in kept:
                self.assertEqual(content_sha(picture), m.group(1), f'{picture}: not the picture its name says')
            self.assertTrue(os.path.exists(os.path.join(RUN, 'poses', cell + '.candidates.jsonl')),
                            f'{cell}: its candidates are not kept')
        self.assertGreaterEqual(approved, APPROVED_AT_LEAST, 'the approved poses are kept')

    def test_the_working_copy_s_sprites_are_in_the_repo_byte_for_byte(self):
        sprites = sorted(glob.glob(os.path.join(COPY, 'art', 'sprite-*.png')))
        if not sprites:
            self.skipTest(f'no working copy of Last Call at {COPY}')
        for path in sprites:
            name = os.path.basename(path)
            here = os.path.join(THEME, 'art', name)
            self.assertTrue(os.path.exists(here), f'{name}: in the working copy, not in the repo')
            self.assertEqual(content_sha(here), content_sha(path), f'{name}: differs from the working copy')


if __name__ == '__main__':
    unittest.main()
