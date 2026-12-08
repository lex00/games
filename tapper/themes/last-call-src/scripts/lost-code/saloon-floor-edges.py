"""saloon-floor-edges: the first saloon's floor edges, 12 pictures of pieces/saloon.

Recovered from session 76824d30, in the order the commands ran:
  A  2026-11-24T04:04:49Z (Bash heredoc)  e011, e012, e013, e014 (the right edge)
  B  2026-11-24T04:05:24Z (Bash heredoc)  e024
     (04:05:48Z wrote e014 again by the same lines as A: nothing to add)
  C  2026-11-24T04:11:36Z (Bash heredoc)  fl027, fl05c, fl05d, fl062, fl063, fl02e (the left edge)
  D  2026-11-24T04:12:10Z (Bash heredoc)  fl027 again, its post rows
  E  2026-11-24T04:23:27Z (Bash heredoc)  ft02d
  F  2026-11-24T06:53:12Z (Bash heredoc)  the wall's pixels of the five e pictures made clear

Changed from the session's text, and nothing else:
  - pictures are read from IN and written to OUT by file name (the session used pieces/saloon/ of the working
    theme); D and F read the pictures A to C wrote from OUT;
  - the lines that edited art.txt, removed old files or printed are left out;
  - in C the room listing cells-screen_saloon.txt (the tile codes of the original's screen, a file that is
    gone) is not read. C drew each of six tile codes at the cells the listing has it at and held them to one
    shape. PLACES has one cell for each, found by drawing every cell of rows 7 to 29 and matching the shipped
    pictures: 0x27 at (22, 2), which D's own comment names; 0x5c and 0x5d at the first of the four and three
    cells that match; 0x62, 0x63 and 0x2e are whole floor tiles, which 641 cells give, so their cell here is
    only one of those.

Changed on 2026-12-07 (the rooms at 8 pixels a game pixel): it takes the theme's scale (THEME_SCALE, 2 when not
set; see _saloon.py). Every number below is still the number of scale 2. Each rule that asked of a pixel where
it stands asks it of the middle of each pixel of the larger picture, so the slanted edges step by one of its
pixels and the dark border is K times as thick; the floor and the wall are read from the theme's t004 and t007
at the size the theme holds them, brought to the cell's size at this scale if that differs.
"""
from PIL import Image

from _saloon import IN, K, OUT, at, fit

C = 32 * K
def opened(n): return fit(Image.open(IN + n))

# ---- A
t=opened('t004.png'); wall=opened('t007.png')
BR=(60,34,20,255)
# right edge: one straight line through the four edge tiles, 1 px across per 3 down, dark border 2 px
def edge(x_at_top, y_from=0):
    im=wall.copy(); px=im.load(); tp=t.load()
    for y in range(C):
        if at(y)<y_from-0.5: continue
        X=x_at_top+(at(y)-y_from)/3.0
        for x in range(C):
            if at(x)<X-2: px[x,y]=tp[x,y]
            elif at(x)<X: px[x,y]=BR
    return im
R={'e012':edge(16/3),'e011':edge(16),'e014':None,'e013':edge(0,16)}
# 014: floor all over, the line cuts its top right corner (x 26.67 at the top, out at row 16)
im=t.copy(); px=im.load(); wp=wall.load()
for y in range(C):
    X=80/3+at(y)/3.0
    for x in range(C):
        if at(x)>=X: px[x,y]=wp[x,y]
        elif at(x)>=X-2: px[x,y]=BR
R['e014']=im
for n,i in R.items(): i.save(OUT+f'{n}.png')

# ---- B
t=opened('t004.png'); tp=t.load(); BR=(60,34,20,255)
im=Image.new('RGBA',(C,C),(0,0,0,0)); px=im.load()
for y in range(16*K,C):
    X=(at(y)-16)/3.0
    for x in range(C):
        if at(x)<X-2: px[x,y]=tp[x,y]
        elif at(x)<X: px[x,y]=BR
im.save(OUT+'e024.png')

# ---- C
PLACES={0x27:(22,2),0x5c:(11,6),0x5d:(12,6),0x62:(7,7),0x63:(7,7),0x2e:(7,7)}
def row(Y):
    i=((Y+0.5)//2-160)//96; Y0=2*(160+96*i); P=2*(110-32*i); return P, Y-Y0
for tl in (0x27,0x5c,0x5d,0x62,0x63,0x2e):
    r,c=PLACES[tl]
    im=Image.new('RGBA',(C,C),(0,0,0,0)); px=im.load()
    for yy in range(C):
        P,d=row(r*32+at(yy))
        for xx in range(C):
            gx=c*32+at(xx)
            # A row or a column named by a whole number is that pixel of scale 2, from half a pixel before its
            # middle (so "d<28" is written d<27.5): the same test on whole numbers, and over scale 2 the limit
            # stays on the pixel's edge. The slant is measured at the middle and needs no such half.
            if d<27.5:                                # the post's rows
                if tl==0x27:
                    if d>=19.5 and P-0.5<=gx<P+1.5: px[xx,yy]=BR   # under the post's foot
                elif gx>=P-0.5: px[xx,yy]=tp[xx,yy]
            elif d<95.5:                              # the slant
                X=P-(d-28)/3.0
                if gx>=X+2: px[xx,yy]=tp[xx,yy]
                elif gx>=X: px[xx,yy]=BR
                elif d>=59.5 and gx>=P-32.5: px[xx,yy]=tp[xx,yy]   # behind the door leaf
            elif gx>=P-64.5: px[xx,yy]=tp[xx,yy]
    last=im
    last.save(OUT+f'fl{tl:03x}.png')

# ---- D
im=Image.open(OUT+'fl027.png').convert('RGBA'); px=im.load()
# cell (22,2): P=92, rows d = 0..31 of the level whose Y0 = 704
for yy in range(28*K):
    for xx in range(C):
        gx=64*K+xx
        if gx>=94*K: px[xx,yy]=tp[xx,yy]
        elif yy>=20*K and gx>=92*K: px[xx,yy]=BR
im.save(OUT+'fl027.png')

# ---- E
dark=(16,12,20,255)
t=opened('t004.png'); im=t.copy(); px=im.load()
for y in range(C):
    for x in range(C):
        if y<12*K or at(x) < 12-(at(y)-12)*0.5: px[x,y]=dark
im.save(OUT+'ft02d.png')

# ---- F
P=OUT
wall=opened('t007.png').load()
n=0
for e in ('e011','e012','e013','e014','e024'):
    im=Image.open(P+e+'.png').convert('RGBA'); px=im.load()
    for y in range(C):
        for x in range(C):
            if px[x,y]==wall[x,y]: px[x,y]=(0,0,0,0); n+=1
    im.save(P+e+'.png')
