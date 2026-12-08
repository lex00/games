# Last Call's close-up bartender in the bonus round meets at the neck (row
# last-call-bonus-bartender-neck-seam; the owner, 2026-12-01: 'i think the
# bartender needs to be rendered as a single pose for the bonus scene or
# something... his neck doesn't meet the rest of his body well').
#
# The board draws the close-up (poses A04 to A07) as three pictures: a top piece
# at x 0 and the same piece again at x 32 flipped, over a lower-left piece at
# 0,32 and a lower-right one at 32,32 (theme look where, clip tapper.bonus.001:
# the lower pieces early in the sprite list, the head's two copies near its
# end). A flipped copy can't have a picture of its own, so a head fitted as two
# halves shows his left half mirrored on his right, over a lower-right piece
# that is his real right side: a step at the neck and shoulder. So each pose is
# one picture of the whole figure, hung on the lower-left piece, and the other
# pieces are blank.
#
# Run: python3 -I -B -m unittest discover -s tapper/themes/last-call-src -p 'test_*.py'
import os
import re
import unittest

import numpy as np
from PIL import Image

THEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'last-call', 'theme')
POSES = {                      # top piece, lower left, lower right
    'A04': ('5c', '5d', '5e'),
    'A05': ('5f', '60', '61'),
    'A06': ('62', '63', '64'),
    'A07': ('65', '66', '67'),
}

def theme_scale(path=os.path.join(THEME, 'art.txt')):
    """Canvas pixels to a game pixel: art.txt's `scale` line."""
    with open(path) as f:
        return int(re.search(r'^scale (\d+)', f.read(), flags=re.M).group(1))


THEME_SCALE = theme_scale()    # 8 since 2026-12-07; each picture a line draws is that many pixels a game pixel
SCALE = 2                      # the canvas the measures below are taken on: 2 pixels a game pixel, whatever the
                               # theme's scale. The seam's limits were set there, and row against row at 8 a
                               # game pixel reads a bow tie's edge as a seam
FIRST = ('5a', '5b')           # his first frame of the round: head, and the middle 32 under it (cells W02, W03)
PAD = 64                       # game pixels round the figure a picture may reach into
JOIN = 32                      # the game row the lower pieces start on


def rules(path=os.path.join(THEME, 'art.txt')):
    with open(path) as f:
        text = f.read()
    pics = {}
    for name, art, w, h, dx, dy in re.findall(r'^pic sprite-bonus_object-(\w+) (\S+) (\d+) (\d+) (-?\d+) (-?\d+)', text, flags=re.M):
        pics[name] = (art, int(w), int(h), int(dx), int(dy))
    return pics


