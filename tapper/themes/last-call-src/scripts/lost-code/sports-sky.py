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

The scale (added 2026-12-07): THEME_SCALE, 2 when it is not set, which gives the bytes above. clouds.png takes
it whole, turf.png and backdrop.png up to 4, sky_plain.png not at all: it is one colour a row. The sky strip is
1920 by 300 of sky16.png for 512 by 80 game pixels, 3.75 pixels a game pixel, in large dithered pixels. Over 2 the
clouds are cut from sky-fine.png instead (the record sports-clouds-fine): the same strip with the same clouds at
the same places, asked for again smoothly painted from runway/samples/sky-strip-ref.png, which is B's sky.png as
a band of a wider sky (runway/sky_strip_ref.py). There the strip is rows 525 to 1125 of 3840 by 1648, 7.5 pixels a
game pixel, so it gives a scale of 8. C's and E's cloud steps read that strip brought to the scale, its blue
brought to sky_plain.png's row by row, with the rim a cloud is grown by K pixels wide. Over 2, turf.png and
backdrop.png are made from turf-fine.png in place of turf16.png (see the section before E), at 4 when the scale
is over 4: the fine turf holds 3.2 pixels a game pixel.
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
K=int(os.environ.get('THEME_SCALE','2'))//2     # the scale over 2: the clouds'
KT=min(K,2)                                     # and the turf's and the backdrop's: 4 at most
src=Image.open(R+'sky16.png').convert('RGB'); a=np.asarray(src).astype(int)
def to(im,size):
    """A piece of the sample brought to a size: down as the session did, up (a little, at scale 4) smoothly."""
    if K>1 and (size[0]>im.width or size[1]>im.height): return im.resize(size,Image.BICUBIC)
    return im.resize(size,Image.BOX)
def sky_at(K):
    strip=to(src.crop((0,150,1920,450)),(1024*K,160*K)).convert('RGBA')
    def cloud(box,k=1.0):
        x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; r,g,b=c[...,0],c[...,1],c[...,2]
        m=(r>150)|((r>110)&(g>170))
        im=Image.fromarray(np.dstack([c.astype(np.uint8),(m*255).astype(np.uint8)]),'RGBA')
        im=to(im,(round(im.width*1024/1920*k)*K,round(im.height*160/300*k)*K)); px=im.load()
        for y in range(im.height):
            for x in range(im.width):
                r_,g_,b_,al=px[x,y]; px[x,y]=(r_,g_,b_,255 if al>127 else 0)
        return im
    out=strip.copy()
    def put(c,x,y):
        L=Image.new('RGBA',out.size,(0,0,0,0)); L.paste(c,(x*K,y*K)); out.alpha_composite(L)
    put(cloud((960,1040,1300,1160)),-50,4)            # top left, half off the edge
    put(cloud((710,540,1060,670),0.6),618,92)         # a small one between the airship and the stands
    put(cloud((960,1040,1300,1160),0.7),236,2)        # a small high one left of the airship
    return out.convert('RGB')
sky_at(1).save(P+'sky.png')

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
if K>1:
    # the strip of sky-fine.png at the scale. Its blue is lighter than sky_plain's, which would show as a pale rim
    # round each cloud over the plain sky: each row is moved by the difference of the two rows' blues (the fine
    # row's median where no cloud is, the plain row's median), in full where a pixel is as dark as the sky and
    # less the lighter it is, so the clouds keep their white
    fine=np.asarray(Image.open(R+'sky-fine.png').convert('RGB').crop((0,525,3840,1125)).resize((1024*K,160*K),Image.BICUBIC)).astype(float)
    r,g,b=fine[...,0],fine[...,1],fine[...,2]
    cloud=(r>150)|((r>110)&(g>170))
    rows=np.arange(160*K); at=(np.arange(160)+0.5)*K-0.5
    want=np.stack([np.interp(rows,at,np.median(plain[...,c],axis=1)) for c in range(3)],axis=1)
    have=np.array([np.median(fine[y][~cloud[y]],axis=0) if (~cloud[y]).any() else [np.nan]*3 for y in rows])
    for c in range(3):
        ok=~np.isnan(have[:,c]); have[:,c]=np.interp(rows,rows[ok],have[ok,c])
    w=np.clip(1-(r-have[:,None,0])/(200-have[:,None,0]),0,1)
    sky=np.clip(np.rint(fine+w[...,None]*(want-have)[:,None,:]),0,255).astype(int)
m=cloud
for _ in range(K):
    c=m; m=c.copy(); m[1:]|=c[:-1]; m[:-1]|=c[1:]; m[:,1:]|=c[:,:-1]; m[:,:-1]|=c[:,1:]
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

# ---- over scale 2: the turf and the backdrop from the fine turf (added 2026-12-07)
# turf16.png was asked for with large pixels. turf-fine.png is the same field asked for again with fine detail
# (the record sports-turf-fine, its second result): the same crop, brought to the scale. It is 1638 across for 512
# game pixels, 3.2 a game pixel, so at 4 it is enlarged a quarter; the sky's rows are stretched to match.
if K>1:
    tf=Image.open(R+'turf-fine.png').convert('RGB').crop((141,0,141+1638,1280)).resize((1024*KT,800*KT),Image.BICUBIC)
    full=Image.new('RGB',(1024*KT,960*KT)); full.paste(tf,(0,160*KT)); full.paste(tf.crop((0,0,1024*KT,160*KT)),(0,0)); full.save(P+'turf.png')
    b=full.copy(); b.paste(Image.open(P+'sky_plain.png').convert('RGB').resize((1024*KT,160*KT),Image.BICUBIC),(0,0)); b.save(P+'backdrop.png')

# ---- E
for n in ('clouds',):
    im=Image.open(P+n+'.png').convert('RGBA')
    if im.height<960*K:
        t=Image.new('RGBA',(im.width,960*K),(0,0,0,0)); t.paste(im,(0,0)); t.save(P+n+'.png')
