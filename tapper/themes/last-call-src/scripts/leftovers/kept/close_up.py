"""The bonus round's close-up bartender as one picture a pose (row last-call-bonus-bartender-neck-seam).

    python3 runway/close_up.py SRC THEME
    (as made: SRC ../last-call-src, THEME ../last-call/theme)

The board draws the close-up (poses A04 to A07) as a top piece at x 0 and again at x 32 flipped,
over a lower-left and a lower-right piece. A flipped copy can't have a picture of its own, so the
head fitted as halves showed his left half mirrored on his right, over a lower-right piece that is
his real right side: a step at his neck and shoulder (the owner, 2026-12-01: 'i think the bartender
needs to be rendered as a single pose for the bonus scene or something... his neck doesn't meet the
rest of his body well').

Each pose is put together as one 128 by 128 picture (64 by 64 game pixels) from what the owner
approved: the pose editor's fitted pieces where the board has them (top left, lower left, lower
right), and the top right from the pose's own picked picture, placed as the fit placed it (its
frame.json's fit_to box in the cell's rect, by height or stretched, whichever lines up with the
fitted pieces best). art.txt hangs it on the lower-left piece, 32 game pixels up, and draws the
other pieces as nothing. Nothing is drawn anew: no image model, no spend.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

S = int(os.environ.get('THEME_SCALE', '2'))   # the theme's scale; the sizes below were written for 2
K = S // 2
N = 64 * S                 # the picture's side: 64 game pixels (128 at scale 2)
H = 32 * S                 # a piece's side
POSES = {                      # top piece, lower left, lower right
    'A04': ('5c', '5d', '5e'),
    'A05': ('5f', '60', '61'),
    'A06': ('62', '63', '64'),
    'A07': ('65', '66', '67'),
}


def load(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(int)


def picked(src, pose):
    with open(os.path.join(src, 'pose-run', 'poses', f'{pose}.toml')) as f:
        text = f.read()
    sha = text.split('picked = "', 1)[1].split('"', 1)[0]
    for path in (os.path.join(src, 'pose-run', 'kept', f'{sha}.png'), os.path.join(src, 'pose-run', 'poses', pose, f'{sha}.png')):
        if os.path.exists(path):
            return path
    raise SystemExit(f'{pose}: no picture {sha}')


def backdrop(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 180) & (b > 180) & (g < 120)


def refit(src, pose, parts, known):
    """The picked picture's figure placed where the fit placed the pose's pieces."""
    with open(os.path.join(src, 'pose-run', 'poses', pose, 'frame.json')) as f:
        paste = json.load(f)['paste']
    rx, ry, rw, rh = paste['rect']
    fx, fy, fw, fh = paste['fit_to']
    k = N / rw
    box = (round((fx - rx) * k), round((fy - ry) * k), round(fw * k), round(fh * k))
    img = Image.open(picked(src, pose)).convert('RGBA')
    a = np.asarray(img).copy()
    ys, xs = np.nonzero(~backdrop(a))
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    a[..., 3] = np.where(backdrop(a), 0, 255)
    crop = Image.fromarray(a)
    cw, ch = crop.size
    best = None
    for w, h in ((box[2], box[3]), (round(cw * box[3] / ch), box[3]), (box[2], round(ch * box[2] / cw))):
        small = np.asarray(crop.resize((w, h), Image.BOX)).astype(int)
        small[..., 3] = np.where(small[..., 3] >= 128, 255, 0)
        for ox in range(box[0] - 6 * K, box[0] + box[2] - w + 6 * K + 1):
            for oy in range(box[1] - 4 * K, box[1] + box[3] - h + 4 * K + 1):
                canvas = np.zeros((N, N, 4), int)
                x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + w, N), min(oy + h, N)
                canvas[y0:y1, x0:x1] = small[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
                miss = ((canvas[..., 3] > 0) != (parts[..., 3] > 0))[known].sum()
                if best is None or miss < best[0]:
                    best = (miss, canvas)
    return best


def main():
    src, theme = sys.argv[1], sys.argv[2]
    art = os.path.join(theme, 'art')
    os.makedirs(os.path.join(art, 'close'), exist_ok=True)
    for pose, (head, left, right) in POSES.items():
        parts = np.zeros((N, N, 4), int)
        parts[:H, :H] = load(os.path.join(art, f'sprite-bonus_object-{head}.png'))
        parts[H:, :H] = load(os.path.join(art, f'sprite-bonus_object-{left}.png'))
        parts[H:, H:] = load(os.path.join(art, f'sprite-bonus_object-{right}.png'))
        known = np.ones((N, N), bool)
        known[:H, H:] = False
        miss, whole = refit(src, pose, parts, known)
        # The whole figure from the picked picture alone, placed where the fit put the pieces:
        # pieces fitted on their own can sit a few pixels apart from it, and a top left taken
        # from a piece split his face down the middle (A04, 2026-12-03).
        fig = whole.copy()
        # Where the fitted lower pieces are empty (the can the game draws itself) stays empty,
        # and so does any pixel of the picture's magenta backdrop left at its edge.
        fig[H:, :][parts[H:, :, 3] == 0] = 0
        pink = (fig[..., 0] > 150) & (fig[..., 2] > 150) & (fig[..., 1] < fig[..., 0] - 60)
        fig[pink] = 0
        out = os.path.join(art, 'close', f'bartender-{pose}.png')
        Image.fromarray(fig.astype(np.uint8)).save(out)
        print(f'{pose}: {out} (the picked picture placed with {miss} pixels off the fitted pieces\' outline)')


if __name__ == '__main__':
    main()
