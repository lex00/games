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

A frame where the board draws another sprite after his bands, over his glass (another guest, a mug, an
apron), is crowded, and the verdict above does not hold for it: the board draws that sprite over his bands,
so the theme hides his beer where that sprite's picture is, and the two tops read whatever beer is left
uncovered, or the other figure's own yellows and oranges. Such frames are counted on their own, by the
board's sprite list (`gp theme where --clip`, written to $GP_HOME/work/theme-where/tapper/CLIP.jsonl, made
here when it is missing), and listed for looking at, not judged. Look at them: a theme that draws his beer in
front of the guest over his glass (Last Call before scripts/crowd_beer.py) passes this check too.
Prints a line a drink, `N frames wrong of M, C crowded`, and exits 1 when any frame is wrong.
"""
import json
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


def board_sprites(clip):
    """The board's sprite list of a clip, a frame's list of (code, x, y) in the order the board lists them,
    by the coverage's frame number (the list's frame is one more)."""
    home = os.environ.get('GP_HOME', os.path.expanduser('~/.gameprinter'))
    path = os.path.join(home, 'work', 'theme-where', 'tapper', f'{clip}.jsonl')
    if not os.path.exists(path):
        gp('theme', 'where', '--game', 'tapper', '--clip', clip)
    out = {}
    for line in open(path):
        j = json.loads(line)
        out[j['frame'] - 1] = [(c, b[0], b[1]) for c, b in j['original']]
    return out


def crowded(sprites, px, py, way):
    """Is a sprite listed after his first band (so drawn over his bands) over his glass? Not his own body,
    his glass outline (0x24) or a band (0x15)."""
    bx = px + 12 if way == 'R' else px - 22
    bands = [i for i, (c, x, y) in enumerate(sprites) if c == 0x15 and x == bx and abs(y - py) <= 16]
    if not bands:
        return False
    lo, hi = (px + 23, px + 42) if way == 'R' else (px - 10, px + 9)
    for i, (c, x, y) in enumerate(sprites):
        if i <= min(bands) or c in (0x15, 0x24) or (x, y) == (px, py):
            continue
        if x + 2 < hi and x + 30 > lo and abs(y - py) < 24:
            return True
    return False


def drink(d, clip, px, py, a, b, sprites=None):
    """(way, wrong frames, frames, crowded frames) of one drink, the body's top left at px,py."""
    first = frame(d, clip, a)
    # Facing right his bands stand 12 right of him; facing left (the later saloons) 22 left.
    r = beer(first[py:py + 20, px + 36:px + 43]).sum()
    l = beer(first[py:py + 20, max(px - 12, 0):px - 4]).sum()
    way = 'L' if l > r else 'R'
    bad, crowd = [], []
    for f in range(a, b + 1):
        im = frame(d, clip, f)
        # A theme that drew nothing (a look that didn't load, art.txt read mid-write) has no beer and
        # no bands, which reads as right: it is wrong.
        if len(np.unique(im.reshape(-1, 3), axis=0)) < 1000:
            bad.append((f, 'blank', 'blank'))
            continue
        if sprites is not None and crowded(sprites.get(f, []), px, py, way):
            crowd.append(f)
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
    return way, bad, b - a + 1, crowd


def spans(fs):
    out, s = [], None
    for f in fs:
        if s and f == s[1] + 1:
            s[1] = f
        else:
            s = [f, f]
            out.append(s)
    return ' '.join(f'{a}' if a == b else f'{a}-{b}' for a, b in out)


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
            way, bad, n, crowd = drink(out, c, x, y, a, b, board_sprites(c))
            any_bad |= bool(bad)
            print(f'{c} {body} ({way}) frames {a}-{b}: {len(bad)} frames wrong of {n}, {len(crowd)} crowded'
                  + ''.join(f'\n  frame {f}: band top {bt} near top {nt}' for f, bt, nt in bad)
                  + (f'\n  crowded: {spans(crowd)}' if crowd else ''))
    sys.exit(1 if any_bad else 0)


if __name__ == '__main__':
    main()
