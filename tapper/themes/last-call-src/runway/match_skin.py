"""Bring a figure's skin in some fitted pictures to the colour it has in the others.

    python3 runway/match_skin.py COPY_ROOT LOW_HUE HIGH_HUE REF_PICTURE... -- PICTURE...

Two approved poses of the stalk-eyed guest came from the image model in a lighter, bluer purple than his other
poses (the owner, 2026-12-06: 'N01 and AJ02 both shift to a lighter purple than the rest of him'). Skin is every
drawn pixel whose hue lies between LOW_HUE and HIGH_HUE (degrees) with some colour in it, so his white eyes,
black pupils and red mouth are left alone. For each PICTURE (a name in art.txt, such as sprite-customer-d5@3)
the skin's hue is turned by the difference of its mean hue from the references' mean, and its saturation and
brightness are scaled by the ratio of the means, so the shading inside the figure keeps its steps. Run
runway/other_banks.py after it.
"""
import colorsys
import os
import re
import sys

import numpy as np
from PIL import Image


def hsv(path):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    h = np.zeros(a.shape[:2])
    s = np.zeros(a.shape[:2])
    v = np.zeros(a.shape[:2])
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            h[y, x], s[y, x], v[y, x] = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255))
    return a, h * 360, s, v


def main():
    root, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    rest = sys.argv[4:]
    refs, todo = rest[:rest.index('--')], rest[rest.index('--') + 1:]
    theme = os.path.join(root, 'theme')
    files = {}
    for l in open(os.path.join(theme, 'art.txt')):
        m = re.match(r'pic (\S+) (art/\S+)', l)
        if m:
            files.setdefault(m.group(1), m.group(2))

    def skin_of(name):
        a, h, s, v = hsv(os.path.join(theme, files[name]))
        return a, h, s, v, (a[..., 3] >= 128) & (h >= lo) & (h <= hi) & (s > 0.25) & (v > 0.12)

    hs, ss, vs = [], [], []
    for r in refs:
        a, h, s, v, m = skin_of(r)
        hs.append(h[m]); ss.append(s[m]); vs.append(v[m])
    th, ts, tv = np.concatenate(hs).mean(), np.concatenate(ss).mean(), np.concatenate(vs).mean()
    for name in todo:
        a, h, s, v, m = skin_of(name)
        dh, ks, kv = th - h[m].mean(), ts / s[m].mean(), tv / v[m].mean()
        if abs(dh) < 2 and abs(ks - 1) < 0.04 and abs(kv - 1) < 0.04:
            print(f'{name}: already his colour, left as it is')    # so a second run changes nothing
            continue
        for y, x in zip(*np.nonzero(m)):
            r, g, b = colorsys.hsv_to_rgb(((h[y, x] + dh) % 360) / 360, min(1, s[y, x] * ks), min(1, v[y, x] * kv))
            a[y, x, :3] = (r * 255, g * 255, b * 255)
        Image.fromarray(a.round().astype('uint8'), 'RGBA').save(os.path.join(theme, files[name]))
        print(f'{name}: {int(m.sum())} skin pixels, hue {dh:+.0f} degrees, saturation x{ks:.2f}, brightness x{kv:.2f}')


if __name__ == '__main__':
    main()
