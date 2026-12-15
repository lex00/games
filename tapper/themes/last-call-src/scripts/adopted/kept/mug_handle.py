"""The full mug's handle: see-through on the bar, and cut to the fist's own edge in a guest's hand.

    python3 scripts/mug_handle.py THEME [--check]

THEME is a theme folder holding theme/ (the games checkout's tapper/themes/last-call, or the page's copy).

The owner, 2026-12-10, on the attract mode's instruction screen: "when he is holding the beer, the alpha is
unclean around his hand, white pixels around his hand".

art/obj/mug-0e.png, the full mug sliding on the bar, and art/obj/mug-23.png, the full mug of a guest's hand:
the hole of the handle was opaque white. Every near-white pixel joined to the middle of the hole is made
see-through here, so the bar and the room show through it.

art/obj/mug-held.png, the full mug in a guest's hand (drawn over his fist, `also sprite-customer-23 ...`): it
was art/obj/mug-23.png with the handle cut away by hand in a rough box, which left stray pixels and a spike
beside the fist. It is made here from the cleared mug-23.png again: the mug's pixels are removed only where a fist is
(every art/sprite-*customer-23*.png, all the same 256 frame, grown by GROW pixels so no fringe of handle shows
at the fist's outline), so the fist closes round the handle and the handle's top and bottom show clean.

Both are written again on each run; a second run changes nothing. --check says whether they are up to date.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

# A pixel in the middle of the handle's hole, for each full mug whose hole was opaque white.
HOLE_SEED = {'obj/mug-0e.png': (96, 140), 'obj/mug-23.png': (38, 120)}
GROW = 2                  # pixels the fist's shape is grown by before it is cut from the mug


def cleared(art, name):
    a = np.asarray(Image.open(os.path.join(art, name)).convert('RGBA')).copy()
    seed = HOLE_SEED[name]
    white = (a[..., :3].min(axis=2) > 225) & (a[..., 3] > 0)
    h, w = white.shape
    seen = np.zeros_like(white)
    todo = [seed] if white[seed[1], seed[0]] else []
    while todo:
        x, y = todo.pop()
        if 0 <= x < w and 0 <= y < h and white[y, x] and not seen[y, x]:
            seen[y, x] = True
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    # The hole's rim: light pixels left touching the cleared hole (the white, blended into the outline) go too.
    light = (a[..., :3].min(axis=2) > 170) & (a[..., 3] > 0)
    for _ in range(2):
        near = np.zeros_like(seen)
        near[1:, :] |= seen[:-1, :]
        near[:-1, :] |= seen[1:, :]
        near[:, 1:] |= seen[:, :-1]
        near[:, :-1] |= seen[:, 1:]
        seen |= near & light
    a[seen] = 0
    return a


def held(art):
    m = cleared(art, 'obj/mug-23.png')
    fist = np.zeros(m.shape[:2], bool)
    for f in sorted(glob.glob(os.path.join(art, 'sprite-*customer-23*.png'))):
        p = Image.open(f).convert('RGBA')
        if p.size == (m.shape[1], m.shape[0]):
            fist |= np.asarray(p)[..., 3] > 40
    grown = np.asarray(Image.fromarray((fist * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * GROW + 1))) > 0
    m[grown] = 0
    return m


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    art = os.path.join(argv[0], 'theme', 'art')
    stale = []
    for name, new in (('obj/mug-0e.png', cleared(art, 'obj/mug-0e.png')), ('obj/mug-23.png', cleared(art, 'obj/mug-23.png')),
                      ('obj/mug-held.png', held(art))):
        path = os.path.join(art, name)
        old = np.asarray(Image.open(path).convert('RGBA'))
        if not np.array_equal(old, new):
            stale.append(name)
            if '--check' not in argv:
                Image.fromarray(new).save(path)
                print('wrote', name, int((old != new).any(axis=2).sum()), 'pixels changed')
    if '--check' in argv:
        sys.exit(f'not up to date: {", ".join(stale)}' if stale else print('the mugs are up to date'))


if __name__ == '__main__':
    main()
