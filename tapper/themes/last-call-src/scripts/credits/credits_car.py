"""The credits scene's car in two layers from one picture (elements/kept, credits-car).

Usage: python3 credits_car.py CAR.png THEME_DIR

CAR.png is the car as it came back: seen from the front, empty, on flat magenta,
2560 by 1440. Writes into THEME_DIR/scenes, both at the picture's own size so the
scene draws them in one box and they register:

  car-back.png   the cabin: the seats, the folded top and the inside of the doors,
                 everything above the foot of the windscreen but the windscreen's frame
  car-front.png  the rest: bonnet, grille, bumper, tyres, mirrors, the steering wheel
                 (clear between its spokes), and the windscreen's frame made low

The frame is made low because the figures are large against the car: as drawn its
top bar would cross the front figures' faces. Its top bar and corners are moved
down D rows whole and the posts under them are shortened to meet it.

The right half of the grille and bumper is the left half turned over (see MC below).
"""
import sys
import numpy as np
from PIL import Image

car, theme = sys.argv[1], sys.argv[2]
rgb = np.asarray(Image.open(car).convert("RGB")).astype(np.float64)
H, W, _ = rgb.shape

# The picture came back with its chrome a darker shade right of the middle column
# than left of it, from the top of the grille's bar down: a straight seam down the
# grille and the bumper. From row M1 down the right half is the left half turned
# over about column MC; rows M0 to M1, in the bonnet's red, pass from one to the other.
MC, M0, M1 = 1279, 900, 930
turned = rgb[:, MC - 1::-1][:, :W - MC]
t = np.clip((np.arange(H) - M0) / (M1 - M0), 0, 1)[:, None, None]
n = turned.shape[1]
rgb[:, MC:MC + n] = rgb[:, MC:MC + n] * (1 - t) + turned * t
rgb = np.rint(rgb).astype(np.int32)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
mx, mn = rgb.max(2), rgb.min(2)
val = mx / 255.0
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0.0)

# The ground: magenta. A pixel of the car is anything else, less a one pixel rim.
ground = (r - g > 70) & (b - g > 70)
def grow(m, n=1):
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
solid = ~grow(ground, 2)

yy, xx = np.mgrid[0:H, 0:W]

# The windscreen's frame: the chrome joined to its top bar, then its dark outline.
X0, X1, Y0, Y1 = 450, 2110, 150, 520       # where the frame can be
CAB0, CAB1 = 540, 2020                     # the cabin's columns, between the posts' feet
region = (xx >= X0) & (xx < X1) & (yy >= Y0) & (yy < Y1)
chrome = solid & region & (sat < 0.30) & (val > 0.40)
# flood from a point on the top bar, inside the region
sub = chrome[Y0:Y1, X0:X1]
cur = np.zeros_like(sub)
cur[168 - Y0:182 - Y0, 1270 - X0:1290 - X0] = sub[168 - Y0:182 - Y0, 1270 - X0:1290 - X0]
while True:
    nxt = cur.copy()
    nxt[1:] |= cur[:-1]; nxt[:-1] |= cur[1:]; nxt[:, 1:] |= cur[:, :-1]; nxt[:, :-1] |= cur[:, 1:]
    nxt &= sub
    if (nxt == cur).all():
        break
    cur = nxt
frame = np.zeros((H, W), bool)
frame[Y0:Y1, X0:X1] = cur
dark = solid & region & (val < 0.42)
for _ in range(7):
    frame = frame | (grow(frame) & dark)
frame = frame | (grow(frame, 2) & region & ~ground & ~solid)   # its rim against the ground
# The top bar's dark underside, column by column. In the middle of the bar a reddish row
# just under the chrome is lighter than `dark`, so the growth above stopped there and the
# black under it was left out: a gap in the bar's lower edge over the bartender's right
# shoulder (columns 1130 to 1470). Down from the bar's top, every pixel that is not the
# ground belongs to the bar until its black band ends (a pixel of val 0.1 or more after a
# black one), as the growth found it where no reddish row is in the way. Only adds.
TOPBAR = (640, 1930)       # the columns of the bar's straight run, between its corners
for x in range(*TOPBAR):
    ys = np.nonzero(frame[Y0:Y0 + 80, x])[0]
    if not len(ys):
        continue
    seen_chrome = seen_black = False     # the black outline over the chrome does not count
    for y in range(Y0 + ys.min(), Y0 + ys.min() + 24):
        if ground[y, x] or (seen_black and val[y, x] >= 0.1):
            break
        seen_chrome |= val[y, x] > 0.7
        seen_black |= seen_chrome and val[y, x] < 0.1
        frame[y, x] = True

# The foot of the windscreen: the top of the frame's bottom bar, column by column.
bar = frame & (yy > 435) & (xx >= CAB0) & (xx < CAB1)
foot = np.full(W, H, np.int32)
cols = bar.any(0)
foot[cols] = bar.argmax(0)[cols]
# smooth single-column gaps
for x in range(CAB0, CAB1):
    if foot[x] == H:
        foot[x] = foot[x - 1]
# Above the bar is the dashboard's top, a red strip under a dark line: the foot is that line.
for x in range(CAB0, CAB1):
    f = foot[x]
    col = val[f - 30:f - 3, x]
    d = np.nonzero(col < 0.3)[0]
    foot[x] = f - 30 + d[0] - 1 if len(d) else f - 18
sm = foot.copy()
for x in range(CAB0 + 8, CAB1 - 8):
    sm[x] = int(np.median(foot[x - 8:x + 9]))
foot = sm
cabin = (xx >= CAB0) & (xx < CAB1) & (yy < foot[None, :])
upper = frame & ~bar & (yy < 500)          # top bar, corners and posts: what is made low

