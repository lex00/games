"""Fill the see-through holes inside a guest's fitted pictures.

    python3 runway/fill_holes.py COPY_ROOT BANK [--reach=N] CODE...

The fit keys out the magenta background, and on a purple figure it took the pinkish highlights with it: the
stalk-eyed alien had holes in his face, neck and belly in every pose (the owner, 2026-12-05: 'stalk eye alien has
some holes in his face'). For each picture of the sprite codes given in the bank given (art.txt's
`pic sprite-KIND-CODE@BANK` lines), a clear pixel with the figure within REACH pixels of it to the left, to
the right, above and below takes the colour of the opaque pixels round it, working inwards, and the filled patch is made a little lighter
(--reach=N for a picture with a wider hole: the dancer's face in one frame). A
gap wider than that (between an arm and the body) stays. The picture is rewritten in place; a second run finds
nothing to fill. Run runway/other_banks.py after it, so the recolours follow.
"""
import os
import re
import sys

import numpy as np
from PIL import Image

LIFT = 1.12
REACH = 8


def main():
    root, bank, codes = sys.argv[1], sys.argv[2], sys.argv[3:]
    reach = REACH
    if codes and codes[0].startswith('--reach='):
        reach = int(codes.pop(0).split('=')[1])
    theme = os.path.join(root, 'theme')
    for l in open(os.path.join(theme, 'art.txt')):
        m = re.match(r'pic sprite-[a-z_]+-(\w\w)@(\d) (art/\S+)', l)
        if not m or m.group(1) not in codes or m.group(2) != bank:
            continue
        path = os.path.join(theme, m.group(3))
        im = Image.open(path).convert('RGBA')
        px = np.asarray(im).copy()
        solid = px[..., 3] >= 128
        h, w = solid.shape
        todo = np.zeros((h, w), bool)
        for y in range(h):
            for x in range(w):
                if solid[y, x]:
                    continue
                todo[y, x] = (solid[y, max(0, x - reach):x].any() and solid[y, x + 1:x + 1 + reach].any()
                              and solid[max(0, y - reach):y, x].any() and solid[y + 1:y + 1 + reach, x].any())
        n = int(todo.sum())
        filled = todo.copy()
        for _ in range(64):
            if not todo.any():
                break
            ys, xs = np.where(todo)
            new = []
            for y, x in zip(ys, xs):
                near = [px[y + dy, x + dx, :3].astype(float) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if 0 <= y + dy < h and 0 <= x + dx < w and solid[y + dy, x + dx]]
                # the body's own colour: whites, greys and blacks beside the hole (an eye, an outline) don't spread
                tinted = [c for c in near if c.max() - c.min() > 60]
                near = tinted or near
                if near:
                    new.append((y, x, np.mean(near, 0)))
            if not new:
                break
            for y, x, c in new:
                px[y, x, :3] = c
                px[y, x, 3] = 255
                solid[y, x] = True
                todo[y, x] = False
        if n:
            px[filled, :3] = np.minimum(255, px[filled, :3].astype(float) * LIFT).astype('uint8')
            Image.fromarray(px, 'RGBA').save(path)
        print(f'{m.group(3)}: {n} pixels filled')


if __name__ == '__main__':
    main()
