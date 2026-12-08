"""The two figures of the credits scene as files the scene's `cycle` lines draw.

Usage: python3 credits_figures.py WAVE.png THEME_DIR [DRIVE-1.png DRIVE-2.png]

The bartender, on one canvas of 800 by 512 (200 by 128 game pixels at his close-up's
own size; the close-up's 512 by 512 box starts at its column 144):
  scenes/tender-wave.png   WAVE.png (gp theme generate --picture credits-wave, 1248 by 832
                           on magenta), keyed, scaled and placed so his head has the size
                           and place it has in art/close/bartender-A06.png. It is in place
                           of A06, whose waving hand ends at its picture's edge with the
                           fingers cut (the pose's approved candidate ends there too).
  scenes/tender-drive-1.png, -2.png   the driving pictures, see below. The theme's close-ups
                           A04 and A05 are not used: they are his can-opening poses.

The space dancer's two frames are written by credits_dancer.py, from her approved
candidates, not here.
"""
import sys
import numpy as np
from PIL import Image

wave, theme = sys.argv[1], sys.argv[2]
SCALE, HEAD_AT = 0.63, (8, -31)      # measured: his head is 413 wide in WAVE and 260 in A06

a = np.asarray(Image.open(wave).convert("RGB")).astype(np.int32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
m = (r - g > 60) & (b - g > 60) & (np.abs(r - b) < 70)
for _ in range(2):
    m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
out = np.zeros(a.shape[:2] + (4,), np.uint8)
out[..., :3] = a
out[..., 3] = np.where(m, 0, 255)
out[m] = 0
im = Image.fromarray(out)
im = im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS)
canvas = Image.new("RGBA", (800, 512), (0, 0, 0, 0))
canvas.alpha_composite(im, (HEAD_AT[0], 0), (0, -HEAD_AT[1]))
canvas.save(f"{theme}/scenes/tender-wave.png")
print("tender-wave.png", canvas.getbbox())
# The driving pictures (gp theme generate --picture credits-drive-1 and -2, made from the
# wave picture as their reference): both hands on the wheel, looking at us, and the same
# with a glance at the passenger. Each is scaled and placed by the whites of his eyes, so
# they are as wide, and at the same place, as in the wave picture: his head does not jump.
def keyed(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r - g > 60) & (b - g > 60) & (np.abs(r - b) < 70)
    for _ in range(2):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    out = np.zeros(a.shape[:2] + (4,), np.uint8)
    out[..., :3] = a
    out[..., 3] = np.where(m, 0, 255)
    out[m] = 0
    return Image.fromarray(out)

def eyes(im):
    """The whites of his eyes: their left end, right end and top row (white, solid, in the top 38 rows of 100)."""
    c = np.asarray(im).astype(np.int32)
    w = (c[..., 3] > 200) & (c[..., :3].min(2) > 215)
    w[int(c.shape[0] * 0.38):] = False
    rows = np.nonzero(w.sum(1) >= 6)[0]
    cols = np.nonzero(w[rows.min():rows.max() + 1].sum(0) >= 3)[0]
    return float(cols.min()), float(cols.max() + 1), float(rows.min())

def bow_and_top(im):
    """The middle column of his red bow tie and the top row of his hair."""
    c = np.asarray(im).astype(np.int32)
    solid = c[..., 3] > 200
    cols = np.nonzero(solid.any(0))[0]
    x0, x1 = cols.min(), cols.max()
    red = solid & (c[..., 0] > 150) & (c[..., 1] < 80) & (c[..., 2] < 80)
    xx = np.arange(c.shape[1])[None, :]
    red &= (xx > x0 + (x1 - x0) * 0.25) & (xx < x0 + (x1 - x0) * 0.75)
    xs = np.nonzero(red.any(0))[0]
    top = np.nonzero(solid.sum(1) >= 20)[0].min()
    return (xs.min() + xs.max() + 1) / 2.0, float(top)

# The first is placed by his eyes. In the second his head is turned, so his eyes are no
# measure: it has the first one's scale (both came from the same reference at one size)
# and is placed by his bow tie's middle column and the top of his hair, as in the first.
wave_im = keyed(wave)
wx0, wx1, wy0 = eyes(wave_im)
first = None
for n, path in enumerate(sys.argv[3:], 1):
    im = keyed(path)
    if first is None:
        x0, x1, y0 = eyes(im)
        sc = SCALE * (wx1 - wx0) / (x1 - x0)
        ox = round(HEAD_AT[0] + (wx0 + wx1) / 2 * SCALE - (x0 + x1) / 2 * sc)
        oy = round(HEAD_AT[1] + wy0 * SCALE - y0 * sc)
    else:
        sc = first[0]
        bx, ty = bow_and_top(im)
        ox, oy = round(first[1] - bx * sc), round(first[2] - ty * sc)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    canvas = Image.new("RGBA", (800, 512), (0, 0, 0, 0))
    canvas.alpha_composite(im, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    canvas.save(f"{theme}/scenes/tender-drive-{n}.png")
    if first is None:
        bx, ty = bow_and_top(canvas)
        first = (sc, bx, ty)
    print(f"tender-drive-{n}.png scale {sc:.3f} at {ox},{oy}", canvas.getbbox())
