"""bar_ends_at_scale.py THEME_AT_2 THEME N: the smoothed bar ends (pieces/*/bar_ends*.png) made again at stage scale N.

runway/bar_ends.py made each overlay at scale 2 from a picture of the built room: every pixel of an overlay is a
copy of the pixel at the same place of one of the room's paintings (the bar's, where the smoothing adds to the
bar; a background's, where it takes away). The punk club's and the ballpark's overlays are made here; the saloon's
are bar_caps.py's and bar_caps_at_scale.py makes those. This script
reads which painting each pixel of the overlay at 2 copies (THEME_AT_2 is the theme as it was at scale
2, pieces and overlays), enlarges that map N over 2 times with its borders smoothed, and fills each pixel from
the same painting of THEME as it is now, at the same place. A painting whose file is smaller than the
screen at N is enlarged first, as the page enlarges it. Nothing new is decided: the same pixels are added to
and taken from the bar, drawn from the larger pictures. It writes THEME/pieces/ROOM/bar_ends*.png and prints,
for each overlay, how many pixels each source gave and how many matched none (those stay clear).
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

t2, t8, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
k = n // 2
SW, SH = 1024, 960


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA'))


def tiled(a, w, h):
    return np.tile(a, (h // a.shape[0], w // a.shape[1], 1))


for room in ('punk', 'sports'):
    overlays = sorted(glob.glob(f'{t2}/pieces/{room}/bar_ends*.png'))
    sources = []                                     # (name, picture at 2, a function giving the picture at N)
    for p in sorted(glob.glob(f'{t2}/pieces/{room}/*.png')):
        name = os.path.basename(p)
        if name.startswith('bar_ends'):
            continue
        a = rgba(p)
        new = f'{t8}/pieces/{room}/{name}'
        if a.shape[:2] == (SH, SW):
            sources.append((name, a, lambda new=new: np.asarray(Image.open(new).convert('RGBA').resize((SW * k, SH * k), Image.BICUBIC))))
        elif a.shape[:2] == (32, 32):
            for flip in (False, True):
                def big(new=new, flip=flip):
                    b = np.asarray(Image.open(new).convert('RGBA').resize((32 * k, 32 * k), Image.BICUBIC))
                    return tiled(b[:, ::-1] if flip else b, SW * k, SH * k)
                sources.append((name + (' mirrored' if flip else ''), tiled(a[:, ::-1] if flip else a, SW, SH), big))
    for op in overlays:
        o = rgba(op)
        left = o[..., 3] > 0
        label = np.zeros((SH, SW), int)
        used = []
        eq = [left & (s[1][..., 3] > 0) & (np.abs(s[1][..., :3].astype(int) - o[..., :3]).sum(2) == 0) for s in sources]
        while left.any():
            counts = [int((e & left).sum()) for e in eq]
            i = int(np.argmax(counts))
            if counts[i] == 0:
                break
            used.append((i, counts[i]))
            label[eq[i] & left] = len(used)
            left &= ~eq[i]
        # the map enlarged: each source's share of a pixel, smoothed, and the largest share wins
        best = None
        for j in range(len(used) + 1):
            share = np.asarray(Image.fromarray(((label == j) * 255).astype(np.uint8)).resize((SW * k, SH * k), Image.BILINEAR)).astype(int)
            if best is None:
                best, big = share, np.zeros((SH * k, SW * k), int)
            else:
                big = np.where(share > best, j, big)
                best = np.maximum(share, best)
        out = np.zeros((SH * k, SW * k, 4), np.uint8)
        for j, (i, c) in enumerate(used, 1):
            m = big == j
            out[m] = sources[i][2]()[m]
            out[m, 3] = 255
        Image.fromarray(out, 'RGBA').save(f'{t8}/pieces/{room}/{os.path.basename(op)}', optimize=True)
        print(os.path.basename(op), [(sources[i][0], c) for i, c in used], 'matched none:', int(left.sum()), file=sys.stderr)
