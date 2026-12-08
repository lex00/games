"""The bartender's hands on the wheel, a layer over the car's steering wheel.

Usage: python3 credits_hands.py THEME_DIR

Reads THEME_DIR/scenes/tender-wave.png, tender-drive-1.png and tender-drive-2.png (written
by credits_figures.py) and writes, for each, the same 800 by 512 canvas holding only the
hand or hands at the wheel, every other pixel clear:

  scenes/tender-hands-wave.png, tender-hands-drive-1.png, tender-hands-drive-2.png

The scene draws the wheel (car-wheel.png, credits_car.py) over the bartender, then these in
the bartender's box and with his cycle's timing, then the rest of the car's front. So the
rim shows over his vest and between and beside his fists and his fists cover the rim where
they hold it; the windscreen's frame and the dashboard still cover his hands.

A hand is his skin under row HANDS_FROM (the waving hand and his face are above it), with
the holes of the creases between his fingers filled and his dark outline around it.
"""
import sys
import numpy as np
from PIL import Image

theme = sys.argv[1]
HANDS_FROM = 300           # canvas rows: the fists start near 355, the chin and waving hand end near 250
LEAST = 2000               # pixels: a smaller piece of skin is no hand (a speck between two buttons)
OUTLINE = 2                # pixels: the soft edge of his outline round a fist
SHADE = 40                 # pixels: how far the shaded skin of a fist reaches from its lit skin


def grow(m, n=1):
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    return m


def shrink(m, n=1):
    return ~grow(~m, n)


def pieces(m):
    """Each 4-joined piece of m, largest first, as masks."""
    seen = np.zeros_like(m)
    out = []
    for y, x in np.argwhere(m):
        if seen[y, x]:
            continue
        cur = np.zeros_like(m); cur[y, x] = True
        while True:
            nxt = grow(cur) & m
            if (nxt == cur).all():
                break
            cur = nxt
        seen |= cur
        out.append(cur)
    return sorted(out, key=lambda p: -int(p.sum()))


def fill_holes(m):
    """m with every clear area that does not reach the canvas's edge made solid."""
    outside = np.zeros_like(m)
    outside[0, :] = ~m[0, :]; outside[-1, :] = ~m[-1, :]; outside[:, 0] = ~m[:, 0]; outside[:, -1] = ~m[:, -1]
    while True:
        nxt = grow(outside) & ~m
        if (nxt == outside).all():
            break
        outside = nxt
    return ~outside


for name in ("wave", "drive-1", "drive-2"):
    src = f"{theme}/scenes/tender-{name}.png"
    c = np.asarray(Image.open(src).convert("RGBA"))
    r, g, b, a = [c[..., i].astype(np.int32) for i in range(4)]
    mx = c[..., :3].max(2).astype(np.int32)
    rows = np.arange(c.shape[0])[:, None]
    # skin: warm, light, not the bow tie's red (green too low) nor the buttons' gold (blue too low)
    skin = (a > 200) & (r > 140) & (r - b > 35) & (g > 0.45 * r) & (b > 0.35 * r) & (rows >= HANDS_FROM)
    hands = np.zeros_like(skin)
    for p in pieces(shrink(grow(skin, 2), 2)):       # the lit skin of each fist, joined
        if p.sum() >= LEAST:
            hands |= p
    mn = c[..., :3].min(2).astype(np.int32)
    shirt = (mn > 150) & (mx - mn < 60)
    vest = (b > r + 10) & (b > g)
    # the gold buttons: little blue in them, or yellow (green high) with not much blue
    button = (g > 0.5 * r) & ((b < 0.17 * r) | ((g > 0.7 * r) & (b < 0.4 * r)))
    # skin in shade too (the fingertips under each fist are darker and redder) and the brown
    # crease lines between them: anything warm that is not his vest or a button. The shirt's
    # shading and the outlines between shirt and vest are grey, so the reach stops there.
    warm = (a > 200) & (mx - mn >= 40) & ~button & ~vest & ~shirt
    for _ in range(SHADE):
        hands |= grow(hands) & warm & (rows >= HANDS_FROM)
    # the creases between his fingers, closed over
    hands = fill_holes(shrink(grow(hands, 3), 3) & (a > 0))
    # out to his outline's soft edge: anything next to the fist that is not his shirt, vest
    # or a button, at most OUTLINE deep
    for _ in range(OUTLINE):
        hands |= grow(hands) & (a > 0) & ~shirt & ~vest & ~button
    hands = fill_holes(hands)
    out = np.zeros_like(c)
    out[hands] = c[hands]
    Image.fromarray(out).save(f"{theme}/scenes/tender-hands-{name}.png")
    ys, xs = np.nonzero(hands)
    print(f"tender-hands-{name}.png", int(hands.sum()), "px, box", xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
