#!/usr/bin/env python3
"""space-bonus: the bonus round's scene after the space port. pieces/space/bonus_back.png (the stars, a planet and
a pale band of nebula), pieces/space/bonus_ship.png (the starship, to drift across), pieces/space/bonus_front.png
(the deck and the port's metal bar as the round's counter, clear everywhere else) and
art/obj/counter-4e-space.png (the counter top drawn over the bandit as he rises).

The owner on 2026-12-07: "space bar, like sports bar just in front of one of them with space behind and maybe the
last call starship flying by"; they chose the starship drifting across behind the bar with stars and a planet. Of
a first trial with a band of hull behind the figures: "space bonus bar does not need the metal strip behind him
it just looks weird"; of the one without it, on 2026-12-08: "space bar bonus approved".

Drawn by rule from the port's own pieces with no model call. The back: the port's far and near stars, a pale band
of nebula low behind the counter (the bandit stands there in black, game x 50 to 362, y 192 to 254, and has to
read against it), and a banded planet with a ring drawn by rule, low on the right. The ship: the port's starship
at twice its size. The front: a deck of the bar's riveted plates, darker and bluer than the bar, and the bar
itself: the blue bar's top (one cell of its glow, drawn out), its frame and orange line as the front edge, four
rows of its plates at twice their size, and a bright line 4 game pixels deep as its back edge. Nothing stands
behind the counter. art.txt lays the back, then the ship (drifting left), then the front, over the saloon's bonus
room while the model's counter `shown` is 3.

The counter has the outline of the saloon's: the numbers TOP, BEHIND, LIP, FRONT and FLOOR below, measured on the
saloon's bonus room as `gp theme look coverage --rooms` paints it (room-screen_bonus.png). No picture of that room
is read. If the saloon's bonus room changes its shape, measure again and change the numbers.

The counter's top repeats every 16 game pixels, and the board draws the mask at six places 48 apart (x 58 to
298), so one picture matches the top at each; the script says how far off it is.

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


def planet(r):
    """A banded planet with a ring, drawn by rule, r game pixels in radius; lit from the upper left."""
    R = r * K
    s = int(R * 2.9)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    cx = cy = s / 2
    dx, dy = (xx - cx) / R, (yy - cy) / R
    rr = np.sqrt(dx * dx + dy * dy)
    inside = rr <= 1
    z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    rng = np.random.default_rng(3)
    lat = dy * 0.96 + dx * 0.28
    bands = np.sin(lat * 11) * 0.5 + np.sin(lat * 23 + 1.3) * 0.25 + np.sin(lat * 5 - 0.4) * 0.35
    wob = np.asarray(Image.fromarray(rng.normal(0, 1, (s // 16 + 1, s // 6 + 1)).astype(np.float32)).resize((s, s), Image.BICUBIC))
    t = np.clip(0.5 + 0.42 * bands + 0.10 * wob, 0, 1)[..., None]
    col = np.array([150, 92, 58], np.float32) * (1 - t) + np.array([236, 190, 132], np.float32) * t
    light = np.clip(0.18 + 0.95 * np.clip(-dx * 0.55 - dy * 0.55 + z * 0.62, 0, 1), 0, 1.15)[..., None]
    col = col * light
    a = np.zeros((s, s, 4), np.float32)
    a[inside, :3] = col[inside]
    a[inside, 3] = 255
    # the ring: an ellipse tilted with the bands, in front below the planet's middle and hidden behind above it
    u = dx * 0.96 + dy * 0.28
    v = (-dx * 0.28 + dy * 0.96) / 0.26
    q = np.sqrt(u * u + v * v)
    ring = ((q > 1.22) & (q < 1.42)) | ((q > 1.12) & (q < 1.18))
    front_ = v > 0
    rcol = np.array([214, 186, 150], np.float32) * (0.75 + 0.25 * np.sin(q * 60))[..., None]
    show = ring & (front_ | ~inside)
    a[show, :3] = rcol[show]
    a[show, 3] = 255
    return np.clip(a, 0, 255).astype(np.uint8)


def space():
    # behind everything: the port's own stars, and a planet low on the right
    back = full("stars_far.png").copy()
    back.alpha_composite(piece("stars_near.png").resize((W, H), Image.NEAREST))
    # a pale band of nebula low behind the counter, where the bandit stands in black (game x 50 to 362, y 192 to 254)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gy = np.exp(-((yy / K - 204) / 26) ** 2)
    gx = 0.75 + 0.25 * np.cos((xx / K - 200) / 150)
    rng = np.random.default_rng(11)
    cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (H // 256 + 2, W // 256 + 2)).astype(np.float32)).resize((W, H), Image.BICUBIC))
    al = np.clip(gy * gx * (0.62 + 0.18 * cloud), 0, 0.8)[..., None]
    bk = np.asarray(back).astype(np.float32)
    bk[..., :3] = bk[..., :3] * (1 - al) + np.array([168, 140, 222], np.float32) * al
    back = Image.fromarray(np.clip(bk, 0, 255).astype(np.uint8))
    pl = Image.fromarray(planet(30))
    back.alpha_composite(pl, (438 * K - pl.width // 2, 150 * K - pl.height // 2))

    # the starship, twice its size in the port, to drift across behind the counter
    ship = piece("ship.png")
    pre = np.asarray(ship).astype(np.float32)
    pre[..., :3] *= pre[..., 3:4] / 255
    big = np.asarray(Image.fromarray(pre.astype(np.uint8)).resize((ship.width * 2, ship.height * 2), Image.LANCZOS)).astype(np.float32)
    al = big[..., 3:4]
    big[..., :3] = np.where(al > 0, big[..., :3] * 255 / np.maximum(al, 1), 0)
    big[..., 3] = np.where(al[..., 0] >= 128, 255, 0)
    big[big[..., 3] == 0] = 0
    ship2 = Image.fromarray(np.clip(big, 0, 255).astype(np.uint8))

    out = np.zeros((H, W, 4), np.uint8)
    bar = piece("bar.png")
    x0 = 60
    plates = stretch(rows(bar, 422, 432, x0, x0 + 256), 512, 20)          # the bar's riveted plates, twice their size
    deck_rows = [tile_x(plates, 512, shift=(i % 2) * 19 + i * 3) for i in range(8)]
    deck = np.concatenate(deck_rows)[:128 * K]
    dk = shade(deck, 0.5).astype(np.float32)
    dk[..., :3] *= (0.86, 0.96, 1.22)                                     # the deck is darker and bluer than the bar's front
    floor = at(np.clip(dk, 0, 255).astype(np.uint8), 0, 352)
    lay(out, floor, poly(FLOOR))
    # the deck's rim: a lit line along its far edge and a dark one down its sides
    rim = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(rim)
    pts = [(x * K, y * K) for x, y in FLOOR]
    d.line([pts[5], pts[0], pts[1], pts[2]], fill=255, width=2 * K)
    d.line([pts[2], pts[3]], fill=120, width=2 * K)
    d.line([pts[4], pts[5]], fill=120, width=2 * K)
    r = np.asarray(rim)
    out[r == 255] = (150, 160, 172, 255)
    out[r == 120] = (70, 76, 86, 255)
    # no wall behind the counter (the owner: "does not need the metal strip behind him it just looks weird"): open
    # space, and only the bar's own back edge, a bright frame line 4 game pixels deep along the top's far side
    edge = stretch(rows(bar, 400.5, 402, x0, x0 + 256), 512, 4)
    lay(out, at(edge, 0, 220), box((49, 220, 447, 224)))
    glow = np.asarray(piece("glow_blue2.png"))                      # the blue bar's top, one cell
    surface = tile_x(stretch(glow, 16, 32), 512, shift=-10)
    lip = tile_x(stretch(rows(bar, 416, 422, x0, x0 + 128), 128, 10), 512)
    prow = stretch(rows(bar, 422, 432, x0, x0 + 256), 512, 20)
    front = np.concatenate([tile_x(prow, 512, shift=(i % 2) * 19) for i in range(4)] +
                           [tile_x(stretch(rows(bar, 430, 432, x0, x0 + 256), 512, 6), 512)])
    assert front.shape[0] == 86 * K, front.shape
    g = np.linspace(0.6, 1.0, 12 * K, dtype=np.float32)[:, None, None]
    front[:12 * K, :, :3] = (front[:12 * K, :, :3] * g).astype(np.uint8)
    counter(out, surface, lip, front)
    return back, ship2, out


if __name__ == "__main__":
    back, ship, front = space()
    check_period(front, "space")
    back.save(os.path.join(OUT, "bonus_back.png"))
    ship.save(os.path.join(OUT, "bonus_ship.png"))
    Image.fromarray(front).save(os.path.join(OUT, "bonus_front.png"))
    mask_4e(front).save(os.path.join(OUT, "counter-4e-space.png"))
