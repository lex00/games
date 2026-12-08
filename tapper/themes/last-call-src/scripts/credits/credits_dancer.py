"""The space dancer's two frames of the credits scene, from her approved candidates.

Usage: python3 credits_dancer.py POSES_DIR THEME_DIR [SEATED.png]

POSES_DIR is the run's poses folder (POSES_DIR/CELL/SHA.png) or a folder of SHA.png, as the
source's pose-run/kept; the candidates are GD10 and GD11's approved ones, 720 by 1440 on a
green ground. Her place is read from the fitted pictures in the folder CREDITS_PLACE names
(THEME_DIR/art without it). The theme's fitted pictures of her are not used for the
pixels: the fit's paste cleared patches of her own skin, and at four times her size the
sky showed through them. They are read only for her place: each candidate is scaled so
its figure's box lands on the box of the fitted figure (art/sprite-dancer-fc/fd or
fe/ff, bank 3), so she keeps the size and place the scene gave her.

Writes scenes/space-1.png (GD10) and scenes/space-2.png (GD11), 704 by 768: her top
32 by 44 game pixels at 16 picture pixels each, so she ends below the waist, behind
the dashboard, with clear canvas around (PADL, PADR, PADT game pixels) for the seated arm and head.

With SEATED.png (gp theme generate --picture credits-dancer-1: her upper half on green,
made for the credits alone, her arm at the picture's left resting level as on a car
door) space-1.png is that picture and not GD10's dance pose, whose raised elbow does not
read as an arm on a door. The picture draws her head smaller against her body than GD11 does, so her
head is made larger about the neck (HEAD): at 1.093 her face is a little narrower and
her collar a little wider than in space-2.png (the picture draws the collar wider
around the face), which is the least change between the two frames. Then
then she is placed by her face, so her head does not jump
between the two frames: the distance from the face's left end to the middle of her
lips is what it is in space-2.png (the right end is not used: her raised hand is
beside it there), her lips' middle column is the same, and the collar's top is the
same row. The collar itself is drawn a little narrower around the face in the seated
picture, so it is not the measure. SEAT_DX, SEAT_DY then move it whole, in picture pixels. Only green is cleared (green well over both red and blue), the ground
and the green shut in by her arm alike; a pixel that is partly green at her edge keeps
its part and has the green taken out of its colour. No pink, purple, grey or blue
pixel is changed.
"""
import os
import sys
import numpy as np
from PIL import Image

poses, theme = sys.argv[1], sys.argv[2]
place = os.environ.get("CREDITS_PLACE", f"{theme}/art")
CAND = {"GD10": ("9d156ec9a45d896248d6745555903fe3a392d6bc0afd80c0c971aaf76a5bfee7", "fc", "fd"),
        "GD11": ("c312d39e8cc8d3a4082bb64db6f67f67fec773799a8d961fc9a27460b21b7fe3", "fe", "ff")}
PADL, PADR, PADT = 8, 4, 4   # game pixels of clear canvas left of, right of and above her 32 by 44
BODY, HEAD = 0.59, 1.093
NECK_V = 0.55                # her neck's rows are made this much shorter: the picture draws it longer than GD11 does   # the seated picture: its scale, and how much larger her head is made (see below)
NECK = (472, 557, 569)       # in the seated picture: the chin's row, the neck's foot row, the neck's middle column
SEAT_DX, SEAT_DY = 0, -12      # the seated picture's last move, in picture pixels (16 to a game pixel)
PX = 16                      # picture pixels to a game pixel in the files written
LO, HI = 25.0, 90.0          # how much greener than red and blue: none of the ground, all of it

def keyed(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    over = g - np.maximum(r, b)
    alpha = 1.0 - np.clip((over - LO) / (HI - LO), 0.0, 1.0)
    # one pixel in from the ground, so no rim of the ground's colour is left
    full = alpha <= 0.0
    near = full | np.roll(full, 1, 0) | np.roll(full, -1, 0) | np.roll(full, 1, 1) | np.roll(full, -1, 1)
    alpha = np.where(near & (over > 0), np.minimum(alpha, 0.0), alpha)
    g2 = np.where(over > 0, np.maximum(r, b), g)      # the green taken out of a part-green pixel
    out = np.dstack([r, g2, b, alpha * 255.0])
    out[alpha <= 0] = 0
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), "RGBA")

