"""bonus-fountain: the bonus round's foam fountain at seven heights, art/obj/fountain-1.png to fountain-7.png.

Recovered from session 76824d30:
  A  2026-11-24T05:46:15Z (Bash heredoc)  samples/fountain16.png keyed and brought down to seven sizes
  B  2026-11-24T05:46:35Z (Bash heredoc)  the backdrop's pink left on an edge cleared, in place

Changed from the session's text, and nothing else:
  - fountain16.png is read from IN (the session read runway/samples/fountain16.png) and the seven pictures are
    written to OUT (art/obj/ of the working theme); B reads A's pictures from OUT;
  - A imported flood from runway/paintings16.py: the function is copied here from the kept script, lines 26
    to 42, so this file runs alone;
  - A's lines that wrote art.txt's timed lines, and blank.png (see bonus-spray.py), are left out, with the prints.
"""
import os
from collections import deque
import numpy as np
from PIL import Image
S = int(os.environ.get('THEME_SCALE', '2'))  # the theme's scale; the pixel numbers below were written for 2
K = S // 2                                   # and are multiplied by K at another even scale
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'

# from runway/paintings16.py
def flood(ok, seeds):
    h, w = ok.shape
    seen = np.zeros((h, w), bool)
    q = deque()
    for y, x in seeds:
        if ok[y, x] and not seen[y, x]:
            seen[y, x] = True
            q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and ok[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                q.append((yy, xx))
    return seen

# ---- A
a=np.asarray(Image.open(IN+'fountain16.png').convert('RGB')).astype(int)
h,w=a.shape[:2]; r,g,b=a[...,0],a[...,1],a[...,2]
mag=(r>170)&(b>150)&(g<120)&(r-g>90)
rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
out=flood(mag,rim)
solid=~out
# magenta caught inside the foam's curls goes too, and a rim of it left on the edge
solid&=~mag
ys,xs=np.nonzero(solid); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
rgba=np.dstack([a[y0:y1,x0:x1].astype(np.uint8),(solid[y0:y1,x0:x1]*255).astype(np.uint8)])
FW,FH=rgba.shape[1],rgba.shape[0]
def down(ow,oh):
    pre=rgba.astype(np.float64); pre[...,:3]*=pre[...,3:4]/255.0
    f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((ow,oh),Image.BOX))
    al=f(pre[...,3])/255.0; o=np.zeros((oh,ow,4),np.uint8)
    for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255).astype(np.uint8)
    o[...,3]=np.where(al>=0.5,255,0); o[o[...,3]==0]=0
    return Image.fromarray(o,'RGBA')
FULL=182                                  # game pixels from the can's mouth to under the ceiling
heights=[34,60,84,108,132,158,FULL]
for i,hh in enumerate(heights):
    ww=max(2,int(round(hh*FW/FH)))
    down(ww*S,hh*S).save(OUT+f'fountain-{i+1}.png')

# ---- B
n=0
for i in range(1,8):
    im=Image.open(OUT+f'fountain-{i}.png').convert('RGBA'); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a and b>g+25 and r>g+40: px[x,y]=(0,0,0,0); n+=1      # the backdrop's pink left on an edge
    im.save(OUT+f'fountain-{i}.png')
