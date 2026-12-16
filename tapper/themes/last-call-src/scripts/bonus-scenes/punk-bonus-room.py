#!/usr/bin/env python3
"""punk-bonus-room: pieces/punk/bonus_room.png, the bonus round's room after the punk club, and
art/obj/counter-4e-punk.png, its counter top drawn over the bandit as he rises.

The owner on 2026-12-07, of a trial with the saloon's counter kept: "the punk bar counter should look like the
punk bar which is red, theres no wood in the punk bar", and of this one: "punk bar bonus looks better now".

One whole screen, 512 by 480 game pixels at 8 picture pixels each, drawn by rule from the club's own pieces with
no model call: the steel walls, the lower and darker half of the block wall, the concrete floor (lit behind the
counter, where the bandit stands in black), the sprayed tag 1.6 times its size in the club and cut again from
its sample so it is sharp, a loudspeaker on each side wall with the piece of club
steel its picture carries cleared, and the club's red bar as the round's counter: its top, its front edge, two
rows of its studs at twice their size, and its top bent across the two corner rails.

art.txt lays it over the saloon's bonus room while the model's counter `shown` is 2 (`#+ room_react_when`), so
the counter here has the outline of the saloon's. That outline is the numbers TOP, BEHIND, LIP, FRONT, FLOOR,
BAND_W and band_edge below, measured on the saloon's bonus room as `gp theme look coverage --rooms` paints it
(room-screen_bonus.png). No picture of that room is read. If the saloon's bonus room changes its shape, measure
again and change the numbers.

The counter's top repeats every 48 game pixels between x 58 and x 362, since the board draws the mask at six
places 48 apart (x 58 to 298) and one picture has to match the top at each; the script says how far off it is.

Run by gp as an element record's script step: reads GP_ELEMENT_IN, writes GP_ELEMENT_OUT. By hand, IN and OUT.
"""
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
BAND_W = 18                                                     # the corner rails' width, measured sideways


def band_edge(y):
    """The left corner rail's edge on the floor's side at game row y (the right rail is its mirror)."""
    return 8.25 + (y - 384) / 2


def corner_masks():
    """(band, panel, u): the two corner rails, the panels under them, and for each pixel how far it is across
    the rail from the floor's side, 0 to 1."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    y, x = yy / K, xx / K
    x = np.where(x > CX, 2 * CX - x, x)          # fold the right half onto the left
    e = band_edge(y)
    band = (x <= e) & (x > e - BAND_W) & (y >= 352)
    panel = (x <= e - BAND_W) & (y >= 352)
    u = np.clip((e - x) / BAND_W, 0, 1)
    return band, panel, u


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


# ================================================ punk ==========================================================
def flood(ok, seeds):
    h, w = ok.shape
    seen = np.zeros((h, w), bool)
    q = deque()
    for y, x in seeds:
        if ok[y, x] and not seen[y, x]:
            seen[y, x] = True
            q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and ok[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                q.append((yy, xx))
    return seen


def punk_sign(gw):
    """The sprayed tag gw game pixels wide, cut from its own sample (runway/samples/tag16.png, which holds it
    1855 wide) the way scripts/lost-code/punk-sign.py cuts the club's, so it is sharp at this size."""
    a = np.asarray(Image.open(os.path.join(IN, "tag16.png")).convert("RGB")).astype(int)
    bg = np.median(a[:40, :40].reshape(-1, 3), axis=0)
    d = np.abs(a - bg).sum(axis=2)
    near = d < 70
    h, w = near.shape
    rim = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    solid = ~flood(near, rim) & ~(d < 26)
    ys, xs = np.nonzero(solid)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = np.dstack([a[y0:y1, x0:x1].astype(np.uint8), (solid[y0:y1, x0:x1] * 255).astype(np.uint8)])
    ow = gw * K
    oh = round(arr.shape[0] * ow / arr.shape[1])
    pre = arr.astype(float)
    pre[..., :3] *= pre[..., 3:4] / 255
    f = lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32), "F").resize((ow, oh), Image.BOX))
    al = f(pre[..., 3]) / 255
    o = np.zeros((oh, ow, 4), np.uint8)
    for c in range(3):
        o[..., c] = np.clip(np.where(al > 0, f(pre[..., c]) / np.maximum(al, 1e-6), 0), 0, 255)
    o[..., 3] = np.where(al >= 0.5, 255, 0)
    o[o[..., 3] == 0] = 0
    return o, arr.shape[1]


