"""font: the theme's letters. runway/font16.py as kept, then the two later passes that had no kept script.
Input lettering.png (runway/samples/lettering.png). Outputs theme/art/font/NAME.png, 45 pictures of 32 by 32.

1. font16.py THEME, as kept: each glyph cut from the sample onto a navy plate (22, 30, 58). Its output is
   byte for byte the 45 files of games commit b46dec4.
2. The plate made clear (games commit 3b1648d, 2026-11-25): every pixel that is exactly the plate's colour
   becomes (0, 0, 0, 0). The commit's words: "That one colour is now clear in every letter picture". This
   gives the 45 files of 3b1648d pixel for pixel.
3. The holes made clear (games commit d47f608, 2026-11-26), for the pictures named letter-*: the commit's
   words are "a pixel with the letter's face on both sides of it in its row or its column" is a counter
   pixel, and "each counter pixel more than one pixel from the face is clear, so a one-pixel brown rim
   stays". The code of that pass is lost; holes() below is written again from those words. What the words
   do not give was fitted on 2026-12-02 against the files of d47f608 (which are the shipped files):
   - what is face: a warm pixel (red more than 25 above blue, which leaves out the pale grey stripe in a
     hole) that is bright (green above 136);
   - "more than one pixel from the face": none of its eight neighbours is face;
   - copyright and glass are not touched (the commit says they are unchanged; this rule would clear 66 and
     15 pixels of them), so the pass is taken to have run on letter-* alone;
   - one more clause, EDGE: a pixel with green 137 or 138 is face only when its red is at most 18 above its
     green. Without it the rule gives every picture but two: letter-K (1 pixel) and letter-U (3 pixels)
     keep a rim pixel the shipped files have clear. The clause is a fit to those 4 pixels and nothing in
     the commit's words asks for it.
   A second run of holes() over its own output clears nothing, as the commit says of its pass.
"""
import os
import sys

import numpy as np
from PIL import Image

from _adopted import THEME, lay, sample

K = int(os.environ.get('THEME_SCALE', '2')) // 2   # font16.py reads the same name; 1 at the theme's scale 2
PLATE = (22, 30, 58, 255)
WARM = 25        # face: red - blue above this
BRIGHT = 136     # face: green above this
EDGE = (138, 18)  # green up to 138 is face only with red - green at most 18 (the fitted clause)


def grow(m):
    """m and its eight neighbours."""
    e = m.copy()
    e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
    e[1:, 1:] |= m[:-1, :-1]; e[:-1, :-1] |= m[1:, 1:]; e[1:, :-1] |= m[:-1, 1:]; e[:-1, 1:] |= m[1:, :-1]
    return e


def holes(a):
    """The counter pixels of one letter that are more than one pixel from its face, as a mask."""
    c = a.astype(int)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    solid = c[..., 3] > 0
    face = solid & (r - b > WARM) & (g > BRIGHT) & ((g > EDGE[0]) | (r - g <= EDGE[1]))
    left = np.maximum.accumulate(face, axis=1); right = np.maximum.accumulate(face[:, ::-1], axis=1)[:, ::-1]
    up = np.maximum.accumulate(face, axis=0); down = np.maximum.accumulate(face[::-1], axis=0)[::-1]
    counter = solid & ~face & ((left & right) | (up & down))
    near = face
    for _ in range(K):          # one pixel from the face at scale 2, K pixels at another
        near = grow(near)
    return counter & ~near


lay('art/font')
sample('lettering.png')
import font16  # noqa: E402

sys.argv = ['font16.py', THEME]
sys.stdout = sys.stderr
font16.main()
folder = os.path.join(THEME, 'art/font')
for name in sorted(os.listdir(folder)):
    a = np.asarray(Image.open(os.path.join(folder, name)).convert('RGBA')).copy()
    a[(a == PLATE).all(axis=2)] = 0
    if name.startswith('letter-'):
        a[holes(a)] = 0
    Image.fromarray(a, 'RGBA').save(os.path.join(folder, name))