def scaled(fig, sx, sy):
    pre = np.asarray(fig).astype(np.float64)
    pre[..., :3] *= pre[..., 3:4] / 255.0
    W, H = round(fig.width * sx), round(fig.height * sy)
    chans = [Image.fromarray(pre[..., c].astype(np.float32), "F").resize((W, H), Image.LANCZOS) for c in range(4)]
    q = np.dstack([np.asarray(c) for c in chans])
    al = np.clip(q[..., 3:4], 0, 255)
    rgb = np.where(al > 0.5, q[..., :3] / np.maximum(al, 0.5) * 255.0, 0)
    # a partly clear pixel at her edge can come out of the scaling greener than red and blue: not here
    edge = al[..., 0] < 254.5
    rgb[..., 1] = np.where(edge, np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2])), rgb[..., 1])
    return Image.fromarray(np.clip(np.rint(np.dstack([rgb, al])), 0, 255).astype(np.uint8), "RGBA")

def collar(im):
    """The grey collar's left end, right end and top: solid grey pixels in the top 45 rows of 100."""
    c = np.asarray(im).astype(np.float64)
    mx, mn = c[..., :3].max(2), c[..., :3].min(2)
    m = (c[..., 3] > 200) & (mx - mn < 40) & (mx > 110)
    m[int(c.shape[0] * 0.45):] = False
    ys, xs = np.nonzero(m)
    wide = np.nonzero(m.sum(1) >= 12)[0]             # a row of the collar, not a light spot on an antenna
    return xs.min(), xs.max() + 1, wide.min()