def speaker(i):
    """A loudspeaker without the piece of wall steel its picture carries (scripts/lost-code/punk-speakers.py
    pastes the club's steel under it at the board's own speaker box): every pixel of that box that is the
    steel's own is cleared, so the wall it hangs on here shows instead."""
    sp = np.asarray(piece(f"speaker{i}.png")).copy()
    steel = np.asarray(Image.open(os.path.join(IN, "steel.png")).convert("RGBA").resize((W, H), Image.BILINEAR))
    bx0, by0, bx1, by1 = ((426, 46, 448, 96), (474, 158, 496, 208))[i]
    px0, py0 = ((420, 32), (468, 144))[i]
    r = np.s_[(by0 - 2 - py0) * K:(by1 + 8 - py0) * K, (bx0 - 2 - px0) * K:(bx1 + 2 - px0) * K]
    wall = steel[(by0 - 2) * K:(by1 + 8) * K, (bx0 - 2) * K:(bx1 + 2) * K]
    sub = sp[r]
    same = (np.abs(sub[..., :3].astype(int) - wall[:sub.shape[0], :sub.shape[1], :3].astype(int)).max(axis=2) <= 1)
    n = int(same.sum())
    sub[same] = 0
    sp[r] = sub
    return sp, n


STRIP = int(os.environ.get("STRIP", "450"))


