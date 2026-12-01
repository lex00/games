"""Cut the cowboy's drinking pair (1f, and 24 beside it) straight from the picture of him with his own mug.

    python3 runway/own_mug.py CANDIDATE TOP OUT_DIR
    (as made: CANDIDATE ../last-call-src/pose-run/kept/<B01's picked>.png, TOP 24, OUT_DIR ../last-call/theme/art)

The owner, 2026-11-30, 'ok on glass yes': each drinker's own picture holds his mug, and the glass
runway/drinkmug.py pastes over a drinker is not laid over him (row glass-handle-hidden-in-the-hand).
The picture is pose B01's, made by `gp theme generate --picture b01-own-mug` with the board's
drinking frame as @orig and X01 as @look, asking for the mug at the board mug's size and place.
`gp theme fit --large --bank 3` cleared the board mug's corner (art.txt's `#+ recolor
sprite-customer-1f box=22,3,31,11`) out of the fitted picture, which took half his glass and
left a hole at his fist, so the pair is cut here instead. TOP 24 drops a game pixel of the hat's
tip so the mug's top reaches the drink's top band (test_held_mug.py).

The picture is cropped to 2:1 from row TOP and brought to 128 by 64 art pixels (two a game pixel),
the board's 64 by 32 pair: the left half is 1f, the right half 24. The model's pink backdrop is
cleared. Where the backdrop shows through the clear mug (pink, but lighter and greyer than the
backdrop) the mug keeps a faint clear tint, so its body reads as glass at the game's size.
"""
import sys

import numpy as np
from PIL import Image

cand, top, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
im = Image.open(cand).convert('RGB')
w, h = im.size
im = im.crop((0, top, w, top + w // 2))
a = np.asarray(im).astype(float)
H, W = a.shape[:2]
bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]), axis=0)
d = np.sqrt(((a - bg) ** 2).sum(-1))
pinkish = (a[..., 0] - a[..., 1] > 60) & (a[..., 2] - a[..., 1] > 40)
xs = np.arange(W)[None, :] * np.ones((H, 1))
mugside = xs > W * 0.33                     # the mug lies right of his nose
back = (d < 45) | (pinkish & ~mugside)
through = pinkish & mugside & ~back         # the backdrop seen through the glass
solid = ~back & ~through


def down(mask):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((128, 64), Image.BOX)).astype(float) / 255


def down_rgb(mask):
    o = np.zeros((64, 128, 3))
    m = down(mask)
    for c in range(3):
        ch = np.asarray(Image.fromarray(np.ascontiguousarray(a[..., c] * mask).astype(np.float32), 'F').resize((128, 64), Image.BOX))
        o[..., c] = np.where(m > 0, ch / np.maximum(m, 1e-6), 0)
    return o, m


rgb, sm = down_rgb(solid)
tm = down(through)
o = np.zeros((64, 128, 4), np.uint8)
fig = sm >= 0.5
o[fig, :3] = np.clip(rgb[fig], 0, 255)
o[fig, 3] = 255
tint = ~fig & ((tm + sm) >= 0.5) & (tm > 0.2)
o[tint] = (214, 230, 246, 72)
pair = Image.fromarray(o, 'RGBA')
for kind in ('customer', 'scene_customer'):
    pair.crop((0, 0, 64, 64)).save(f'{out}/sprite-{kind}-1f-bank3.png')
    pair.crop((64, 0, 128, 64)).save(f'{out}/sprite-{kind}-24-bank3.png')
print('backdrop', bg.round(), 'figure px', int(fig.sum()), 'glass tint px', int(tint.sum()))
