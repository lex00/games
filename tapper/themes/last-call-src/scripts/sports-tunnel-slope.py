#!/usr/bin/env python3
"""The ballpark's tunnel (pieces/sports/tunnel.png) with the bar's top ending in a straight slope under its dark wall.

gameprinter issue 246: at scale 8 the top bar's red planks end under each tunnel in steps 16 screen pixels wide and
32 tall. They are not the room's: the bars' painting runs on straight to x 382 under the tunnel, and the steps are
the tunnel picture's own. runway/hood.py leaves the bar's end clear in the hood's dark opening (the wedge) by whole
game rows: 2 pixels further right every 4 rows, from 374 at row 112 to 382 at row 126
(`gx < 374 + 2 * ((int(gy) - 110) // 4)`), drawn at the theme's scale, so each step shows 8 times as large.

The owner chose on 2026-12-17: the dark wall repainted as a straight slope by a script, no image call. The slope
is the line through the steps' middles, x = 318 + y / 2 in game pixels (374 at row 112, 381.5 at row 127), tested
at each pixel's middle. Only the wedge between rows 112 and 127 and columns 370 and 382 is touched: a pixel of the
wedge's own dark colour (hood.py's, by its place) left of the line is made clear, so the bar shows there; a clear
pixel right of it is painted that dark colour. Every other pixel stays as it is. Run it again and nothing changes.

    python3 sports-tunnel-slope.py IN.png OUT.png        (the tunnel as the theme has it; OUT may be IN)

As a script step of the record sports-tunnel it reads $GP_ELEMENT_IN/tunnel.png and writes
$GP_ELEMENT_OUT/tunnel.png.
"""
import os
import sys

import numpy as np
from PIL import Image

OX, OY = 366, 44              # hood.py: game pixel of the hood picture's top left
SK = 8                        # the picture's pixels to a game pixel (hood.py's S * K at scale 8)
Y0, Y1 = 112, 127             # the bar's top rows the wedge meets
X0, X1 = 370, 382             # the wedge's left edge; the near post stands from 382


def slope(src, dst):
    im = np.array(Image.open(src).convert('RGBA'))
    h, w = im.shape[:2]
    if (w, h) != (86 * SK, 98 * SK):
        sys.exit(f'{src}: {w} by {h}, not the tunnel at scale 8 (688 by 784)')
    ys, xs = np.mgrid[0:h, 0:w]
    xh = (w - 1) - xs                                  # the picture is hood.py's mirrored left to right
    gx, gy = OX + xh / SK, OY + ys / SK                # hood.py's own game coordinates of each pixel
    d = (gx - X0) / 14.0                               # hood.py's wedge colour at that place
    dark = np.stack([(20 + 26 * d).astype(int), (14 + 16 * d).astype(int), (12 + 10 * d).astype(int),
                     np.full_like(xs, 255)], -1)
    area = (gy >= Y0) & (gy < Y1) & (gx >= X0) & (gx < X1)
    bar = OX + (xh + 0.5) / SK < 318 + (OY + (ys + 0.5) / SK) / 2.0
    is_dark = (im.astype(int) == dark).all(2)
    clear = im[..., 3] == 0
    take = area & bar & is_dark
    paint = area & ~bar & clear
    im[take] = 0
    im[paint] = dark[paint].astype(np.uint8)
    Image.fromarray(im, 'RGBA').save(dst)
    print(f'{int(take.sum())} pixels of the wall cleared for the bar, {int(paint.sum())} painted as the wall')


if __name__ == '__main__':
    if len(sys.argv) == 3:
        slope(sys.argv[1], sys.argv[2])
    else:
        slope(os.path.join(os.environ['GP_ELEMENT_IN'], 'tunnel.png'),
              os.path.join(os.environ['GP_ELEMENT_OUT'], 'tunnel.png'))
