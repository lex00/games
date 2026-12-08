#!/usr/bin/env python3
"""sports-bonus: the bonus round's scene after the ballpark. pieces/sports/bonus_sky.png (the sky and its clouds),
pieces/sports/bonus_front.png (the outfield fence, the grass and the ballpark's bar as the round's counter, clear
above the fence) and art/obj/counter-4e-sports.png (the counter top drawn over the bandit as he rises).

The owner on 2026-12-07: "for the sports bar it is outside, we would be in front of one of the bars, maybe it
doesnt even need the stairs or the keg on the left. just the bar close up and grass, not sure about the blue sky
and blimp in back, maybe"; then chose the blue sky with the blimp high up and a low dark outfield fence behind
the bar, and of the trial: "sports bonus bar approved".

Drawn by rule from the ballpark's own pieces with no model call: the sky's rows drawn out to reach the fence and
the clouds laid on them; a dark green fence of boards with a yellow cap (game rows 124 to 190, ending above the
bandit's head, who is black); the mown turf from there down; and the ballpark's bar: its red planks as the top,
its beam as the front edge, and under it the frame's posts and rail before dark red boards. art.txt lays the sky,
then the airship (the ballpark's own piece, drifting left), then the front, over the saloon's bonus room while the
model's counter `shown` is 1.

The counter has the outline of the saloon's: the numbers TOP, BEHIND, LIP, FRONT and FLOOR below, measured on the
saloon's bonus room as `gp theme look coverage --rooms` paints it (room-screen_bonus.png). No picture of that room
is read. If the saloon's bonus room changes its shape, measure again and change the numbers.

The counter's top repeats every 48 game pixels, since the board draws the mask at six places 48 apart (x 58 to
298) and one picture has to match the top at each; the script says how far off it is.

Run by gp as an element record's script step: reads GP_ELEMENT_IN, writes GP_ELEMENT_OUT. By hand, IN and OUT.
"""
import os
import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
IN = os.environ.get("GP_ELEMENT_IN") or os.environ["IN"]
OUT = os.environ.get("GP_ELEMENT_OUT") or os.environ["OUT"]
K = 8
W, H = 512 * K, 480 * K
CX = 248  # the counter's centre: the room is laid about x 248, not 256


def piece(name):
    return Image.open(os.path.join(IN, name)).convert("RGBA")


def full(name, how=Image.BICUBIC):
    im = piece(name)
    return im if im.size == (W, H) else im.resize((W, H), how)


def rows(im, y0, y1, x0=0, x1=512):
    """Game rows y0 to y1 and columns x0 to x1 of a full-screen picture, as an array."""
    return np.asarray(im.crop((int(x0 * K), int(y0 * K), int(x1 * K), int(y1 * K)))).copy()


def stretch(a, w, h, how=Image.LANCZOS):
    """An array brought to w by h game pixels."""
    return np.asarray(Image.fromarray(a).resize((int(w * K), int(h * K)), how)).copy()


def tile_x(a, w, period=None, fade=4, shift=0):
    """a repeated sideways to w game pixels; with a period (game pixels) its first `period` columns repeat,
    their seam cross-faded over `fade` game pixels so the join does not show."""
    a = a.astype(np.float32)
    if period:
        p, f = int(period * K), int(fade * K)
        seg = a[:, :p].copy()
        if f:
            t = np.linspace(0, 1, f, dtype=np.float32)[None, :, None]
            # the first f columns glide in from what follows the period, so the next copy carries on from this one
            seg[:, :f] = t * a[:, :f] + (1 - t) * a[:, p:p + f]
        a = seg
    n = int(w * K) // a.shape[1] + 2
    out = np.tile(a, (1, n, 1))
    s = int(shift * K) % a.shape[1]
    return np.clip(out[:, s:s + int(w * K)], 0, 255).astype(np.uint8)


