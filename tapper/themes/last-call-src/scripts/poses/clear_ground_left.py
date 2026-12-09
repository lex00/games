"""Clear ground colour a pose's paste left inside a figure, in fitted pictures of the theme.

A pose made on a green ground can keep a patch of that green where the figure encloses the ground (the loop of
redpin's safety pin). The paste clears it in some rounds and keeps it in others. This takes the kept green out:
every pixel that is plainly the ground's green becomes see-through, and a pixel beside one, tinted by it, loses
its green cast and part of its cover. Nothing else in the picture changes. Run it again and it changes nothing.

    python3 clear_ground_left.py THEME_FOLDER PICTURE...     (PICTURE is a path under THEME_FOLDER)

Only for a figure with no green of his own. Used 2026-12-08 on redpin, bank 1:
    art/sprite-customer-88-bank1.png art/sprite-customer-8a-bank1.png art/sprite-customer-8e-bank1.png
"""
import os
import sys

import numpy as np
from PIL import Image


def clear(path):
    im = Image.open(path).convert('RGBA')
    a = np.array(im).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    ground = (al > 0) & (g > 140) & (g > r + 50) & (g > b + 60)
    n = int(ground.sum())
    if n == 0:
        return 0
    near = np.zeros_like(ground)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            near |= np.roll(np.roll(ground, dy, 0), dx, 1)
    tinted = near & ~ground & (al > 0) & (g > r + 12) & (g > b + 12)
    a[..., 3][ground] = 0
    cap = np.maximum(r, b)
    a[..., 1][tinted] = cap[tinted]
    a[..., 3][tinted] = al[tinted] * 2 // 3
    Image.fromarray(a.astype('uint8'), 'RGBA').save(path)
    return n


if __name__ == '__main__':
    theme = sys.argv[1]
    for p in sys.argv[2:]:
        print(p, clear(os.path.join(theme, p)), 'pixels of ground cleared')
