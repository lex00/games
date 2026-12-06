"""Round the free ends of bars that end in a square cut (the saloons, the space bar): an overlay the screen's size.

    python3 runway/bar_caps.py COVERAGE_PNG OUT_PNG BAR_HEX,BAR_HEX... FREE_HEX,FREE_HEX...

COVERAGE_PNG is `gp theme look coverage --rooms`'s picture of a screen: the board's own screen on the left
and the theme's room on the right. The board says where a bar is: rows where its bar colours (BAR_HEX) run at
least 160 stage pixels, gathered into one box a bar. An end of a box is free when the board draws only the
colours of open floor or space (FREE_HEX) beside it; an end with a door or a keg against it is left alone.
A free end gets a cap CAP pixels long with round corners, each pixel the room's own one tile (32 pixels) back
along the bar, a little darker toward the tip. Nothing is taken away.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

CAP, RADIUS, RUN, TILE = 7, 7, 160, 32


def codes(arg):
    return [int(h, 16) for h in arg.split(',')]


def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w, h = im.width // 2, im.height
    board = np.asarray(im.crop((0, 0, w, h))).astype(int)
    room = np.asarray(im.crop((w, 0, im.width, h)))
    key = board[..., 0] << 16 | board[..., 1] << 8 | board[..., 2]
    barish = np.isin(key, codes(sys.argv[3]))
    barish = np.asarray(Image.fromarray((barish * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))) >= 128
    free = np.isin(key, codes(sys.argv[4]))
    runs = {}                                           # row -> (x0, x1) of its long runs
    for y in range(h):
        x = 0
        while x < w:
            if barish[y, x]:
                x1 = x
                while x1 < w and barish[y, x1]:
                    x1 += 1
                if x1 - x >= RUN:
                    runs.setdefault(y, []).append((x, x1))
                x = x1
            else:
                x += 1
    boxes = []                                          # [x0, x1, y0, y1], rows within 10 of each other and overlapping
    for y in sorted(runs):
        for x0, x1 in runs[y]:
            for b in boxes:
                if y - b[3] <= 10 and x0 < b[1] and x1 > b[0]:
                    b[0], b[1], b[3] = min(b[0], x0), max(b[1], x1), y
                    break
            else:
                boxes.append([x0, x1, y, y])
    out = np.zeros((h, w, 4), 'uint8')
    n = 0
    for x0, x1, y0, y1 in boxes:
        if y1 - y0 < 24:
            continue
        y1 += 1
        for edge, sgn in ((x1, 1), (x0 - 1, -1)):
            xs = [edge + sgn * d for d in range(CAP + 2)]
            if min(xs) < 0 or max(xs) >= w:
                continue
            strip = free[y0 + 4:y1 - 4][:, xs]
            if strip.mean() < 0.9:
                print(f'  bar rows {y0}-{y1}: the end at x={edge} has something against it, left alone')
                continue
            for d in range(CAP):
                x = edge + sgn * d
                for y in range(y0, y1):
                    cy = min(y - y0, y1 - 1 - y)        # distance from the nearer of the top and the foot
                    if cy < RADIUS and (RADIUS - cy) ** 2 + (d + RADIUS - CAP + 1) ** 2 > RADIUS ** 2 and d + RADIUS - CAP + 1 > 0:
                        continue
                    if not free[y, x]:
                        continue
                    shade = 1.0 - 0.3 * (d + 1) / CAP
                    out[y, x, :3] = (room[y, x - sgn * TILE].astype(float) * shade).astype('uint8')
                    out[y, x, 3] = 255
                    n += 1
            print(f'  bar rows {y0}-{y1}: cap at x={edge}')
    Image.fromarray(out, 'RGBA').save(sys.argv[2])
    print(f'{n} pixels added')


if __name__ == '__main__':
    main()