def draw(canvas, theme, line, x, y, flip=False):
    art, w, h, dx, dy = line
    a = Image.open(os.path.join(theme, art)).convert('RGBA').resize((w * SCALE, h * SCALE), Image.NEAREST)
    a = np.asarray(a)
    if flip:                   # mirrored in the piece's own 32-pixel box, as the board flips it
        a = a[:, ::-1]
        dx = 32 - dx - w
    x0, y0 = (PAD + x + dx) * SCALE, (PAD + y + dy) * SCALE
    region = canvas[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
    on = a[..., 3] > 0
    region[on] = a[on]


def figure(pose, pics, theme=THEME):
    head, left, right = POSES[pose]
    canvas = np.zeros(((64 + 2 * PAD) * SCALE, (64 + 2 * PAD) * SCALE, 4), np.uint8)
    for code, x, y, flip in ((left, 0, 32, False), (right, 32, 32, False), (head, 0, 0, False), (head, 32, 0, True)):
        draw(canvas, theme, pics[code], x, y, flip)
    return canvas[PAD * SCALE:(PAD + 64) * SCALE, PAD * SCALE:(PAD + 64) * SCALE].astype(int)


def body_span(row):
    """The opaque run through the figure's middle: his neck, collar or shoulders."""
    on = row[:, 3] > 0
    mid = row.shape[0] // 2
    if not on[mid]:
        return None
    x0 = mid
    while x0 > 0 and on[x0 - 1]:
        x0 -= 1
    x1 = mid
    while x1 < len(on) - 1 and on[x1 + 1]:
        x1 += 1
    return x0, x1


def seam(fig):
    """How far the rows either side of the join differ, against the figure's own row-to-row change."""
    def step(y):
        a, b = fig[y], fig[y + 1]
        both = (a[:, 3] > 0) & (b[:, 3] > 0)
        return np.abs(a[both, :3] - b[both, :3]).sum(-1).mean() if both.any() else 0.0
    j = JOIN * SCALE - 1
    usual = np.median([step(y) for y in range(16, 112) if abs(y - j) > 3])
    return step(j), usual


class BonusBartenderNeck(unittest.TestCase):
    def test_every_close_up_piece_has_a_picture(self):
        pics = rules()
        for pose, codes in POSES.items():
            for code in codes:
                self.assertIn(code, pics, f'{pose}: sprite-bonus_object-{code} has no pic line, so the board draws its own close-up')

    def test_the_neck_meets_the_body(self):
        pics = rules()
        for pose, codes in POSES.items():
            if not all(c in pics for c in codes):
                self.fail(f'{pose}: a piece has no picture')
            fig = figure(pose, pics)
            j = JOIN * SCALE
            above, below = body_span(fig[j - 1]), body_span(fig[j])
            self.assertIsNotNone(above, f'{pose}: the backdrop shows in his middle just above the join')
            self.assertIsNotNone(below, f'{pose}: the backdrop shows in his middle just below the join')
            for side, a, b in (('left', above[0], below[0]), ('right', above[1], below[1])):
                self.assertLessEqual(abs(a - b), SCALE, f'{pose}: his {side} side steps {abs(a - b)} canvas pixels at the join ({above} over {below})')
            got, usual = seam(fig)
            self.assertLessEqual(got, 1.75 * usual,f'{pose}: the rows either side of the join differ by {got:.0f}, where his rows usually differ by {usual:.0f}')

    def test_his_right_side_is_his_own(self):
        """The head's right half is not his left half mirrored."""
        pics = rules()
        for pose, codes in POSES.items():
            if not all(c in pics for c in codes):
                self.fail(f'{pose}: a piece has no picture')
            fig = figure(pose, pics)
            top = fig[:JOIN * SCALE]
            left, right = top[:, :32 * SCALE], top[:, 32 * SCALE:][:, ::-1]
            both = (left[..., 3] > 0) & (right[..., 3] > 0)
            same = (np.abs(left[..., :3] - right[..., :3]).sum(-1) <= 6) & both
            self.assertLess(same.sum() / max(both.sum(), 1), 0.5, f'{pose}: the top right is the top left mirrored')

    def test_his_first_frame_is_one_picture(self):
        """The round's first frame (the owner, 2026-12-07: 'he needs to be rendered as one piece like the
        others are now'): the board draws his head (5a) and his middle (5b) at one x, 32 apart, neither flipped
        (theme look where, clip tapper.bonus.001), so one picture of 32 by 64 hangs on one and the other is blank."""
        pics = rules()
        head, middle = FIRST
        for code in FIRST:
            self.assertIn(code, pics, f'sprite-bonus_object-{code} has no pic line, so the board draws its own')
        whole = [c for c in FIRST if not pics[c][0].endswith('blank.png')]
        self.assertEqual(len(whole), 1, f'one of the two pieces carries the figure and the other is blank: {[pics[c] for c in FIRST]}')
        art, w, h, dx, dy = pics[whole[0]]
        self.assertEqual((w, h, dx), (32, 64, 0), f'the picture is the box of the two pieces, 32 by 64: {pics[whole[0]]}')
        self.assertEqual(dy, 0 if whole[0] == head else -32, 'the picture starts on the top row of the head')
        blank = np.asarray(Image.open(os.path.join(THEME, pics[[c for c in FIRST if c != whole[0]][0]][0])).convert('RGBA'))
        self.assertEqual(int((blank[..., 3] > 0).sum()), 0, 'the other piece draws nothing')
        img = Image.open(os.path.join(THEME, art)).convert('RGBA')
        self.assertEqual(img.size, (32 * THEME_SCALE, 64 * THEME_SCALE), f'{art} is 32 by 64 game pixels at the scale of the theme')
        full = np.asarray(img)[..., 3] > 0
        # At the picture's own pixels: solid from side to side through the game row above the join and the one below.
        for y in range((JOIN - 1) * THEME_SCALE, (JOIN + 1) * THEME_SCALE):
            xs = np.nonzero(full[y])[0]
            self.assertGreater(len(xs), 24 * THEME_SCALE, f'row {y}: his shoulders are {len(xs)} pixels wide')
            self.assertEqual(len(xs), xs[-1] - xs[0] + 1, f'row {y}: a gap in him at the join')
        fig = np.asarray(img.resize((32 * SCALE, 64 * SCALE), Image.NEAREST)).astype(int)
        j = JOIN * SCALE
        on = fig[..., 3] > 0
        for side, a, b in (('left', np.nonzero(on[j - 1])[0][0], np.nonzero(on[j])[0][0]), ('right', np.nonzero(on[j - 1])[0][-1], np.nonzero(on[j])[0][-1])):
            self.assertLessEqual(abs(int(a) - int(b)), SCALE, f'his {side} side steps {abs(int(a) - int(b))} pixels at the join')
        # No measure of colour across the join here: the picture is one file, and the row where the sprites meet
        # is where his chin ends over the bow tie, which reads as a change of colour in any drawing of him.


if __name__ == '__main__':
    unittest.main()
