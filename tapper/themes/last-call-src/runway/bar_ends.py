"""Smooth the ends of a room's bars: an overlay picture the size of the screen, laid over the built room.

    python3 runway/bar_ends.py ROOM_PNG OUT_PNG BAR_PAINTING... -- BACKGROUND_PAINTING...

ROOM_PNG is the right half of `gp theme look coverage --rooms`'s picture of a screen (the room at stage scale).
A pixel is the bar where the room shows a BAR_PAINTING's own pixel, background where it shows a
BACKGROUND_PAINTING's, and anything else is something standing in front (a cart, a door, a leg), which is left
alone and counts as solid. The bar's shape, with what stands in front, is blurred and cut again at half, which
rounds its corners and turns a staircase of steps into a slope. Where that adds to the bar the overlay holds
the bar painting's pixel; where it takes away, the background painting's that the nearest background pixel
shows. Everything else in the overlay is clear.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

SIGMA = 3.5


def same(a, b):
    return np.abs(a - b).sum(2) == 0


def main():
    args = sys.argv[1:]
    cut = args.index('--')
    room = np.asarray(Image.open(args[0]).convert('RGB')).astype(int)
    bars = [np.asarray(Image.open(p).convert('RGB')).astype(int) for p in args[2:cut]]
    backs = [np.asarray(Image.open(p).convert('RGB')).astype(int) for p in args[cut + 1:]]
    h, w = room.shape[:2]
    bar_i = np.full((h, w), -1)
    for i, b in enumerate(bars):
        bar_i[(bar_i < 0) & same(room, b)] = i
    back_i = np.full((h, w), -1)
    for i, b in enumerate(backs):
        back_i[(back_i < 0) & (bar_i < 0) & same(room, b)] = i
    bar = bar_i == 0                                   # the first painting is the one that is smoothed
    solid = (back_i < 0)                               # the bar and whatever stands in front
    soft = np.asarray(Image.fromarray((solid * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(SIGMA))) >= 128
    # Only by the bar itself: a hollow between two things in front (an awning's scallops) is not the bar's to fill.
    by_bar = np.asarray(Image.fromarray((bar * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(SIGMA))) >= 96
    add = soft & (back_i >= 0) & by_bar
    take = ~soft & bar
    out = np.zeros((h, w, 4), 'uint8')
    out[add, :3] = bars[0][add]
    out[add, 3] = 255
    # the background a taken pixel shows: that of the nearest background pixel, found by growing outwards
    near = back_i.copy()
    todo = take.copy()
    for _ in range(40):
        if not (todo & (near < 0)).any():
            break
        grown = near.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(near, (dy, dx), (0, 1))
            grown = np.where((grown < 0) & (sh >= 0), sh, grown)
        near = grown
    for i, b in enumerate(backs):
        m = take & (near == i)
        out[m, :3] = b[m]
        out[m, 3] = 255
    Image.fromarray(out, 'RGBA').save(args[1])
    print(f'{int(add.sum())} pixels added to the bar, {int(take.sum())} taken, {int((take & (near < 0)).sum())} with no background found')


if __name__ == '__main__':
    main()
