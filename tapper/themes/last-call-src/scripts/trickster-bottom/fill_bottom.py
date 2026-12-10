"""Bring the trickster's body in his head-and-shoulders picture (pose A01) down to the counter top.

    python3 scripts/trickster-bottom/fill_bottom.py THEME [--check]
    (THEME is the theme folder, ../last-call/theme from the source folder)

The board draws A01 (sprite-bonus_object-6a, which A02 shares with the hand 22 beside it) at y 192 with the
counter top at y 224, and the original's body fills the sprite's last row (row 31, columns 2 to 31), so he
stands on the counter. The fit of 2026-12-09 (round 19) cut art/sprite-bonus_object-6a.png flat at pixel row
247 of 256: its last game row is empty, and in every bonus round one row of the room shows between his body
and the counter, green grass in the ballpark's (the owner, 2026-12-09: "examine all bonus rounds for a gap
between trickster and the bar", "i saw in sports round").

Each column whose lowest opaque pixel is at the cut (within the last two game rows, alpha over 128) gets that
pixel carried down to the picture's bottom, so the dark body and its left outline go on to the bottom edge
and nothing above the cut changes. A column that ends higher (the hat brim, the slanted left edge above its
foot) is left alone. Run again after any new fit of A01, after remove_dot.py. It changes nothing when the
body already reaches the bottom. --check writes nothing and exits 1 when a column would change.
"""
import sys
from PIL import Image

theme = sys.argv[1]; check = '--check' in sys.argv
path = f'{theme}/art/sprite-bonus_object-6a.png'
im = Image.open(path).convert('RGBA'); w, h = im.size; px = im.load()
cell = h // 32  # picture pixels a game pixel
changed = 0
for x in range(w):
    low = next((y for y in range(h - 1, -1, -1) if px[x, y][3] > 128), None)
    if low is None or low == h - 1 or low < h - 2 * cell:
        continue
    changed += 1
    if not check:
        for y in range(low + 1, h):
            px[x, y] = px[x, low][:3] + (255,)
print(f'{changed} column(s) of {path} end above its bottom' + ('' if check or not changed else ', carried down'))
if check: sys.exit(1 if changed else 0)
if changed: im.save(path)
