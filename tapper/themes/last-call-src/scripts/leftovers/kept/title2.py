"""The Last Call sign at its 14 fill stages, from two model pictures: the full sign and the same sign with empty letters.
    python3 title2.py FULL.png EMPTY.png OUT_DIR
Each letter fills from its bottom, letter after letter from the left: below the drink's level the pixels are the
full sign's, above it the empty sign's, with a line of foam on the drink while it rises.
It takes the theme's scale (THEME_SCALE, 2 when it is not set, which gives the bytes it always gave): the piece is
832 by 320 at scale 2 and K times that over 2, the sign at K times its size and place at 2. The full sign's panel
is 1888 pixels wide for 416 game pixels, 4.5 a game pixel, in large pixels, and the empty sign's is 1228 wide and
is enlarged to the full one's size before the letters are mixed. Over scale 2 the caller gives the two fine signs
(samples/title-fine.png and title-empty-fine.png, the records title-fine and title-empty-fine): their panels are
about 3560 wide, 8.5 a game pixel, so they hold a scale of 8. The two lengths counted in the full sign's pixels
(the border left out of the letters' mask, and the least width of a letter) are for a panel 1888 wide and grow with
the panel over scale 2."""
import os
import sys
import numpy as np
from PIL import Image
full_p, empty_p, out = sys.argv[1:4]
K = int(os.environ.get('THEME_SCALE', '2')) // 2
F = Image.open(full_p).convert('RGB')
E = Image.open(empty_p).convert('RGB')
def panel_box(im):
    a = np.asarray(im).astype(int); lit = a.max(axis=2) > 40
    ys, xs = np.nonzero(lit); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
fb, eb = panel_box(F), panel_box(E)
pw, ph = fb[2] - fb[0], fb[3] - fb[1]
full = np.asarray(F.crop(fb)).astype(int)
empty = np.asarray(E.crop(eb).resize((pw, ph), Image.LANCZOS)).astype(int)
if K > 1:
    # the fine empty sign's panel came out a darker red than the fine full one's (79 against 91), which would show
    # as a step round each filled letter: its red is brought to the full sign's, by the two panels' median reds
    def panel_red(p):
        m = (p[..., 0] > 50) & (p[..., 0] < 130) & (p[..., 1] < 25) & (p[..., 2] < 25)
        return float(np.median(p[..., 0][m]))
    empty[..., 0] = np.clip(np.rint(empty[..., 0] * panel_red(full) / panel_red(empty)), 0, 255)
r, g, b = full[..., 0], full[..., 1], full[..., 2]
amber = (r > 170) & (g > 80) & (b < 110) & (g < r)
foam = (r > 200) & (g > 200) & (b > 170)
fill = amber | foam
edge = 24 if K == 1 else round(24 * pw / 1888)
wide = 40 if K == 1 else round(40 * pw / 1888)
fill[:edge, :] = False; fill[-edge:, :] = False; fill[:, :edge] = False; fill[:, -edge:] = False
ry0 = np.nonzero(fill.any(axis=1))[0]
band = fill[int(ry0.min() + 0.45 * (ry0.max() - ry0.min())):int(ry0.min() + 0.9 * (ry0.max() - ry0.min()))]
bc = band.any(axis=0)
runs = []; start = None
for x, on in enumerate(list(bc) + [False]):
    if on and start is None: start = x
    if not on and start is not None:
        if x - start > wide: runs.append((start, x))
        start = None
while len(runs) > 8:
    i = min(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][1])
    runs[i:i + 2] = [(runs[i][0], runs[i + 1][1])]
assert len(runs) == 8, runs
mids = [(a + b) / 2 for a, b in runs]
edges = [0] + [int((mids[i] + mids[i + 1]) / 2) for i in range(len(mids) - 1)] + [pw]
if K > 1:
    # the fine sign's foam hangs further over a letter's side than the halfway line between two letters allows (the
    # C's was cut): the line between two letters is the column with the least drink and foam between their middles,
    # the middle one of those that tie
    cols = fill.sum(axis=0)
    for i in range(len(mids) - 1):
        a_, b_ = int(mids[i]), int(mids[i + 1]); least = np.nonzero(cols[a_:b_] == cols[a_:b_].min())[0]
        edges[i + 1] = a_ + int(least[len(least) // 2])
runs = [(edges[i], edges[i + 1]) for i in range(len(mids))]
ry = np.nonzero(fill.any(axis=1))[0]; top, bot = ry.min(), ry.max()
HEAD = np.array([255, 244, 214]); HEAD_H = max(4, ph // 60)
bw, bh = 832, 320
k = min(bw / pw, bh / ph); nw, nh = round(pw * k), round(ph * k)
bw, bh, nw, nh = bw * K, bh * K, nw * K, nh * K
yy = np.arange(ph)[:, None]
for stage in range(1, 15):
    f = (stage - 1) / 13 * len(runs)
    o = empty.copy()
    for i, (x0, x1) in enumerate(runs):
        frac = max(0.0, min(1.0, f - i))
        if frac >= 1.0:
            o[:, x0:x1] = full[:, x0:x1]; continue
        if frac <= 0.0: continue
        level = bot - frac * (bot - top)
        wet = np.broadcast_to(yy >= level, (ph, x1 - x0))
        s = o[:, x0:x1]; s[wet] = full[:, x0:x1][wet]
        head = wet & np.broadcast_to(yy < level + HEAD_H, (ph, x1 - x0)) & amber[:, x0:x1]
        s[head] = HEAD
        o[:, x0:x1] = s
    pic = Image.fromarray(o.astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
    piece = Image.new('RGBA', (bw, bh), (0, 0, 0, 255))
    piece.paste(pic, ((bw - nw) // 2, (bh - nh) // 2))
    piece.save(f'{out}/fill-{stage:02d}.png')
print('panel', fb, eb, 'letters', runs, 'piece', nw, nh)
