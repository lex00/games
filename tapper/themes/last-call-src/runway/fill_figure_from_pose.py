"""Fill the holes the fit's key left in a whole figure's fitted parts from the approved pose picture.

    python3 runway/fill_figure_from_pose.py COPY_ROOT RUN [--apart=N] CELL...

fill_from_pose.py does this for a cell of one picture. A whole-figure cell (the dancers made in one picture,
the owner 2026-12-06: 'the space dancers seem to separate at their midsection. do they need to be drawn as one
sprite?') is fitted as several pictures, one a board sprite, at the places the cell's `parts` give in
RUN/sheets/sheets.json. Here the parts are laid together at those places, the approved picture
(RUN/poses/CELL/PICKED.png) is cut out by a flood of its background from the border only and its figure's box
is brought onto the laid figure's box. Where the two agree on the pixels both draw (else the cell is refused),
each clear pixel the pose draws takes the pose's colour, unless it is the background's colour and open to the
outside, and the parts are written back. --apart=N lets the drawn pixels differ by more than 60 (a figure the key left little of: AJ05, the
owner 2026-12-06: 'AJ05 is close to magenta so its being alpha'd'). Run runway/other_banks.py after it.
"""
import json
import os
import re
import sys
import tomllib

import numpy as np
from PIL import Image, ImageDraw



def load_sheets(run):
    """The run's sheets plan, each sheet with its cells: from sheets.json, or, where a sheet has none, from the pose
    pictures' [draws] in the order of their ids (the picture record, gameprinter issue 206)."""
    import glob
    import json
    import tomllib
    plan = json.load(open(os.path.join(run, 'sheets', 'sheets.json')))
    if all('cells' in s for s in plan['sheets']):
        return plan
    by_sheet = {}
    for f in sorted(glob.glob(os.path.join(run, 'poses', '*.toml'))):
        t = tomllib.load(open(f, 'rb'))
        d = dict(t.get('draws') or {})
        if d:
            sheet = d.pop('sheet')
            d['cell'] = t['id']
            by_sheet.setdefault(sheet, []).append(d)
    for s in plan['sheets']:
        s.setdefault('cells', sorted(by_sheet.get(s['id'], []), key=lambda c: c['cell']))
    return plan


def picked_of(record):
    """A pose record's picked picture: the approval's in a picture record (gp-pose 2), else its own field."""
    return (record.get('approved') or {}).get('picture') or (record.get('next') or {}).get('picked') or record.get('picked', '')

def box(mask):
    ys, xs = np.nonzero(mask)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def main():
    root, run, cells = sys.argv[1], sys.argv[2], [a for a in sys.argv[3:] if not a.startswith('--')]
    apart = max([int(a[8:]) for a in sys.argv[3:] if a.startswith('--apart=')] + [60])
    theme = os.path.join(root, 'theme')
    pics = {}
    for l in open(os.path.join(theme, 'art.txt')):
        m = re.match(r'pic (\S+) (art/\S+) (\d+) (\d+) (-?\d+) (-?\d+)', l)
        if m:
            pics[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6)))
    sheets = load_sheets(run)
    parts_of = {c['cell']: c['parts'] for s in sheets['sheets'] for c in s['cells'] if c.get('parts')}
    for l in open(os.path.join(theme, 'made-from.txt')):
        w = l.split()
        if len(w) == 4 and w[0] == 'cell':
            # a cell of one picture: the one part, at the figure's corner
            parts_of.setdefault(w[2], [{'picture': w[3], 'at': [0, 0]}])
    for cell in cells:
        picked = picked_of(tomllib.load(open(os.path.join(run, 'poses', cell + '.toml'), 'rb')))
        pose = Image.open(os.path.join(run, 'poses', cell, picked + '.png')).convert('RGB')
        laid = []
        for p in parts_of[cell]:
            f, w, h, ox, oy = pics[p['picture']]
            im = Image.open(os.path.join(theme, f)).convert('RGBA')
            k = im.width // w
            laid.append((f, im, k, (p['at'][0] + ox) * k, (p['at'][1] + oy) * k))
        x0 = min(l[3] for l in laid)
        y0 = min(l[4] for l in laid)
        W = max(l[3] + l[1].width for l in laid) - x0
        H = max(l[4] + l[1].height for l in laid) - y0
        whole = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for f, im, k, x, y in laid:
            whole.alpha_composite(im, (x - x0, y - y0))
        fit = np.asarray(whole).copy()
        solid = fit[..., 3] >= 128
        a = np.asarray(pose).astype(int)
        back = np.abs(a - a[2, 2]).sum(2) < 90
        big = Image.new('L', (pose.width + 2, pose.height + 2), 0)
        big.paste(Image.fromarray((~back * 255).astype('uint8')), (1, 1))
        ImageDraw.floodfill(big, (0, 0), 128)
        figure = np.asarray(big)[1:-1, 1:-1] != 128
        fb, pb = box(solid), box(figure)
        size = (fb[2] - fb[0], fb[3] - fb[1])
        cover = np.zeros((H, W), bool)
        small = np.zeros((H, W, 3), int)
        cover[fb[1]:fb[3], fb[0]:fb[2]] = np.asarray(
            Image.fromarray((figure * 255).astype('uint8')).crop(pb).resize(size, Image.BOX)) >= 128
        small[fb[1]:fb[3], fb[0]:fb[2]] = np.asarray(pose.crop(pb).resize(size, Image.BOX))
        both = solid & cover
        off = np.abs(small - fit[..., :3].astype(int)).sum(2)[both].mean() if both.any() else 999
        agree = both.sum() / max(1, solid.sum())
        if off > apart or agree < 0.9:
            print(f'{cell}: refused, the fitted figure is not the pose at its place (colours {off:.0f} apart, {agree:.0%} of it inside the pose)')
            continue
        fill = cover & ~solid & (np.abs(small - a[2, 2]).sum(2) >= 120)
        # a clear patch the filled figure closes round is skin of the background's colour, not background
        shut = Image.new('L', (W + 2, H + 2), 0)
        shut.paste(Image.fromarray(((solid | fill) * 255).astype('uint8')), (1, 1))
        ImageDraw.floodfill(shut, (0, 0), 128)
        fill |= cover & ~solid & (np.asarray(shut)[1:-1, 1:-1] == 0) & (np.abs(small - a[2, 2]).sum(2) >= 30)
        # a filled pixel stays only inside the figure: specks along its edge, the pose's soft rim against
        # its background, are dropped (fewer than 6 of its 8 neighbours drawn)
        for _ in range(4):
            drawn = np.pad(solid | fill, 1).astype(int)
            near = sum(drawn[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
                       for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy) != (0, 0))
            fill &= near >= 6
        fit[fill, :3] = small[fill]
        fit[fill, 3] = 255
        done = Image.fromarray(fit, 'RGBA')
        for f, im, k, x, y in laid:
            done.crop((x - x0, y - y0, x - x0 + im.width, y - y0 + im.height)).save(os.path.join(theme, f))
        print(f'{cell}: {int(fill.sum())} pixels filled from the pose in {len(laid)} parts (colours {off:.0f} apart, {agree:.0%} inside)')


if __name__ == '__main__':
    main()
