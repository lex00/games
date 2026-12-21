"""bar_caps_room_strips.py THEME_AT_2 N ROOMS_DIR OUT: the pixels of each built saloon room that bar_caps_at_scale.py copies.

bar_caps_at_scale.py draws each cap from the room as built: every pixel of a cap is the room's pixel one tile
(32 pixels at scale 1) back along the bar. ROOMS_DIR holds `gp theme look coverage THEME --game tapper --rooms`'s
pictures (the board left, the room right): pictures of the ROM's game, which stay outside every repo. This
writes, for each overlay of THEME_AT_2/pieces/saloon/bar_ends_*.png, OUT/room-NAME.png: the room's half with
only those pixels kept (the bar's own tiles beside each free end, the theme's art) and every other pixel clear,
so the record saloon-bar-ends has what the script reads and nothing of the board. Run it again, with new room
pictures, after the saloon's bar pieces change; it finds each cap as bar_caps_at_scale.py does.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

t2, n, rooms, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
k = n // 2
CAP, TILE = 7, 32
os.makedirs(out, exist_ok=True)
for op in sorted(glob.glob(f'{t2}/pieces/saloon/bar_ends_*.png')):
    name = os.path.basename(op)
    a = np.asarray(Image.open(op).convert('RGBA'))[..., 3] > 0
    h, w = a.shape
    room = Image.open(f'{rooms}/room-screen_{name[9:-4]}.png').convert('RGB')
    room = np.asarray(room.crop((room.width // 2, 0, room.width, room.height)))
    keep = np.zeros((h * k, w * k), bool)
    seen = np.zeros_like(a)
    for y, x in zip(*np.nonzero(a)):
        if seen[y, x]:
            continue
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
        x0, x1, y0, y1 = box[0], box[1], box[2] - 1, box[3] + 2
        sgn = 1 if a[:, x0].sum() > a[:, x1].sum() else -1
        edge = x0 if sgn == 1 else x1
        for d in range(CAP * k):
            x = edge * k + d if sgn == 1 else edge * k + k - 1 - d
            keep[y0 * k:y1 * k, x - sgn * TILE * k] = True
    strips = np.zeros((h * k, w * k, 4), np.uint8)
    strips[keep, :3] = room[keep]
    strips[keep, 3] = 255
    Image.fromarray(strips, 'RGBA').save(f'{out}/room-{name[9:]}', optimize=True)
    print(f'room-{name[9:]}: {int(keep.sum())} pixels kept')
