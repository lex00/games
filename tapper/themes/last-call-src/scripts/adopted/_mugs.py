"""The mugs' part of runway/objects.py, as kept, run on the sample alone.

objects.py whole can't run: it names a work folder that is gone, and it measures each original sprite's box
from the lifted sprites (~/.gameprinter/work/assets/tapper@tapper/sprites.png) at run time. Only the box is
read there: the smallest box round the sprite's pixels in its 32 by 32, as x0, x1, y0, y1. BOX below is that
measure for the five sprites these pictures stand in for, taken once on 2026-12-02 with objects.py's own
box() from that file and written here as numbers, so no pixel of the original is read or kept.

The kept script's own lines are run, picked by their first words: fit() (a cut fitted into a box at the
theme's scale 2, bottom-aligned), the cutting of samples/objects.png into its 16 cells, and clear_handle().
The loop that saves the pictures and the turning of the empty mug for mug-10 are copied from it below with
box(code) read from BOX and the folder given.
"""
import os

import numpy as np
from PIL import Image

from _adopted import HERE, lay, sample

# The theme's scale (THEME_SCALE, 2 when not set). objects.py's lines read S and K from the scope they run in.
S = int(os.environ.get('THEME_SCALE', '2'))
K = S // 2

BOX = {0x0e: (9, 31, 0, 31), 0x16: (7, 31, 2, 31), 0x14: (2, 29, 0, 30), 0x17: (0, 22, 5, 31), 0x10: (2, 28, 4, 31)}
# the cell of the sheet, the sprite, mirrored (the board's glasses hold their handle on the left): objects.py's want
WANT = {'mug-0e': (2, 0x0e, True), 'mug-16': (3, 0x16, True), 'mug-14': (4, 0x14, True), 'mug-17': (5, 0x17, True)}


def kept_lines():
    lay()
    sample('objects.png')
    from build_lib import crop, load, objects, shrink
    src = open(os.path.join(HERE, 'kept', 'objects.py')).read().split('\n')

    def part(first, after):
        i = next(i for i, line in enumerate(src) if line.startswith(first))
        j = next(j for j, line in enumerate(src) if j > i and line.startswith(after))
        return '\n'.join(src[i:j])
    scope = {'S': S, 'K': K, 'np': np, 'Image': Image, 'load': load, 'objects': objects, 'shrink': shrink, 'crop': crop}
    exec(compile(part('def fit(', 'sprites = '), 'objects.py', 'exec'), scope)
    exec(compile(part('oa, om = load', 'want = {'), 'objects.py', 'exec'), scope)
    exec(compile(part('def clear_handle', 'for name, (k, code, flip)'), 'objects.py', 'exec'), scope)
    return scope


def mugs(names, folder):
    """objects.py's pictures of these names, written to folder as it wrote them (the empty mugs frosted)."""
    s = kept_lines()
    os.makedirs(folder, exist_ok=True)
    for name in names:
        if name == 'mug-10':
            continue
        k, code, flip = WANT[name]
        im = s['fit'](s['oa'], s['om'], s['obs'][k], BOX[code], flip)
        if name in ('mug-0e', 'mug-16', 'mug-17'):
            im = s['clear_handle'](im)
        im.save(f'{folder}/{name}.png')
    if 'mug-10' in names:
        # The glass in flight: the empty mug turned 45 degrees clockwise, in that sprite's own box (objects.py's lines)
        _e = Image.open(f'{folder}/mug-17.png').convert('RGBA')
        _e = _e.crop(_e.getbbox()).rotate(-45, expand=True, resample=Image.BICUBIC)
        _e = _e.crop(_e.getbbox())
        _b = BOX[0x10]; _bw, _bh = (_b[1] - _b[0] + 1) * S, (_b[3] - _b[2] + 1) * S
        _k = min(_bw / _e.width, _bh / _e.height)
        _e = _e.resize((round(_e.width * _k), round(_e.height * _k)), Image.LANCZOS)
        _o = Image.new('RGBA', (32 * S, 32 * S))
        _o.alpha_composite(_e, (_b[0] * S + (_bw - _e.width) // 2, _b[2] * S + (_bh - _e.height) // 2))
        _o.save(f'{folder}/mug-10.png')
