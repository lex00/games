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
"""
import os
from PIL import Image
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'

# ---- A, 05:01:12Z
P=IN
t001=Image.open(P+'t001.png').convert('RGBA'); t01b=Image.open(P+'t01b.png').convert('RGBA'); t01a=Image.open(P+'t01a.png').convert('RGBA'); wall=Image.open(P+'t007.png').convert('RGBA')
BR=(60,34,20,255)
# the top's surface over two rows, its bright front edge last
top=Image.new('RGBA',(32,64)); top.paste(t001.crop((0,0,32,17)).resize((32,60),Image.NEAREST),(0,0)); top.paste(t001.crop((0,17,32,18)).resize((32,4),Image.NEAREST),(0,60)); top.save(OUT+'btop2.png')
# under it: the lip, its shadow, one tall panel, then the foot with the rail
f=Image.new('RGBA',(32,256),(0,0,0,0))
f.paste(t001.crop((0,18,32,24)).resize((32,20),Image.NEAREST),(0,0))
f.paste(t001.crop((0,24,32,29)).resize((32,12),Image.NEAREST),(0,20))
f.paste(t01b.crop((0,0,32,6)),(0,32)); f.paste(t01b.crop((0,6,32,26)).resize((32,116),Image.NEAREST),(0,38)); f.paste(t01b.crop((0,26,32,32)),(0,154))
f.paste(t01a,(0,160)); f.save(OUT+'bfront.png')
# the wall beside the front, which is set in from the top's corners
def side(from_row):
    w=Image.new('RGBA',(32,32),(0,0,0,0)); px=w.load(); wp=wall.load()
    for y in range(from_row,32):
        for x in range(12):
            px[x,y]=wp[x,y] if x<10 else BR
    return w
side(0).save(OUT+'bside.png'); side(20).save(OUT+'bside_lip.png')

# ---- B, bonus_edges.py as last run (SHIFT=6)
# Rebuilds the bonus room's edge pieces in the working theme: the two near rails, the floor's ends, the counter's ends.
t004 = Image.open(P + 't004.png').convert('RGBA').load(); wall = Image.open(P + 't007.png').convert('RGBA').load()
t001 = Image.open(P + 't001.png').convert('RGBA').load(); t01b = Image.open(P + 't01b.png').convert('RGBA').load()
BR = (60, 34, 20, 255); BRASS = (223, 194, 85, 255); BRASS2 = (167, 105, 15, 255); CLEAR = (0, 0, 0, 0)
PLACES = {0x185: (22, 0), 0x186: (22, 1), 0x187: (23, 0), 0x188: (24, 0), 0x189: (25, 0), 0x18a: (25, 1), 0x18b: (27, 0), 0x18c: (26, 0)}
PATCHES = [(21, 31), (22, 31), (23, 31)]
SHIFT = 6
def kind(X, Y):
    """What stands at a stage pixel of the screen's left side (X may be left of the screen)."""
    L2 = (Y - 728) / 2.0 - SHIFT; L1 = 44 - (Y - 704) / 2.0
    if Y < 704: return 'wall'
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
            'top': t001[x, 4 + int(max(0, L2 - X)) % 12], 'wood': t01b[x, 8 + (y % 16)]}[k]
for tl, (r, c) in sorted(PLACES.items()):
    im = Image.new('RGBA', (32, 32)); px = im.load()
    for yy in range(32):
        for xx in range(32):
            k = kind(c * 32 + xx, r * 32 + yy); px[xx, yy] = paint(k, xx, yy, c * 32 + xx, r * 32 + yy)
    im.save(OUT + 'br%03x.png' % tl)
# the right side: the same room mirrored one column in. Where a tile there stands for something else, a patch.
for r, c in PATCHES:
    true = tuple(kind(991 - (c * 32 + xx), r * 32 + yy) for yy in range(32) for xx in range(32))
    im = Image.new('RGBA', (32, 32)); px = im.load()
    for yy in range(32):
        for xx in range(32):
            k = true[yy * 32 + xx]; X = 991 - (c * 32 + xx)
            px[xx, yy] = wall[xx, yy] if k == 'wall' else paint(k, xx, yy, X, r * 32 + yy)
    name = 'brr%d_%d' % (r, c); im.save(OUT + name + '.png')
# the strip behind the counter: its slanted ends, wall left clear
g = Image.new('RGBA', (32, 32)); px = g.load()
for y in range(32):
    for x in range(32):
        e = 28 - y * 0.4
        px[x, y] = t004[x, y] if x >= e + 2 else (BR if x >= e else CLEAR)
g.save(OUT + 'bgap.png')
# the wall for cells a mirrored tile stands in: two wall tiles side by side, laid from the screen's edge, never mirrored
w2 = Image.new('RGBA', (64, 32)); t7 = Image.open(P + 't007.png').convert('RGBA'); w2.paste(t7, (0, 0)); w2.paste(t7, (32, 0)); w2.save(OUT + 'wall64.png')
# the wedge over each end of the counter's top: its seam drawn so it reads the same mirrored
w = Image.new('RGBA', (32, 32), CLEAR); px = w.load()
for y in range(32):
    for x in range(32):
        if x < 30 - y: px[x, y] = wall[15, y] if x in (15, 16) else wall[x, y]
        elif x < 32 - y: px[x, y] = BR
w.save(OUT + 'bwedge.png')

# ---- C, 05:23:52Z
wall=Image.open(P+'t007.png').convert('RGBA').load(); BR=(60,34,20,255)
# right side patches, never mirrored: the wall beside the counter's front and over its top's end, with the wall's own seams
side=Image.new('RGBA',(32,32),(0,0,0,0)); px=side.load()
for y in range(32):
    for x in range(20,32): px[x,y]=wall[x,y] if x>=22 else BR
side.save(OUT+'bside_r.png')
lip=Image.new('RGBA',(32,32),(0,0,0,0)); px=lip.load()
for y in range(20,32):
    for x in range(20,32): px[x,y]=wall[x,y] if x>=22 else BR
lip.save(OUT+'bside_lip_r.png')
wedge=Image.new('RGBA',(32,32),(0,0,0,0)); px=wedge.load()
for y in range(32):
    for x in range(32):
        m=31-x
        if m<30-y: px[x,y]=wall[x,y]
        elif m<32-y: px[x,y]=BR
wedge.save(OUT+'bwedge_r.png')
