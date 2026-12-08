"""sports-props: things left on the ballpark's steps, pieces/sports/prop_cooler.png, prop_towel.png, prop_dog.png
and prop_hand.png.

Recovered from session 76824d30:
  towel   2026-11-24T17:32:01Z (Bash heredoc): drawn, no input
  cooler  2026-11-24T17:34:00Z (Bash heredoc): the third cell of samples/stand-props16.png at 0.13 of its size.
          That loop also wrote the boombox, jacket, popcorn and glove, which later commands replaced or which the
          theme does not draw; here it runs for the cooler alone
  hand    2026-11-24T17:35:39Z (Bash heredoc): the right part of samples/stand-props16b.png at 0.12. Its loop
          also wrote the boombox, popcorn and a duffel bag, left out for the same reason
  dog     2026-11-24T17:47:01Z (Bash heredoc): the right half of samples/pets16.png at 40 wide. Its loop also
          wrote the cat, left out

Changed from the session's text, and nothing else: the three samples are read from IN (runway/samples),
object16.py's down and paintings16.py's flood imported from the kept copies (see _lost.py), the four pictures
written to OUT (pieces/sports/ of the working theme); each loop is cut to the one picture named above; the two
paid calls at the heads of the hand's and the dog's commands, art.txt, the looks and the prints are left out.

The scale (added 2026-12-07): THEME_SCALE, 2 when it is not set, which gives the bytes above. TK is the scale over
2. The towel is worked out for each pixel of the picture from where it lies in the pixels of scale 2, so over 2
its lean and its fold step by one pixel of the picture, and its sunglasses go through sdraw.py's SDraw. The
cooler, the hand and the dog are brought down from their samples to TK times their size at 2: the samples hold
about 15 pixels a game pixel, more than a scale of 8 asks.
"""
import numpy as np
from PIL import Image
from sdraw import K as TK, SDraw
from _lost import IN, OUT, runway
runway()
from paintings16 import flood
from object16 import down
P=OUT

# ---- towel, 17:32:01Z
# the towel, drawn to hang down one stair: its right half lies on the upper tread, it folds over the step's edge
# (darker, in the riser's shade) and its left half lies on the tread below, 6 stage pixels lower
O=(38,24,18,255)
tw=Image.new('RGBA',(84*TK,44*TK),(0,0,0,0)); px=tw.load()
def stripe(x): return [(214,60,48),(246,232,200),(60,110,180),(246,232,200)][(x//7)%4]
FOLD0,FOLD1=38,48            # where the stair's edge and its shaded face cross the towel
for py in range(44*TK):
    for px_ in range(84*TK):
        if TK==1:
            x,y=px_,py
            drop=6 if x<FOLD0 else (6-(x-FOLD0)*6//(FOLD1-FOLD0) if x<FOLD1 else 0)
            yy=y-drop-4; xx=x-(y//3)                     # leaning with the stand's rows
        else:
            x,y=px_/TK,py/TK                             # this pixel's place in the pixels of scale 2
            drop=6 if x<FOLD0 else (6-(x-FOLD0)*6/(FOLD1-FOLD0) if x<FOLD1 else 0)
            yy=y-drop-4; xx=x-y/3
        if 2<=xx<78 and 0<=yy<26:
            c=stripe(int(yy)) ; f=0.62 if FOLD0<=x<FOLD1 else (0.9 if x<FOLD0 else 1.0)
            edge = xx<4 or xx>=76 or yy<2 or yy>=24
            px[px_,py]=O if edge else (int(c[0]*f),int(c[1]*f),int(c[2]*f),255)
d=SDraw(tw)
d.ellipse((56,14,63,20),fill=O); d.ellipse((66,14,73,20),fill=O); d.line((63,16,66,16),fill=O,width=2); d.ellipse((58,15,61,18),fill=(60,90,140,255)); d.ellipse((68,15,71,18),fill=(60,90,140,255))
tw.save(P+'prop_towel.png')

# ---- cooler, 17:34:00Z
a=np.asarray(Image.open(IN+'stand-props16.png').convert('RGB')).astype(int)
names=['towel','boombox','cooler','jacket','popcorn','glove']
K=0.13; sizes={}
for i,n in enumerate(names):
    if n!='cooler': continue
    c=a[(i//3)*640:(i//3+1)*640,(i%3)*640:(i%3+1)*640]
    r,g,b=c[...,0],c[...,1],c[...,2]
    mag=(r>170)&(b>150)&(g<120)&(r-g>90)
    h,w=mag.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
    solid=~flood(mag,rim)&~mag
    ys,xs=np.nonzero(solid); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    arr=np.dstack([c[y0:y1,x0:x1].astype(np.uint8),(solid[y0:y1,x0:x1]*255).astype(np.uint8)])
    ow,oh=max(2,round(arr.shape[1]*K)),max(2,round(arr.shape[0]*K))
    Image.fromarray(down(arr,ow*TK,oh*TK),'RGBA').save(f'{P}prop_{n}.png'); sizes[n]=(ow,oh)

# ---- hand, 17:35:39Z
def cell(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mag=(r>170)&(b>150)&(g<120)&(r-g>90)
    h,w=mag.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
    solid=~flood(mag,rim)&~mag
    ys,xs=np.nonzero(solid); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    return np.dstack([a[y0:y1,x0:x1].astype(np.uint8),(solid[y0:y1,x0:x1]*255).astype(np.uint8)])
b=np.asarray(Image.open(IN+'stand-props16b.png').convert('RGB')).astype(int)
parts={'hand':(cell(b[:, 1300:]),0.12)}
sizes={}
for n,(arr,k) in parts.items():
    ow,oh=max(2,round(arr.shape[1]*k)),max(2,round(arr.shape[0]*k))
    Image.fromarray(down(arr,ow*TK,oh*TK),'RGBA').save(f'{P}prop_{n}.png'); sizes[n]=(ow,oh)

# ---- dog, 17:47:01Z
b=np.asarray(Image.open(IN+'pets16.png').convert('RGB')).astype(int)
def cell(a):
    r,g,bb=a[...,0],a[...,1],a[...,2]
    mag=(r>170)&(bb>150)&(g<120)&(r-g>90)
    h,w=mag.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
    solid=~flood(mag,rim)&~mag
    ys,xs=np.nonzero(solid); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    return np.dstack([a[y0:y1,x0:x1].astype(np.uint8),(solid[y0:y1,x0:x1]*255).astype(np.uint8)])
sizes={}
for n,arr,wd in (('dog',cell(b[:, 960:]),40),):
    oh=round(arr.shape[0]*wd/arr.shape[1]); Image.fromarray(down(arr,wd*TK,oh*TK),'RGBA').save(f'{P}prop_{n}.png'); sizes[n]=(wd,oh)
