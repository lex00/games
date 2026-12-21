"""bar_caps_at_scale.py THEME_AT_2 THEME N ROOMS_DIR: the saloon bars' round caps (pieces/saloon/bar_ends_*.png) at stage scale N.

runway/bar_caps.py made each overlay at scale 2: at each free end of a bar a cap 7 pixels long with corners of
radius 7, each pixel the room's own one tile (32 pixels) back along the bar, a little darker toward the tip.
This script reads where the caps are from the overlays at 2 (THEME_AT_2, the theme as it was at scale 2), checks
that bar_caps.py's own rule gives exactly those pixels, and draws the same caps with every length times N over
2, from the room as it is built now: ROOMS_DIR holds `gp theme look coverage THEME --game tapper --rooms -o
ROOMS_DIR`'s pictures of THEME at stage N (the board left, the room right; pictures of the ROM's game, kept
outside every repo, and only the room's half is read). It writes THEME/pieces/saloon/bar_ends_SCREEN.png.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

t2, t8, n, rooms = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
k = n // 2
CAP, RADIUS, TILE = 7, 7, 32


def inside(d, cy, cap, radius):
    """bar_caps.py's rule: is the pixel d along the cap, cy from the nearer of the top and the foot, in the cap."""
    return not (cy < radius and (radius - cy) ** 2 + (d + radius - cap + 1) ** 2 > radius ** 2 and d + radius - cap + 1 > 0)


for op in sorted(glob.glob(f'{t2}/pieces/saloon/bar_ends_*.png')):
    name = os.path.basename(op)
    a = np.asarray(Image.open(op).convert('RGBA'))[..., 3] > 0
    h, w = a.shape
    room = Image.open(f'{rooms}/room-screen_{name[9:-4]}.png').convert('RGB')
    room = np.asarray(room.crop((room.width // 2, 0, room.width, room.height)))
    assert room.shape[:2] == (h * k, w * k), room.shape
    out = np.zeros((h * k, w * k, 4), np.uint8)
    seen = np.zeros_like(a)
    caps = 0
    for y, x in zip(*np.nonzero(a)):
        if seen[y, x]:
            continue
        # the cap this pixel is in: its box
        st, box = [(y, x)], [x, x, y, y]
        seen[y, x] = True
        while st:
            yy, xx = st.pop()
            box = [min(box[0], xx), max(box[1], xx), min(box[2], yy), max(box[3], yy)]
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (yy + dy, xx + dx)
                if 0 <= p[0] < h and 0 <= p[1] < w and a[p] and not seen[p]:
                    seen[p] = True
                    st.append(p)
        x0, x1, y0, y1 = box[0], box[1], box[2] - 1, box[3] + 2      # the bar's rows: the cap's first column lacks its two corner pixels
        sgn = 1 if a[:, x0].sum() > a[:, x1].sum() else -1
        edge = x0 if sgn == 1 else x1
        want = np.zeros_like(a)
        for d in range(CAP):
            for yy in range(y0, y1):
                if inside(d, min(yy - y0, y1 - 1 - yy), CAP, RADIUS):
                    want[yy, edge + sgn * d] = True
        got = np.zeros_like(a)
        got[y0:y1, x0:x1 + 1] = a[y0:y1, x0:x1 + 1]
        if (want != got).any():
            sys.exit(f'{name}: the cap at x={edge} rows {y0}-{y1} is not what bar_caps.py draws ({int((want != got).sum())} pixels differ)')
        for d in range(CAP * k):
            x = edge * k + d if sgn == 1 else edge * k + k - 1 - d
            shade = 1.0 - 0.3 * (d + 1) / (CAP * k)
            for yy in range(y0 * k, y1 * k):
                if inside(d, min(yy - y0 * k, y1 * k - 1 - yy), CAP * k, RADIUS * k):
                    out[yy, x, :3] = (room[yy, x - sgn * TILE * k].astype(float) * shade).astype('uint8')
                    out[yy, x, 3] = 255
        caps += 1
    Image.fromarray(out, 'RGBA').save(f'{t8}/pieces/saloon/{name}', optimize=True)
    print(name, caps, 'caps', file=sys.stderr)