def poly(points):
    """A mask of the polygon through the game-pixel points."""
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([(x * K, y * K) for x, y in points], fill=255)
    return np.asarray(im) > 127


def mirror(points):
    return [(2 * CX - x, y) for x, y in points]


# ---- the saloon's bonus room, measured on `gp theme look coverage --rooms` (room-screen_bonus.png) -----------
TOP = [(47, 224), (449, 224), (480, 256), (16, 256)]            # the counter's top
BEHIND = [(95, 208), (401, 208), (408, 224), (88, 224)]         # the strip of floor behind it
LIP = (16, 256, 480, 266)                                       # the top's front edge
FRONT = (21, 266, 475, 352)                                     # the counter's front
FLOOR = [(23, 352), (473, 352), (488.4, 382.75), (439.75, 480), (56.25, 480), (7.6, 382.75)]


def box(b):
    m = np.zeros((H, W), bool)
    m[int(b[1] * K):int(b[3] * K), int(b[0] * K):int(b[2] * K)] = True
    return m


def lay(canvas, src, mask):
    """src (a full-screen RGBA array) onto canvas where mask holds, opaque."""
    canvas[mask] = src[mask]
    canvas[mask, 3] = 255


def at(arr, x, y):
    """A small array placed at game x, y on an empty full-screen array."""
    out = np.zeros((H, W, 4), np.uint8)
    h, w = arr.shape[:2]
    x0, y0 = int(x * K), int(y * K)
    out[y0:y0 + h, x0:x0 + w] = arr[:H - y0, :W - x0]
    return out


def shade(arr, f, add=0):
    a = arr.astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * f + add, 0, 255)
    return a.astype(np.uint8)


def counter(canvas, top, lip, front):
    """The counter in the saloon's outline: top (32 rows, full width), lip (10 rows), front (86 rows)."""
    lay(canvas, at(top, 0, 224), poly(TOP))
    lay(canvas, at(lip, 0, LIP[1]), box(LIP))
    lay(canvas, at(front, 0, FRONT[1]), box(FRONT))
    # a dark line where the top meets the floor behind and along its slanted ends, as the saloon's has
    edge = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(edge)
    pts = [(x * K, y * K) for x, y in TOP]
    d.line([pts[3], pts[0], pts[1], pts[2]], fill=255, width=K)
    m = (np.asarray(edge) > 127) & ~box(LIP) & ~box(FRONT)
    canvas[m, :3] = (canvas[m, :3].astype(np.float32) * 0.35).astype(np.uint8)
    canvas[m, 3] = 255


def mask_4e(canvas):
    """The picture drawn over the rising bandit: the counter top at game x 58 to 90 (it repeats every 48)."""
    return Image.fromarray(canvas[224 * K:256 * K, 58 * K:90 * K].copy())


def check_period(canvas, name):
    a = canvas[224 * K:256 * K].astype(int)
    worst = max(np.abs(a[:, (58 + 48 * i) * K:(90 + 48 * i) * K] - a[:, 58 * K:90 * K]).max() for i in range(6))
    print(f"  {name}: the top at the six places the mask is drawn differs from the mask by at most {worst} a channel")


