# cut.py: the eight punk guests' drinking fists past the seam, sprite-customer-24@K, cut from each guest's approved
# drinking pick as the theme's fit placed it (the run's filled sheet grid, the cell's rect, at the theme's scale 8),
# by area averaging: a pixel is opaque when half its footprint is figure, coloured by the mean of the figure in it.
# The same cut of the left half is checked against the theme's fitted head picture. No paid call; writes only under OUTDIR.
# Usage: python3 cut.py [OUTDIR [CELL...]]   (default: out/ and every guest below)
import json, os, sys
import numpy as np
from PIL import Image
R = os.path.expanduser('~/.gameprinter/work/theme-runs/tapper/last-call/poses/')
T = os.path.expanduser('~/Documents/checkouts/lex00/games/tapper/themes/last-call/theme/art/')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
SCALE = 8
GUESTS = [('greenmohawk', 'DX01', '85', 1), ('purplemohawk', 'DY01', '85', 3), ('goldpin', 'DT01', '8d', 0), ('redpin', 'DU01', '8d', 1),
          ('greyjacket', 'DV01', '95', 1), ('bluejacket', 'DW01', '95', 3), ('plummop', 'DR01', '9d', 0), ('redmop', 'DS01', '9d', 3),
          # the original-bank punk guests (2026-12-08, second pass)
          ('flattop', 'M01', '85', 0), ('safetypin', 'K01', '8d', 3), ('spikes', 'L01', '95', 0), ('mop', 'J01', '9d', 1)]

def fitted(cell):
    p = json.load(open(R + cell + '/frame.json'))['paste']
    x, y, w, h = p['rect']
    g = np.array(Image.open(p['sheet']).convert('RGB')).astype(np.float64)[y:y + h, x:x + w]
    key = (np.abs(g[:, :, 0] - 255) < 40) & (g[:, :, 1] < 60) & (np.abs(g[:, :, 2] - 255) < 40)
    fig = (~key).astype(np.float64)
    W, H = 64 * SCALE, 32 * SCALE
    out = np.zeros((H, W, 4), np.uint8)
    # area averaging: each output pixel covers a box of the cell; weights by overlap
    xs = np.linspace(0, w, W + 1); ys = np.linspace(0, h, H + 1)
    def weights(edges, n):
        m = np.zeros((len(edges) - 1, n))
        for i in range(len(edges) - 1):
            a, b = edges[i], edges[i + 1]
            for k in range(int(np.floor(a)), min(n, int(np.ceil(b)))):
                m[i, k] = max(0.0, min(b, k + 1) - max(a, k))
        return m
    Wx = weights(xs, w); Wy = weights(ys, h)
    area = np.outer(Wy.sum(1), Wx.sum(1))
    cov = Wy @ fig @ Wx.T
    opaque = cov / area >= 0.5
    for ch in range(3):
        s = Wy @ (g[:, :, ch] * fig) @ Wx.T
        out[:, :, ch] = np.clip(np.round(s / np.maximum(cov, 1e-9)), 0, 255)
    out[:, :, 3] = np.where(opaque, 255, 0)
    out[~opaque, :3] = 0
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1: OUT = os.path.abspath(sys.argv[1])
    only = set(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    for name, cell, head, bank in GUESTS:
        if only and cell not in only: continue
        c = fitted(cell)
        left, right = c[:, :256], c[:, 256:]
        theme = np.array(Image.open(f'{T}sprite-customer-{head}-bank{bank}.png').convert('RGBA'))
        a1, a2 = left[:, :, 3] > 0, theme[:, :, 3] > 0
        iou = (a1 & a2).sum() / max(1, (a1 | a2).sum())
        both = a1 & a2
        diff = np.abs(left[both][:, :3].astype(int) - theme[both][:, :3].astype(int)).mean() if both.any() else -1
        f = f'{OUT}/sprite-customer-24-with-{head}-bank{bank}.png'
        Image.fromarray(right, 'RGBA').save(f)
        bb = Image.fromarray(right, 'RGBA').getbbox()
        print(f'{name} {cell} head {head}@{bank}: left half against the theme head IoU {iou:.3f}, mean colour diff {diff:.1f}; '
              f'right half {int((right[:, :, 3] > 0).sum())} opaque px, box {bb}, wrote {os.path.basename(f)}')
