"""sports-sky: the ballpark's sky and field, pieces/sports/turf.png, sky_plain.png, clouds.png and backdrop.png.

Recovered from session 76824d30, in the order the commands ran:
  A  2026-11-24T07:19:57Z (Bash heredoc)  turf from samples/turf16.png (and a first sky.png, replaced by B)
  B  2026-11-24T07:28:15Z (Bash heredoc)  sky.png: the strip of samples/sky16.png with three of its clouds laid on.
                                          sky.png is not in the theme today: it is C's input
  C  2026-11-24T17:27:45Z (Bash heredoc)  sky_plain and clouds, split from sky.png
  D  2026-11-24T17:43:46Z (Bash heredoc)  backdrop: turf with sky_plain across its top
  E  2026-11-24T18:05:06Z (Bash heredoc)  clouds set on a clear canvas as tall as the screen

Changed from the session's text, and nothing else: sky16.png and turf16.png are read from IN (runway/samples),
every picture is written to OUT (pieces/sports/ of the working theme) and C, D and E read the earlier ones from
OUT; left out are A's first sky and its airship (see the record sports-blimp), B's mock of the room, which read
the kit's picture of the original's screen and a room listing for a look only, C's and E's airship strip,
art.txt and the prints. C's noise is a seeded draw, default_rng(3).
"""
import os
from collections import deque
from PIL import Image
import numpy as np
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
R=IN; P=OUT

# ---- A
t=Image.open(R+'turf16.png').convert('RGB'); t=t.crop((141,0,141+1638,1280)).resize((1024,800),Image.BOX)
full=Image.new('RGB',(1024,960)); full.paste(t,(0,160)); full.paste(t.crop((0,0,1024,160)),(0,0)); full.save(P+'turf.png')

# ---- B
src=Image.open(R+'sky16.png').convert('RGB'); a=np.asarray(src).astype(int)
strip=src.crop((0,150,1920,450)).resize((1024,160),Image.BOX).convert('RGBA')
def cloud(box,k=1.0):
    x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; r,g,b=c[...,0],c[...,1],c[...,2]
    m=(r>150)|((r>110)&(g>170))
    im=Image.fromarray(np.dstack([c.astype(np.uint8),(m*255).astype(np.uint8)]),'RGBA')
    im=im.resize((round(im.width*1024/1920*k),round(im.height*160/300*k)),Image.BOX); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r_,g_,b_,al=px[x,y]; px[x,y]=(r_,g_,b_,255 if al>127 else 0)
    return im
out=strip.copy()
def put(c,x,y):
    L=Image.new('RGBA',out.size,(0,0,0,0)); L.paste(c,(x,y)); out.alpha_composite(L)
put(cloud((960,1040,1300,1160)),-50,4)            # top left, half off the edge
put(cloud((710,540,1060,670),0.6),618,92)         # a small one between the airship and the stands
put(cloud((960,1040,1300,1160),0.7),236,2)        # a small high one left of the airship
out.convert('RGB').save(P+'sky.png')

# ---- C
sky=np.asarray(Image.open(P+'sky.png').convert('RGB')).astype(int)
r,g,b=sky[...,0],sky[...,1],sky[...,2]
cloud=(r>150)|((r>110)&(g>170))
# the sky with no clouds: each row's own blue, taken from its cloudless pixels
plain=sky.copy()
for y in range(sky.shape[0]):
    row=sky[y][~cloud[y]]; plain[y,:]=np.median(row,axis=0) if len(row) else plain[y-1,0]
rng=np.random.default_rng(3); plain=np.clip(plain+rng.integers(-2,3,plain.shape),0,255)
Image.fromarray(plain.astype(np.uint8),'RGB').save(P+'sky_plain.png')
# the clouds alone, on clear: grown a pixel so each keeps its pale underside
m=cloud.copy(); m[1:]|=cloud[:-1]; m[:-1]|=cloud[1:]; m[:,1:]|=cloud[:,:-1]; m[:,:-1]|=cloud[:,1:]
rgba=np.dstack([sky.astype(np.uint8),(m*255).astype(np.uint8)])
# none may straddle the picture's sides, so the wrap has no cut cloud: clear a cloud that touches an edge
seen=np.zeros(m.shape,bool)
for sx in (0,m.shape[1]-1):
    for sy in range(m.shape[0]):
        if m[sy,sx] and not seen[sy,sx]:
            q=deque([(sy,sx)]); seen[sy,sx]=True
            while q:
                y,x=q.popleft(); rgba[y,x,3]=0
                for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    yy,xx=y+dy,x+dx
                    if 0<=yy<m.shape[0] and 0<=xx<m.shape[1] and m[yy,xx] and not seen[yy,xx]: seen[yy,xx]=True; q.append((yy,xx))
Image.fromarray(rgba,'RGBA').save(P+'clouds.png')

# ---- D
turf=Image.open(P+'turf.png').convert('RGB'); b=turf.copy(); b.paste(Image.open(P+'sky_plain.png').convert('RGB'),(0,0)); b.save(P+'backdrop.png')

# ---- E
for n in ('clouds',):
    im=Image.open(P+n+'.png').convert('RGBA')
    if im.height<960:
        t=Image.new('RGBA',(im.width,960),(0,0,0,0)); t.paste(im,(0,0)); t.save(P+n+'.png')
