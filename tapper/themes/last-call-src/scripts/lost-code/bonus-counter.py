"""bonus-counter: the bonus room's counter pieces, 21 pictures of pieces/saloon.

Recovered from session 76824d30, three commands in the order they ran:
  A  2026-11-24T05:01:12Z (Bash heredoc)                 btop2, bfront, bside, bside_lip
  B  2026-11-24T05:08:35Z scratchpad bonus_edges.py, patched 05:08:44Z, last run 05:08:57Z with SHIFT=6
                                                         br185 to br18c, brr21_31, brr22_31, brr23_31, bgap, wall64, bwedge
  C  2026-11-24T05:23:52Z (Bash heredoc)                 bside_r, bside_lip_r, bwedge_r

Changed from the session's text, and nothing else:
  - every picture is read from the folder IN and written to the folder OUT, by its file name (the session read
    and wrote pieces/saloon/ of the working theme);
  - the lines that edited art.txt are left out (the rules are not this record's output);
  - in B, SHIFT is the 6 of the last run, the lines that removed old brr files and printed are left out, and
    the room listing cells-screen_bonus.txt (the tile codes of the original's screen, a file that is gone) is
    not read: PLACES and PATCHES below hold the one cell B drew each rail tile at and the three cells it
    patched. They were found by drawing every cell of rows 21 to 29 and matching the shipped pictures, so the
    places are the listing's, as far as these pictures show them.
t001.png and t01b.png must be the pictures as they were before 2026-11-24T06:55Z (commit 3fa388f): a later
command of the session rewrote both in place (see saloon-bar-tiles.py).

Changed on 2026-12-07 (the rooms at 8 pixels a game pixel):
  - It takes the theme's scale (THEME_SCALE, 2 when not set; see _saloon.py). Every number below is still the
    number of scale 2. A rule that asked of each pixel where it stands (kind, the gap, the wedges) asks it of
    the middle of each pixel of the larger picture, so the slants step by one of its pixels; a texture read by
    the piece's own pixel is read from the tile at the larger size; a box is K times as large.
  - Over 2 the top and the front as they were before are cut again from samples/materials.png by the kept
    build.py at twice the scale, and A's stretches are made from those with LANCZOS. The tall panel of bfront
    is 20 rows drawn over 116, which is about 1.8 times what the swatch holds at scale 8: it is soft up and
    down, sharp across.
  - The foot under the front (t01a) is the dark one of that same build at every scale, and bfront, br186,
    br189, br18a, br18b, br18c and brr23_31 are turned to mahogany as the last step (kept/mahogany.py), which
    runway/saloon_bar_mahogany.py did to the finished theme pictures on 2026-12-05. At scale 2 this gives the
    theme's pictures byte for byte, where the script before gave the dark ones (and, once the theme's t01a
    was red, a front whose foot was turned red twice).
  - The seam of bwedge: its two middle columns took the wall's column 15; over 2 the 2 * K middle columns
    take the wall's columns mirrored about the middle, which is the same rule and still reads the same
    mirrored.
"""
from PIL import Image

from _saloon import IN, K, OUT, at, before, cell, cut, fit, mahogany

C = 32 * K
_top, _front, _foot = before(('t001.png', 't01b.png'))

# ---- A, 05:01:12Z
P=IN
t001=_top; t01b=_front; t01a=cell(_foot); wall=fit(Image.open(P+'t007.png'))
BR=(60,34,20,255)
# the top's surface over two rows, its bright front edge last
top=Image.new('RGBA',(C,64*K)); top.paste(cut(t001,(0,0,32,17),(32,60)),(0,0)); top.paste(cut(t001,(0,17,32,18),(32,4)),(0,60*K)); top.save(OUT+'btop2.png')
# under it: the lip, its shadow, one tall panel, then the foot with the rail
f=Image.new('RGBA',(C,256*K),(0,0,0,0))
f.paste(cut(t001,(0,18,32,24),(32,20)),(0,0))
f.paste(cut(t001,(0,24,32,29),(32,12)),(0,20*K))
f.paste(cut(t01b,(0,0,32,6)),(0,32*K)); f.paste(cut(t01b,(0,6,32,26),(32,116)),(0,38*K)); f.paste(cut(t01b,(0,26,32,32)),(0,154*K))
f.paste(t01a,(0,160*K)); mahogany(f).save(OUT+'bfront.png')
# the wall beside the front, which is set in from the top's corners
def side(from_row):
    w=Image.new('RGBA',(C,C),(0,0,0,0)); px=w.load(); wp=wall.load()
    for y in range(from_row*K,C):
        for x in range(12*K):
            px[x,y]=wp[x,y] if x<10*K else BR
    return w
side(0).save(OUT+'bside.png'); side(20).save(OUT+'bside_lip.png')