def punk():
    out = np.zeros((H, W, 4), np.uint8)
    steel = np.asarray(full("steel.png"))
    blocks_full = np.asarray(full("blocks.png"))
    blocks = np.zeros((H, W, 4), np.uint8)
    blocks[:H - 240 * K] = blocks_full[240 * K:]      # the lower, darker half of the wall's painting
    floor = np.asarray(full("floor.png")).copy()
    lay(out, steel, np.ones((H, W), bool))
    lay(out, blocks, box((96, 0, 400, 208)))
    # the strip behind the counter is lit: the bandit stands there in black
    lit = floor.copy()
    lit[..., :3] = np.clip(lit[..., :3].astype(np.float32) * 1.7 + 18, 0, 255).astype(np.uint8)
    behind = poly(BEHIND)
    lay(out, lit, behind)
    lay(out, floor, poly(FLOOR))
    canvas = Image.fromarray(out)

    # the club's tag where the saloon's painting hangs, 1.6 times its size in the club, cut from the sample
    sign, held = punk_sign(round(134 * 1.6))
    sh, sw = sign.shape[:2]
    sx, sy = CX * K - sw // 2, 100 * K - sh // 2
    # the wall's joints show through the paint: the tag takes the wall's own light and dark under it
    under = np.asarray(canvas.crop((sx, sy, sx + sw, sy + sh)).convert("L")).astype(np.float32)
    soft = np.asarray(Image.fromarray(under.astype(np.uint8)).filter(ImageFilter.BoxBlur(6 * K))).astype(np.float32)
    rel = np.clip(under / np.maximum(soft, 1), 0.78, 1.06)[..., None]
    sign[..., :3] = np.clip(sign[..., :3] * rel, 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(sign), (sx, sy))
    print(f"  sign {sw // K} game pixels wide, {sw} picture pixels from the sample's {held}")
    # the club's cage lamp is drawn from its side, for a side wall, and this wall faces the player, so the
    # lamps here are the element punk-lamp-front's picture: the same lamp seen from the front (the owner,
    # 2026-12-14: "light bulbs are still side facing we need a front facing generated or remove them", and
    # 2026-12-15, of the picture on the pending page: "all the new sprites look good")
    lamp = piece("lamp_front.png")
    for x in (102, 362):
        canvas.alpha_composite(lamp, (x * K, 70 * K))
    for i, x in ((0, 30), (1, 436)):
        sp, n = speaker(i)
        sp = Image.fromarray(sp)
        if i == 0:
            # the left wall's speaker is the right one's mirror, its side face toward the room
            # (the owner, 2026-12-14: "left speaker needs to be horizontally flipped")
            x0_, _, x1_, _ = sp.getbbox()
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            canvas.alpha_composite(sp, (x * K + x0_ - (sp.width - x1_), 36 * K))
        else:
            canvas.alpha_composite(sp, (x * K, 36 * K))
        print(f"  speaker{i}: {n} pixels of the club's steel cleared")
    out = np.asarray(canvas).copy()

    # the punk bar, from the club's own bar (pieces/punk/bar.png, its lowest bar, rows 400 to 450)
    bar = piece("bar.png")
    x0 = 184                                            # a dash of the front edge starts here; no slanted glint
    surface = tile_x(stretch(rows(bar, 400, 417, x0, x0 + 56), 56, 32), 512, period=48, fade=6, shift=-10)
    lip = tile_x(stretch(rows(bar, 417, 424, x0, x0 + 56), 56, 10), 512, period=48, fade=2, shift=-10)
    under = stretch(rows(bar, 424, 432, x0, x0 + 48), 48, 8)
    # scripts/punk_bar_kick.py moved the bar's kick up over the dark strip under its studs (rows 446 and 447),
    # and the two rows it left are floor: the strip is taken from the dark rows over the studs
    strip = rows(bar, STRIP, STRIP + 2, 192, 192 + 64)
    studs = stretch(np.concatenate([rows(bar, 432, 446, 192, 192 + 64), strip]), 128, 32)   # the studs twice their size
    line = stretch(rows(bar, 446, 448, x0, x0 + 48), 48, 4)
    base = stretch(rows(bar, 450, 452, x0, x0 + 48), 48, 10)
    front = np.concatenate([tile_x(under, 512), tile_x(studs, 512, shift=-5), tile_x(studs, 512, shift=11),
                            tile_x(line, 512), tile_x(base, 512)])
    assert front.shape[0] == 86 * K, front.shape
    # the top row of studs sits in the top's shadow
    g = np.linspace(0.55, 1.0, 20 * K, dtype=np.float32)[:, None, None]
    front[8 * K:28 * K, :, :3] = (front[8 * K:28 * K, :, :3] * g).astype(np.uint8)
    counter(out, surface, lip, front)
    # two slanted glints on the top, right of where the mask is drawn (x 58 to 330) so the mask needs none
    glint = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(glint)
    for gx, gw_ in ((384, 9), (399, 4), (28, 5)):
        d.polygon([((gx + 10) * K, 224 * K), ((gx + 10 + gw_) * K, 224 * K), ((gx + gw_) * K, 250 * K), (gx * K, 250 * K)], fill=70)
    ga = (np.asarray(glint).astype(np.float32) / 255 * poly(TOP))[..., None]
    out[..., :3] = np.clip(out[..., :3] * (1 - ga) + 255 * ga, 0, 255).astype(np.uint8)

    # the corner rails: the bar's top bent across each rail, the studs dimmed under it
    band, panel, u = corner_masks()
    prof = stretch(rows(bar, 400, 424, 210, 214), 4, BAND_W)[:, 0, :]          # one column of the top, back to front
    idx = np.clip((u * (prof.shape[0] - 1)).astype(int), 0, prof.shape[0] - 1)
    out[band] = prof[idx[band]]
    out[band, 3] = 255
    wall = np.tile(shade(tile_x(studs, 512, shift=3), 0.62), (H // studs.shape[0] + 1, 1, 1))[:H]
    lay(out, wall, panel)
    return out


if __name__ == "__main__":
    room = punk()
    check_period(room, "punk")
    Image.fromarray(room).save(os.path.join(OUT, "bonus_room.png"))
    mask_4e(room).save(os.path.join(OUT, "counter-4e-punk.png"))
