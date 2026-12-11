#!/usr/bin/env python3
"""The punk bar's bar fronts end two game pixels higher, so the bartender stands on the floor in front of them.

The owner, 2026-12-11: "on punk bar the soles of his feet are just above the bottom of the bar and he appears to be
floating, the bars may need some bottom pixels removed, this needs checked on all levels".

Measured on the longplay's levels (tapper.lp01 to lp13): in every room the bartender's soles are on the last row of
his legs sprite, board rows 161, 257, 353 and 449 for the four bars. The original draws the punk bars' front down to
those same rows (its red kick line, two rows), and the theme followed it: the glossy pink and red kick of
pieces/punk/bar.png fills stage rows 8*(B-1) to 8*B+7 for each bar's bottom row B, the soles' own rows, so his shoes
end on the kick's bottom edge and read as hanging in front of it. The saloon's bar fronts end 2 rows above his soles
and the sports bar's 6, and there he stands.

The fix: each punk bar's kick moved up two board rows (16 stage rows) over the dark strip under the red blocks, and
the two rows it leaves are floor: bar.png's rows there take floor.png's pixels at the same place (the room lays
floor.png at twice its size, pixel for pixel, so the copy meets the floor around it), and the rounded corners the two
bar_ends pieces cut at each bar's bottom corners move up with the kick, their floor pixels taken from the floor at
their new place. Both punk screens (screen_7121, levels 6 and 8; screen_78a1, levels 7 and 9) share these pieces.

Idempotent: a piece whose rows under the kick are already floor is left as it is.

    python3 punk_bar_kick.py THEME_DIR      (the theme's folder, holding theme/pieces/punk)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "theme/pieces/punk/bar.png").exists():
    sys.exit("usage: punk_bar_kick.py THEME_DIR (holding theme/pieces/punk/bar.png)")
PUNK = Path(sys.argv[1]) / "theme/pieces/punk"
SCALE = 8                      # stage pixels to a board pixel
BOTTOMS = (161, 257, 353, 449)  # each bar's last board row (its kick's lower row), the bartender's sole row there
UP = 2 * SCALE                 # how far the kick moves up: two board rows

floor = np.asarray(Image.open(PUNK / "floor.png").convert("RGBA").resize((4096, 3840), Image.NEAREST)).copy()


def is_floor(a, rows):
    return np.abs(a[rows, :, :3].astype(int) - floor[rows, :, :3].astype(int)).sum(2).max() == 0


# The painting of the bars: the kick (each bar's last 16 stage rows) 16 rows up, floor in the rows it leaves.
path = PUNK / "bar.png"
bar = np.asarray(Image.open(path).convert("RGBA")).copy()
changed = False
for b in BOTTOMS:
    end = (b + 1) * SCALE
    low = slice(end - UP, end)
    if is_floor(bar, low):
        continue
    bar[end - 2 * UP:end - UP] = bar[low]
    bar[low] = floor[low]
    changed = True
if changed:
    Image.fromarray(bar).save(path)
    print("wrote", path)
else:
    print("already done:", path)

# The smooth ends of each screen's bars: their bottom corners (floor pixels cut into the kick's ends) go up with it.
for name in ("bar_ends_7121.png", "bar_ends_78a1.png"):
    path = PUNK / name
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    changed = False
    for b in BOTTOMS:
        end = (b + 1) * SCALE
        band = slice(end - UP - SCALE, end)  # the corner's rows: the kick and the row above it
        ys, xs = np.where(a[band, :, 3] > 0)
        ys = ys + band.start
        if len(ys) == 0 or ys.max() < end - UP:
            continue  # nothing in the kick's old rows: done before, or no corner
        old = a[ys, xs].copy()
        was_floor = np.abs(old[:, :3].astype(int) - floor[ys, xs, :3].astype(int)).sum(1) < 10
        a[ys, xs] = 0
        ny = ys - UP
        new = old.copy()
        new[was_floor] = floor[ny[was_floor], xs[was_floor]]
        a[ny, xs] = new
        changed = True
    if changed:
        Image.fromarray(a).save(path)
        print("wrote", path)
    else:
        print("already done:", path)
