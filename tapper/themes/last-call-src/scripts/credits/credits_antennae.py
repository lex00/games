"""The seated dancer's antennae, whole.

Usage: python3 credits_antennae.py SEATED WHOLE OUT

SEATED is space-1.png as credits_dancer.py makes it from refs/credits-dancer-1.png, the picture the owner
approved for her seat ("dancer 3c approved"), in which the paid picture's top edge cut both antennae off.
WHOLE is the same script's space-1.png from refs/credits-dancer-1b.png, a later paid picture of her with
both antennae whole (the owner, 2026-12-09: "dancers antennae cut off at the top on her resting frame").
OUT is SEATED with each antenna, from the lowest row only her two stalks cross up, taken from WHOLE and moved
sideways so its stalk meets hers on that row. Everything below that row is SEATED's, pixel for pixel.
"""
import sys
import numpy as np
from PIL import Image

seated, whole, out = sys.argv[1:4]
a = np.asarray(Image.open(seated).convert("RGBA")).copy()
b = np.asarray(Image.open(whole).convert("RGBA"))

def collar_top(c):
    """The first row with 12 or more solid grey pixels: the top of the collar's spikes."""
    mx, mn = c[..., :3].max(2).astype(int), c[..., :3].min(2).astype(int)
    grey = (c[..., 3] > 200) & (mx - mn < 40) & (mx > 110)
    return int(np.nonzero(grey.sum(1) >= 12)[0].min())

def stalks(c, row):
    """The runs of solid pixels on a row, as (first, last) columns."""
    cols = np.nonzero(c[row, :, 3] > 128)[0]
    runs, start = [], None
    for i, x in enumerate(cols):
        if start is None:
            start = x
        if i + 1 == len(cols) or cols[i + 1] != x + 1:
            runs.append((int(start), int(x)))
            start = None
    return runs

def cut_row(c):
    """The lowest row above the collar's top that only the two stalks cross."""
    for row in range(collar_top(c), 0, -1):
        if len(stalks(c, row)) == 2:
            return row
    raise SystemExit("no row with two stalks")

ra, rb = cut_row(a), cut_row(b)
sa, sb = stalks(a, ra), stalks(b, rb)
a[:ra + 1] = 0
img = Image.fromarray(a, "RGBA")
half = (sb[0][1] + sb[1][0]) // 2                    # between WHOLE's two stalks
for (a0, a1), (b0, b1), (lo, hi) in zip(sa, sb, ((0, half), (half, b.shape[1]))):
    dx = round((a0 + a1) / 2 - (b0 + b1) / 2)
    part = Image.fromarray(np.ascontiguousarray(b[:rb + 1, lo:hi]), "RGBA")
    img.paste(part, (lo + dx, ra - rb), part)        # a pixel off the picture's edge is dropped
    print(f"antenna from columns {lo} to {hi}: moved {dx} across and {ra - rb} down")
img.save(out)
