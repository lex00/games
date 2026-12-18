"""Fill the holes the fit's key left in a fitted picture from the approved pose picture itself.

    python3 runway/fill_from_pose.py COPY_ROOT RUN CELL...

The fit clears the magenta background by colour, and on a magenta-skinned figure it took skin with it: the
dancer's face had a hole in one frame, in all three colours (the owner, 2026-12-05: 'the dancers have a hole in
their faces on one frame, all3, in space bar'). For each cell given (one picture a cell, as made-from.txt's
`cell` line names it), the approved picture (RUN/poses/CELL/PICKED.png) is cut out by a flood of its background
colour from the border only, so skin of the background's colour inside the outline stays, and is brought down
to the fitted picture's size. Where the two agree on the pixels both draw (else the cell is refused: the fit
moved or scaled the figure), each clear pixel of the fitted picture that the pose draws takes the pose's
colour. Pixels the fit drew are left as they are. Run runway/other_banks.py after it.
"""
import os
import re
import sys
import tomllib

import numpy as np
from PIL import Image, ImageDraw


def main():
    root, run, cells = sys.argv[1], sys.argv[2], sys.argv[3:]
    theme = os.path.join(root, 'theme')
    files = {}
    for l in open(os.path.join(theme, 'art.txt')):
        m = re.match(r'pic (\S+) (art/\S+)', l)
        if m:
            files.setdefault(m.group(1), m.group(2))
    names = {}
    for l in open(os.path.join(theme, 'made-from.txt')):
        p = l.split()
        if len(p) == 4 and p[0] == 'cell':
            names[p[2]] = p[3]
    for cell in cells:
        rec = tomllib.load(open(os.path.join(run, 'poses', cell + '.toml'), 'rb'))
        # The picture record (gameprinter issue 206) keeps the approved picture in [approved].
        picked = (rec.get('approved') or {}).get('picture') or (rec.get('next') or {}).get('picked') or rec.get('picked', '')
        pose = Image.open(os.path.join(run, 'poses', cell, picked + '.png')).convert('RGB')
        path = os.path.join(theme, files[names[cell]])
        fit = np.asarray(Image.open(path).convert('RGBA')).copy()
        h, w = fit.shape[:2]
        a = np.asarray(pose).astype(int)
        back = np.abs(a - a[2, 2]).sum(2) < 90
        big = Image.new('L', (pose.width + 2, pose.height + 2), 0)
        big.paste(Image.fromarray((~back * 255).astype('uint8')), (1, 1))
        ImageDraw.floodfill(big, (0, 0), 128)
        figure = Image.fromarray(((np.asarray(big)[1:-1, 1:-1] != 128) * 255).astype('uint8'))
        cover = np.asarray(figure.resize((w, h), Image.BOX)) >= 128
        small = np.asarray(pose.resize((w, h), Image.BOX)).astype(int)
        solid = fit[..., 3] >= 128
        both = solid & cover
        off = np.abs(small - fit[..., :3].astype(int)).sum(2)[both].mean() if both.any() else 999
        agree = both.sum() / max(1, solid.sum())
        if off > 60 or agree < 0.9:
            print(f'{cell}: refused, the fitted picture is not the pose at its place (colours {off:.0f} apart, {agree:.0%} of it inside the pose)')
            continue
        # not a patch of the background the figure closes round (between an arm and the neck)
        fill = cover & ~solid & (np.abs(small - a[2, 2]).sum(2) >= 60)
        fit[fill, :3] = small[fill]
        fit[fill, 3] = 255
        Image.fromarray(fit, 'RGBA').save(path)
        print(f'{cell} {files[names[cell]]}: {int(fill.sum())} pixels filled from the pose (colours {off:.0f} apart, {agree:.0%} inside)')


if __name__ == '__main__':
    main()
