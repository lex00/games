"""Every drink of a guest in the given clips, checked frame by frame: does the beer beside his face stand
as high as the board's bands in his glass?

    python3 runway/beer_check.py THEMECOPY OUTDIR CLIP... -- BODY...

THEMECOPY is the theme's folder (the one holding theme/, e.g. $GP_HOME/work/themes/last-call), OUTDIR a
scratch folder for the frames, CLIP a corpus clip (tapper.beer-drinks.001 to .012 drink at every pace,
both ways and crowded; probes beer-level-2 and beer-level-14 made them), BODY a guest's drinking picture
(sprite-customer-1f@0). Needs GP_GAMES_DIR and gp on PATH (or GP=path/to/gp).

For each stretch `gp theme look coverage --shows BODY` finds, it renders the frames (`--look A-B`) and
reads the theme's half (x 512 on) in board pixels: the top row of beer in the band columns and in the
half of the glass at his face, by the beer's own colours (beer-guest-6.png's and band.png's, exactly:
an open door behind an empty glass is orange too). A frame is right when both tops are within a pixel,
or, with no band left, there is no beer at his face. Which way he faces is read from the first frame.
Frames where another guest stands over his glass can read wrong while the game is right: look at those.
Prints a line a drink, `N frames wrong of M`, and exits 1 when any frame is wrong.
"""
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

GP = os.environ.get('GP', 'gp')
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', '..', 'last-call', 'theme', 'art', 'drink')


def colours():
    out = set()
    for f in ['beer-guest-6.png', 'band.png']:
        q4 = np.asarray(Image.open(os.path.join(ART, f)).convert('RGBA')).reshape(-1, 4)
        out |= {int(q[0]) << 16 | int(q[1]) << 8 | int(q[2]) for q in q4 if q[3] > 0}
    return np.array(sorted(out))


KEY = colours()


def beer(im):
    k = im[..., 0].astype(np.int64) << 16 | im[..., 1].astype(np.int64) << 8 | im[..., 2].astype(np.int64)
    return np.isin(k, KEY)


def frame(d, clip, f):
    return np.asarray(Image.open(f'{d}/{clip}-{f:05d}.png').convert('RGB'))[:, 512:]


def top(m, c0, c1):
    ys = np.where(m[:, c0:c1].any(1))[0]
    return int(ys.min()) if len(ys) else None


def drink(d, clip, px, py, a, b):
    """(way, wrong frames, frames) of one drink, the body's top left at px,py."""
    first = frame(d, clip, a)
    # Facing right his bands stand 12 right of him; facing left (the later saloons) 22 left.
    r = beer(first[py:py + 20, px + 36:px + 43]).sum()
    l = beer(first[py:py + 20, max(px - 12, 0):px - 4]).sum()
    way = 'L' if l > r else 'R'
    bad = []
    for f in range(a, b + 1):
        im = frame(d, clip, f)
        # A theme that drew nothing (a look that didn't load, art.txt read mid-write) has no beer and
        # no bands, which reads as right: it is wrong.
        if len(np.unique(im.reshape(-1, 3), axis=0)) < 1000:
            bad.append((f, 'blank', 'blank'))
            continue
        x0 = px - 12 if way == 'L' else px
        m = beer(im[py:py + 20, max(x0, 0):x0 + 48])
        band, near = (top(m, 37, 42), top(m, 26, 33)) if way == 'R' else (top(m, 1, 7), top(m, 10, 18))
        if band is not None and band <= 10:
            ok = near is not None and abs(near - band) <= 1
        else:
            ok = near is None or near >= 10
        if not ok:
            bad.append((f, band, near))
    return way, bad, b - a + 1


def gp(*args):
    return subprocess.run([GP, *args], capture_output=True, text=True).stdout


def main():
    argv = sys.argv[1:]
    if '--' not in argv or len(argv) < 4:
        sys.exit(__doc__)
    k = argv.index('--')
    theme, out, clips, bodies = argv[0], argv[1], argv[2:k], argv[k + 1:]
    os.makedirs(out, exist_ok=True)
    shows = [w for b in bodies for w in ('--shows', b)]
    any_bad = False
    for clip in clips:
        listed = gp('theme', 'look', 'coverage', theme, '--game', 'tapper', '--clip', clip, *shows)
        for line in listed.splitlines():
            m = re.match(r'\s+(\S+) frames (\d+)-(\d+): (\S+) at (-?\d+),(-?\d+)', line)
            if not m:
                continue
            c, a, b, body, x, y = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), int(m.group(5)), int(m.group(6))
            gp('theme', 'look', 'coverage', theme, '--game', 'tapper', '--clip', c, '--look', f'{a}-{b}', '-o', out)
            way, bad, n = drink(out, c, x, y, a, b)
            any_bad |= bool(bad)
            print(f'{c} {body} ({way}) frames {a}-{b}: {len(bad)} frames wrong of {n}'
                  + ''.join(f'\n  frame {f}: band top {bt} near top {nt}' for f, bt, nt in bad))
    sys.exit(1 if any_bad else 0)


if __name__ == '__main__':
    main()