# The steering wheel, kept in front: an ellipse's pixels that are not the seat's cream.
WX, WY, WRX, WRY = 1700, 462, 180, 104
ell = ((xx - WX) / WRX) ** 2 + ((yy - WY) / WRY) ** 2 <= 1.0
red = (r > 120) & (r - g > 50) & (r - b > 50) & (g - b < 25)
grey = (b >= r - 6) & (val > 0.45) & (sat < 0.3)
core = ell & cabin & solid & ~frame & (red | grey)
wheel = core | (grow(core, 3) & ell & cabin & solid & (val < 0.3))
def opened(m, n):
    e = m
    for _ in range(n):
        e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
    return grow(e, n + 1) & m
wheel = opened(wheel, 1)

def rgba(mask):
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = rgb.astype(np.uint8)
    out[..., 3] = np.where(mask, 255, 0)
    out[~mask] = 0
    return out

back = rgba(opened(solid & cabin & ~grow(frame, 2), 5) & (yy >= 240))   # 240: above the folded top is only the old frame's rim
front = rgba(solid & ~cabin & ~upper | wheel)

# The frame made low.
BASE, YB, D = 500, 275, 140
k = (BASE - YB - D) / (BASE - YB)
src = rgba(upper).astype(np.float64)
src[..., :3] *= src[..., 3:4] / 255.0
low = np.zeros_like(src)
for y in range(0, BASE):
    s = y - D if y < YB + D else BASE - (BASE - y) / k
    if s < 0 or s >= BASE - 1:
        continue
    i = int(np.floor(s)); t = s - i
    low[y] = src[i] * (1 - t) + src[i + 1] * t
a = low[..., 3:4]
lowimg = np.zeros((H, W, 4), np.uint8)
lowimg[..., :3] = np.clip(np.where(a > 0, low[..., :3] / np.maximum(a, 1e-6) * 255.0, 0), 0, 255)
lowimg[..., 3] = np.clip(a[..., 0], 0, 255)
lowimg[~opened(lowimg[..., 3] > 100, 2)] = 0
fr = Image.fromarray(front)
fr.alpha_composite(Image.fromarray(lowimg))

def no_specks(img, least=400):
    """Clears every piece of the picture smaller than `least` pixels that touches no other:
    crumbs of the old frame's rim left in the sky beside the windscreen's posts."""
    c = np.asarray(img).copy()
    a = c[..., 3] > 0
    todo = a.copy()
    gone = 0
    while todo.any():
        y, x = np.argwhere(todo)[0]
        cur = np.zeros_like(a); cur[y, x] = True
        y0, y1, x0, x1 = y, y + 1, x, x + 1
        big = False
        while True:
            Y0, Y1, X0, X1 = max(y0 - 1, 0), min(y1 + 1, a.shape[0]), max(x0 - 1, 0), min(x1 + 1, a.shape[1])
            sub = cur[Y0:Y1, X0:X1]; g = sub.copy()
            g[1:] |= sub[:-1]; g[:-1] |= sub[1:]; g[:, 1:] |= sub[:, :-1]; g[:, :-1] |= sub[:, 1:]
            g &= a[Y0:Y1, X0:X1]
            if g.sum() == sub.sum():
                break
            cur[Y0:Y1, X0:X1] = g
            ys, xs = np.nonzero(g)
            y0, y1, x0, x1 = Y0 + ys.min(), Y0 + ys.max() + 1, X0 + xs.min(), X0 + xs.max() + 1
            if g.sum() >= least:
                big = True
                break
        if big:
            # the rest of a large piece is left alone: take its whole box off the list at once
            # only when the box holds nothing else; else row by row from here on
            todo[y0:y1, x0:x1] &= ~cur[y0:y1, x0:x1]
            grow_ = cur
            while True:
                g = grow_.copy()
                for _ in range(40):
                    g[1:] |= g[:-1] & a[1:]; g[:-1] |= g[1:] & a[:-1]; g[:, 1:] |= g[:, :-1] & a[:, 1:]; g[:, :-1] |= g[:, 1:] & a[:, :-1]
                if g.sum() == grow_.sum():
                    break
                grow_ = g
            todo &= ~grow_
        else:
            c[cur] = 0
            gone += int(cur.sum())
            todo &= ~cur
    return Image.fromarray(c), gone

fr, g1 = no_specks(fr)
bk, g2 = no_specks(Image.fromarray(back))
print("specks cleared: front", g1, "back", g2)
# The wheel is its own layer, car-wheel.png, so the bartender's hands (credits_hands.py) can
# be drawn over it and under the rest of the front: the scene draws the wheel, the hands,
# then car-front.png. The wheel is inside the cabin and the rest of the front outside it, so
# the two do not meet but where the lowered frame crosses the wheel, and there the frame is
# in car-front.png, over both, as before. Drawn in that order they make the old front again.
kept = np.asarray(fr)[..., 3] > 0                    # what the speck pass left
wh = rgba(wheel); wh[~kept] = 0
rest = Image.fromarray(rgba(solid & ~cabin & ~upper))
rest.alpha_composite(Image.fromarray(lowimg))
rest = np.asarray(rest).copy(); rest[~kept] = 0
again = Image.fromarray(wh); again.alpha_composite(Image.fromarray(rest))
diff = np.abs(np.asarray(again).astype(int) - np.asarray(fr).astype(int)).max()
assert diff <= 1, f"wheel and front do not make the old front again (off by {diff})"
Image.fromarray(wh).save(f"{theme}/scenes/car-wheel.png")
Image.fromarray(rest).save(f"{theme}/scenes/car-front.png")
bk.save(f"{theme}/scenes/car-back.png")
print("foot rows", foot[CAB0:CAB1].min(), foot[CAB0:CAB1].max(), "frame px", int(frame.sum()), "wheel px", int(wheel.sum()))