def fence(y0, y1):
    """A dark green outfield fence, drawn by rule: boards 24 wide, a yellow cap, a shadow at its foot."""
    h, w = int((y1 - y0) * K), W
    rng = np.random.default_rng(7)
    a = np.zeros((h, w, 4), np.float32)
    a[..., :3] = (26, 86, 58)
    grain = rng.normal(0, 1, (h // (24 * K) + 2, w // 2 + 1)).astype(np.float32)      # streaks down the boards
    grain = np.asarray(Image.fromarray(grain).resize((w, h), Image.BILINEAR))
    a[..., :3] += grain[..., None] * 9
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a[..., :3] *= 1.08 - 0.22 * yy                               # darker towards the grass
    xs = np.arange(w)
    seam = (xs // K) % 24
    a[:, seam == 0, :3] *= 0.62
    a[:, seam == 1, :3] *= 1.12
    for bx in range(0, 512, 24):                                 # each board a shade of its own
        a[:, bx * K:(bx + 24) * K, :3] *= 1 + ((bx * 37) % 11 - 5) * 0.008
    cap = 3 * K
    a[:cap, :, :3] = (232, 190, 44)
    a[cap - K // 2:cap, :, :3] = (150, 112, 20)
    a[:K // 2, :, :3] = (250, 224, 120)
    a[h - 2 * K:, :, :3] *= 0.7
    a[..., 3] = 255
    return np.clip(a, 0, 255).astype(np.uint8)


def sports():
    FENCE_Y0, FENCE_Y1 = 124, 190
    # the sky behind everything: the ballpark's sky, its rows drawn out to reach the fence, and its clouds
    sky = Image.open(os.path.join(IN, "sky_plain.png")).convert("RGBA").resize((W, (FENCE_Y1 + 2) * K), Image.BILINEAR)
    clouds = piece("clouds.png").crop((0, 0, W, 96 * K))
    sky.alpha_composite(clouds, (0, 14 * K))
    out = np.zeros((H, W, 4), np.uint8)
    turf = np.asarray(full("turf.png"))
    lay(out, turf, box((0, FENCE_Y1, 512, 480)))
    lay(out, at(fence(FENCE_Y0, FENCE_Y1), 0, FENCE_Y0), box((0, FENCE_Y0, 512, FENCE_Y1)))

    bar = piece("bar_all.png")
    x0 = 184
    surface = tile_x(stretch(rows(bar, 400, 417, x0, x0 + 56), 56, 32), 512, period=48, fade=3, shift=-10)
    beam = stretch(rows(bar, 417, 425, x0, x0 + 56), 56, 10)
    lip = tile_x(beam, 512, period=48, fade=3, shift=-10)
    shadow = stretch(rows(bar, 425, 428, x0, x0 + 48), 48, 6)
    board = stretch(rows(bar, 428, 432, x0, x0 + 96), 96, 8)
    rail = stretch(rows(bar, 432, 436, x0, x0 + 96), 96, 8)
    back = np.concatenate([tile_x(shadow, 512)] + [tile_x(board, 512, shift=37 * i) for i in range(10)])
    back = back[:86 * K]
    assert back.shape[0] == 86 * K, back.shape
    back[6 * K:, :, :3] = (back[6 * K:, :, :3] * np.linspace(1.0, 0.55, 80 * K, dtype=np.float32)[:, None, None]).astype(np.uint8)
    back[50 * K:58 * K] = tile_x(rail, 512)                      # the frame's lower rail
    post = np.rot90(stretch(rows(bar, 417, 425, x0 + 4, x0 + 52), 48, 8))          # the beam's wood, stood on end
    post = np.tile(post, (86 * K // post.shape[0] + 1, 1, 1))[:80 * K]
    for px in [FRONT[0]] + list(range(21 + 64, 440, 64)) + [FRONT[2] - 8]:           # a post every 64, one at each end
        back[:80 * K, px * K:(px + 8) * K] = post
        back[:80 * K, (px + 8) * K:(px + 10) * K, :3] = (back[:80 * K, (px + 8) * K:(px + 10) * K, :3] * 0.5).astype(np.uint8)
    back[80 * K:, :, :3] = (back[80 * K:, :, :3] * 0.5).astype(np.uint8)             # its shadow on the grass
    counter(out, surface, lip, back)
    return sky, out


if __name__ == "__main__":
    sky, front = sports()
    check_period(front, "sports")
    sky.save(os.path.join(OUT, "bonus_sky.png"))
    Image.fromarray(front).save(os.path.join(OUT, "bonus_front.png"))
    mask_4e(front).save(os.path.join(OUT, "counter-4e-sports.png"))