# ---- B, bonus_edges.py as last run (SHIFT=6)
# Rebuilds the bonus room's edge pieces in the working theme: the two near rails, the floor's ends, the counter's ends.
t004 = fit(Image.open(P + 't004.png')).load(); wall = fit(Image.open(P + 't007.png')).load()
t001 = cell(_top).load(); t01b = cell(_front).load()
RED = ('br186', 'br189', 'br18a', 'br18b', 'br18c', 'brr23_31')      # the pieces whose dark wood is mahogany
def put(im, name): (mahogany(im) if name in RED else im).save(OUT + name + '.png')
BR = (60, 34, 20, 255); BRASS = (223, 194, 85, 255); BRASS2 = (167, 105, 15, 255); CLEAR = (0, 0, 0, 0)
PLACES = {0x185: (22, 0), 0x186: (22, 1), 0x187: (23, 0), 0x188: (24, 0), 0x189: (25, 0), 0x18a: (25, 1), 0x18b: (27, 0), 0x18c: (26, 0)}
PATCHES = [(21, 31), (22, 31), (23, 31)]
SHIFT = 6
def kind(X, Y):
    """What stands at a stage pixel of the screen's left side (X may be left of the screen)."""
    L2 = (Y - 728) / 2.0 - SHIFT; L1 = 44 - (Y - 704) / 2.0
    if Y < 703.5: return 'wall'          # row 704 from its edge: Y is a pixel's middle (see _saloon.at)
    e = max(L1, L2)
    if X >= e + 2: return 'floor'
    if X >= e: return 'border'
    if X >= L2: return 'wall'
    d = L2 - X
    if d < 22: return 'top'
    if d < 24: return 'border'
    if d < 28: return 'brass' if d < 26 else 'brass2'
    if d < 30: return 'border'
    return 'wood'
def paint(k, x, y, X, Y):
    """The colour for kind k at piece pixel x,y (its textures by the piece's own pixel, so a mirrored cell still joins)."""
    L2 = (Y - 728) / 2.0 - SHIFT
    return {'wall': CLEAR, 'floor': t004[x, y], 'border': BR, 'brass': BRASS, 'brass2': BRASS2,
            'top': t001[x, 4 * K + int(max(0, L2 - X) * K) % (12 * K)], 'wood': t01b[x, 8 * K + (y % (16 * K))]}[k]
for tl, (r, c) in sorted(PLACES.items()):
    im = Image.new('RGBA', (C, C)); px = im.load()
    for yy in range(C):
        for xx in range(C):
            X = c * 32 + at(xx); Y = r * 32 + at(yy)
            k = kind(X, Y); px[xx, yy] = paint(k, xx, yy, X, Y)
    put(im, 'br%03x' % tl)
# the right side: the same room mirrored one column in. Where a tile there stands for something else, a patch.
for r, c in PATCHES:
    true = tuple(kind(991 - (c * 32 + at(xx)), r * 32 + at(yy)) for yy in range(C) for xx in range(C))
    im = Image.new('RGBA', (C, C)); px = im.load()
    for yy in range(C):
        for xx in range(C):
            k = true[yy * C + xx]; X = 991 - (c * 32 + at(xx))
            px[xx, yy] = wall[xx, yy] if k == 'wall' else paint(k, xx, yy, X, r * 32 + at(yy))
    name = 'brr%d_%d' % (r, c); put(im, name)
# the strip behind the counter: its slanted ends, wall left clear
g = Image.new('RGBA', (C, C)); px = g.load()
for y in range(C):
    for x in range(C):
        e = 28 - at(y) * 0.4
        px[x, y] = t004[x, y] if at(x) >= e + 2 else (BR if at(x) >= e else CLEAR)
g.save(OUT + 'bgap.png')
# the wall for cells a mirrored tile stands in: two wall tiles side by side, laid from the screen's edge, never mirrored
w2 = Image.new('RGBA', (2 * C, C)); t7 = fit(Image.open(P + 't007.png')); w2.paste(t7, (0, 0)); w2.paste(t7, (C, 0)); w2.save(OUT + 'wall64.png')
# the wedge over each end of the counter's top: its seam drawn so it reads the same mirrored
w = Image.new('RGBA', (C, C), CLEAR); px = w.load()
for y in range(C):
    for x in range(C):
        # (x + y < 30 on whole numbers is x + y < 29.5 measured at the pixels' middles: the edge stays where it was)
        if at(x) + at(y) < 29.5: px[x, y] = wall[min(x, C - 1 - x), y] if 15 * K <= x < 17 * K else wall[x, y]
        elif at(x) + at(y) < 31.5: px[x, y] = BR
w.save(OUT + 'bwedge.png')

# ---- C, 05:23:52Z
wall=fit(Image.open(P+'t007.png')).load(); BR=(60,34,20,255)
# right side patches, never mirrored: the wall beside the counter's front and over its top's end, with the wall's own seams
side=Image.new('RGBA',(C,C),(0,0,0,0)); px=side.load()
for y in range(C):
    for x in range(20*K,C): px[x,y]=wall[x,y] if x>=22*K else BR
side.save(OUT+'bside_r.png')
lip=Image.new('RGBA',(C,C),(0,0,0,0)); px=lip.load()
for y in range(20*K,C):
    for x in range(20*K,C): px[x,y]=wall[x,y] if x>=22*K else BR
lip.save(OUT+'bside_lip_r.png')
wedge=Image.new('RGBA',(C,C),(0,0,0,0)); px=wedge.load()
for y in range(C):
    for x in range(C):
        m=31-at(x)
        if m+at(y)<29.5: px[x,y]=wall[x,y]
        elif m+at(y)<31.5: px[x,y]=BR
wedge.save(OUT+'bwedge_r.png')