def face(im):
    """The face's left end and the middle column of her lips, in the top half of the picture."""
    c = np.asarray(im).astype(np.float64)
    r, g, b, a = c[..., 0], c[..., 1], c[..., 2], c[..., 3]
    x0, x1, top = collar(im)
    cols = np.arange(c.shape[1])[None, :]
    rowsn = np.arange(c.shape[0])[:, None]
    # the lips: red in the middle two fifths of the collar's width (the cheeks' red marks are at its sides)
    lips = (a > 200) & (r > 110) & (r - g > 80) & (r - b > 70) & (rowsn < c.shape[0] * 0.5) & (cols > x0 + (x1 - x0) * 0.3) & (cols < x0 + (x1 - x0) * 0.7)
    ys, xs = np.nonzero(lips)
    mid = (xs.min() + xs.max() + 1) / 2.0
    skin = (a > 200) & (r - g > 50) & (b - g > 40) & (b > 90)
    rows = skin[top + (ys.min() - top) // 2:ys.max()]    # the cheeks' rows, from mid face to the lips' bottom
    left = min(np.nonzero(row)[0].min() for row in rows if row.any())
    return float(left), float(mid)

for i, (name, (sha, top, low)) in enumerate(CAND.items(), 1):
    path = f"{poses}/{name}/{sha}.png"
    fig = keyed(path if os.path.exists(path) else f"{poses}/{sha}.png")
    fit = Image.new("RGBA", (256, 512), (0, 0, 0, 0))
    fit.alpha_composite(Image.open(f"{place}/sprite-dancer-{top}-bank3.png").convert("RGBA"), (0, 0))
    fit.alpha_composite(Image.open(f"{place}/sprite-dancer-{low}-bank3.png").convert("RGBA"), (0, 256))
    fa = np.asarray(fit)
    solid = (fa[..., 3] > 128) & ~((fa[..., 1].astype(int) - fa[..., 0] > 60) & (fa[..., 1].astype(int) - fa[..., 2] > 60))
    ys, xs = np.nonzero(solid)
    fx0, fx1, fy0, fy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    ca = np.asarray(fig)[..., 3] > 128
    ys, xs = np.nonzero(ca)
    cx0, cx1, cy0, cy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    k = PX / 8.0
    sx, sy = (fx1 - fx0) * k / (cx1 - cx0), (fy1 - fy0) * k / (cy1 - cy0)
    small = scaled(fig, sx, sy)
    canvas = Image.new("RGBA", ((32 + PADL + PADR) * PX, (44 + PADT) * PX), (0, 0, 0, 0))
    ox, oy = round(fx0 * k - cx0 * sx) + PADL * PX, round(fy0 * k - cy0 * sy) + PADT * PX
    canvas.alpha_composite(small, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    canvas.save(f"{theme}/scenes/space-{i}.png")
    c = np.asarray(canvas).astype(int)
    left = (c[..., 3] > 0) & (c[..., 1] - np.maximum(c[..., 0], c[..., 2]) > 8)
    print(f"space-{i}.png from {name}: scale {sx:.3f} by {sy:.3f}, at {ox},{oy}, greenish pixels left {int(left.sum())}")

if len(sys.argv) > 3:
    fig = keyed(sys.argv[3])
    two = Image.open(f"{theme}/scenes/space-2.png")
    tx0, tx1, ty0 = collar(two)
    tl, tm = face(two)
    # Her body first, at BODY: the size at which her shoulders and chest are as large as in space-2.png.
    body = np.asarray(scaled(fig, BODY, BODY)).astype(np.float64)
    body[..., :3] *= body[..., 3:4] / 255.0
    # Then her head made larger about the neck: rows above the chin by HEAD, rows below the
    # neck's foot by 1, the neck's rows passing from one to the other, each row widened about
    # the neck's middle column. No row is cut or joined, so the neck has no seam.
    hb, wb = body.shape[:2]
    ya, yb, xc = NECK[0] * BODY, NECK[1] * BODY, NECK[2] * BODY
    f = lambda y: HEAD + (1 - HEAD) * np.clip((y - ya) / (yb - ya), 0, 1)
    ysrc = np.arange(hb, dtype=np.float64)
    v = f(ysrc) * np.where((ysrc >= ya) & (ysrc < yb), NECK_V, 1.0)   # each source row's height
    rise = np.cumsum(v[::-1])[::-1]           # how far above the bottom row each source row lands
    H2 = int(np.ceil(rise[0])) + 1
    W2 = int(wb * HEAD) + 2
    XC = xc * HEAD
    out = np.zeros((H2, W2, 4))
    Ys = (H2 - rise)                                 # where each source row lands, top to bottom
    for Y in range(H2):
        y = np.interp(Y, Ys, ysrc)
        i = min(int(y), hb - 2); t = y - i
        row = body[i] * (1 - t) + body[i + 1] * t
        xs = xc + (np.arange(W2) - XC) / f(y)
        ok = (xs >= 0) & (xs <= wb - 1)
        for ch in range(4):
            out[Y, :, ch] = np.where(ok, np.interp(xs, np.arange(wb), row[:, ch]), 0)
    al = np.clip(out[..., 3:4], 0, 255)
    rgb = np.where(al > 0.5, out[..., :3] / np.maximum(al, 0.5) * 255.0, 0)
    # Her antennae run out of the picture's top edge and would end straight in the air:
    # each stalk's run of solid pixels on the top row is given a round end, half its width high.
    top = al[0, :, 0] > 128
    x = 0
    while x < W2:
        if top[x]:
            x1 = x
            while x1 < W2 and top[x1]:
                x1 += 1
            if x1 - x > 45:      # not a stalk: the curled antenna's top, which only grazes the edge
                x = x1
                continue
            rad = (x1 - x) / 2.0 + 2
            mid = (x + x1) / 2.0
            yy, xx = np.mgrid[0:int(rad) + 1, max(x - 6, 0):min(x1 + 6, W2)]
            d = np.hypot(xx - mid, yy - rad)
            cap = np.clip(rad - d + 0.5, 0, 1)
            al[0:int(rad) + 1, max(x - 6, 0):min(x1 + 6, W2), 0] *= cap
            x = x1
        else:
            x += 1
    small = Image.fromarray(np.clip(np.rint(np.dstack([rgb, al])), 0, 255).astype(np.uint8), "RGBA")
    cx0, cx1, cy0 = collar(small)
    cl, cm = face(small)
    sc = (cm - cl) / (tm - tl)
    ox, oy = round(tm - cm) + SEAT_DX, round(ty0 - cy0) + SEAT_DY
    canvas = Image.new("RGBA", ((32 + PADL + PADR) * PX, (44 + PADT) * PX), (0, 0, 0, 0))
    canvas.alpha_composite(small, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    canvas.save(f"{theme}/scenes/space-1.png")
    c = np.asarray(canvas).astype(int)
    left = (c[..., 3] > 0) & (c[..., 1] - np.maximum(c[..., 0], c[..., 2]) > 8)
    print(f"space-1.png from {sys.argv[3]}: body {BODY}, head {HEAD} more, her face {sc:.3f} of the other frame's, at {ox},{oy}, face {face(canvas)} against {(tl, tm)}, greenish pixels left {int(left.sum())}, leftmost solid column {int(np.nonzero((c[..., 3] > 128).any(0))[0].min())}")
