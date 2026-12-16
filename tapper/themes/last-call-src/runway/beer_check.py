"""Every drink of a guest in the given clips, checked frame by frame: does the beer in his glass stand as high
as the board's bands say?

    python3 runway/beer_check.py THEMECOPY OUTDIR CLIP... -- BODY...

THEMECOPY is the theme's folder (the one holding theme/, e.g. $GP_HOME/work/themes/last-call), OUTDIR a
scratch folder for the frames, CLIP a corpus clip (tapper.beer-drinks.001 to .012 drink at every pace,
both ways and crowded; probes beer-level-2 and beer-level-14 made them), BODY a guest's drinking picture
(sprite-customer-1f@0). Needs GP_GAMES_DIR and gp on PATH (or GP=path/to/gp).

For each stretch `gp theme look coverage --shows BODY` finds, it renders the frames (`--look A-B`) and
reads the theme's half (x 512 on) in board pixels: the top row of beer in the band columns and in the
half of the glass at his face, by the beer's own colours (beer-guest-6.png's and band.png's, exactly:
an open door behind an empty glass is orange too). The board's sprite list of the clip (`gp theme where
--clip`, written to $GP_HOME/work/theme-where/tapper/CLIP.jsonl, made here when it is missing) says how many
of his bands the original shows (sprite-bonus_object-15, 12 right of him facing right, 22 left facing left,
from his height up to 16 above), and which way he faces. With N bands the beer's top is row 17 - 2N of his
glass (the top of his N-th band). A frame is right when the band columns' top is that row, within a pixel,
and the top at his face, where his face leaves any beer to see, is within a pixel of it; with no band, when
there is no beer at either.

Every frame is judged, a guest beside him or not: since scripts/nested_beer.py (2026-12-16) his mug is drawn
after him and the guests before him, so a guest whose picture reaches over his glass no longer hides his beer.
The frames where the board draws another sprite after his first band over his glass are still counted (the
`beside` count) and listed, as the frames to look at first if any is wrong. A sprite the board draws after
him (after his mug too) over his glass hides it as it hides the original's, so those frames are counted
(`covered`) and listed, not judged (tapper.beer-drinks.012 frames 614-651: a guest stands in front of the
woman in the rose hat, over her whole glass).
Prints a line a drink, `N frames wrong of M, B beside, C covered`, and exits 1 when any frame is wrong.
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
    """Is a sprite listed after his first band (drawn over his bands, under his mug) over his glass? Not his
    own body, his glass outline (0x24) or a band (0x15)."""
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


def bands(sprites, px, py, way):
    """How many of his bands the board shows: 12 right of him facing right, 22 left facing left, from his
    height up to 16 above."""
    bx = px + 12 if way == 'R' else px - 22
    return sum(1 for c, x, y in sprites if c == 0x15 and x == bx and -16 <= y - py <= 0)


def covered(sprites, px, py, way):
    """Is a sprite listed after his body (so drawn after his mug) over his glass? Not a band (0x15) or his
    glass outline (0x24)."""
    me = next((i for i, (c, x, y) in enumerate(sprites) if (x, y) == (px, py) and c not in (0x15, 0x24)), None)
    if me is None:
        return False
    lo, hi = (px + 23, px + 42) if way == 'R' else (px - 10, px + 9)
    return any(x + 2 < hi and x + 30 > lo and abs(y - py) < 24
               for c, x, y in sprites[me + 1:] if c not in (0x15, 0x24))


def drink(d, clip, px, py, a, b, sprites):
    """(way, wrong frames, frames, frames with another sprite over his glass, frames covered) of one drink,
    the body's top left at px,py."""
    # Facing right his bands stand 12 right of him; facing left (the later saloons) 22 left.
    r = sum(bands(sprites.get(f, []), px, py, 'R') for f in range(a, b + 1))
    l = sum(bands(sprites.get(f, []), px, py, 'L') for f in range(a, b + 1))
    way = 'L' if l > r else 'R'
    bad, crowd, cover = [], [], []
    for f in range(a, b + 1):
        im = frame(d, clip, f)
        # A theme that drew nothing (a look that didn't load, art.txt read mid-write) has no beer and
        # no bands, which reads as right: it is wrong.
        if len(np.unique(im.reshape(-1, 3), axis=0)) < 1000:
            bad.append((f, '-', 'blank', 'blank'))
            continue
        if covered(sprites.get(f, []), px, py, way):
            cover.append(f)
            continue
        if crowded(sprites.get(f, []), px, py, way):
            crowd.append(f)
        n = bands(sprites.get(f, []), px, py, way)
        x0 = px - 12 if way == 'L' else px
        m = beer(im[py:py + 20, max(x0, 0):x0 + 48])
        band, near = (top(m, 37, 42), top(m, 26, 33)) if way == 'R' else (top(m, 1, 7), top(m, 10, 18))
        if n:
            want = 17 - 2 * n
            ok = band is not None and abs(band - want) <= 1 and (near is None or abs(near - want) <= 1)
        else:
            ok = band is None and (near is None or near >= 15)
        if not ok:
            bad.append((f, n, band, near))
    return way, bad, b - a + 1, crowd, cover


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
            way, bad, n, crowd, cover = drink(out, c, x, y, a, b, board_sprites(c))
            any_bad |= bool(bad)
            print(f'{c} {body} ({way}) frames {a}-{b}: {len(bad)} frames wrong of {n}, {len(crowd)} beside, '
                  f'{len(cover)} covered'
                  + ''.join(f'\n  frame {f}: {nb} bands (top row {17 - 2 * nb if isinstance(nb, int) and nb else "-"}), '
                            f'band top {bt} near top {nt}' for f, nb, bt, nt in bad)
                  + (f'\n  beside: {spans(crowd)}' if crowd else '')
                  + (f'\n  covered: {spans(cover)}' if cover else ''))
    sys.exit(1 if any_bad else 0)


if __name__ == '__main__':
    main()
