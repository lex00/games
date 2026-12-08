"""punk-sign: pieces/punk/sign.png, the sprayed tag on the punk bar's back wall.

Recovered from session 76824d30:
  A  2026-11-24T19:50:17Z (Bash heredoc)  samples/tag16.png keyed by its own backdrop colour and brought to 268 wide
  B  2026-11-24T19:51:28Z (Bash heredoc)  the wall's joints shown through the paint, in place

Changed from the session's text, and nothing else:
  - tag16.png is read from IN and object16.py's down imported from the kept copy (see _lost.py); sign.png is
    written to OUT, and B reads A's picture from OUT;
  - B read the sign's place from art.txt's rule, #+ room_at psign_at psignpic 21 16, so gx = 21 + 160 = 181 and
    gy = 16. The 16 is A's own y; the 21 was set between A and B, at 19:50:59Z, by a command that centred the
    sign on the back wall from the room listing (cells-screen_7121.txt, which is gone). The theme's art.txt has
    the same rule today. Here gx and gy are those two numbers and art.txt is not read;
  - the lines that edited art.txt, printed, or drew a look are left out.

Added 2026-12-07, for the theme's scale: THEME_SCALE (2 when it is not set, which runs the session's numbers as
they were). Over 2 the tag is brought down from the sample to that many times the size (the sample holds it
1855 wide, 13.8 pixels a game pixel), and the wall's joints are laid through it at the same places, their
edges on the larger picture's pixels.
"""
import numpy as np
from PIL import Image
from _lost import IN, OUT, runway
runway('tag16.png')
from paintings16 import flood
from object16 import down
from sdraw import K
# ---- A
a=np.asarray(Image.open(IN+'tag16.png').convert('RGB')).astype(int)
bg=np.median(a[:40,:40].reshape(-1,3),axis=0); d=np.abs(a-bg).sum(axis=2)
near=d<70
h,w=near.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
out=flood(near,rim)
solid=~out&~(d<26)           # the backdrop reached from the rim, and exact backdrop caught inside a letter
ys,xs=np.nonzero(solid); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
arr=np.dstack([a[y0:y1,x0:x1].astype(np.uint8),(solid[y0:y1,x0:x1]*255).astype(np.uint8)])
ow=268; oh=round(arr.shape[0]*ow/arr.shape[1])
ow,oh=ow*K,oh*K
o=down(arr,ow,oh)
# object16's pink clean-up would eat these letters, so this is its averaging without that step
pre=arr.astype(float); pre[...,:3]*=pre[...,3:4]/255
f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((ow,oh),Image.BOX))
al=f(pre[...,3])/255; o=np.zeros((oh,ow,4),np.uint8)
for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255)
o[...,3]=np.where(al>=0.5,255,0); o[o[...,3]==0]=0
Image.fromarray(o,'RGBA').save(OUT+'sign.png')
# ---- B
gx,gy=181,16
a=np.asarray(Image.open(OUT+'sign.png').convert('RGBA')).astype(float); h,w=a.shape[:2]
Y,X=np.mgrid[0:h,0:w]; Y=Y//K+gy*2; X=X//K+gx*2      # the pixel of scale 2 each pixel is in
row=Y//32; xo=X+(row%2)*32
mortar=(np.mod(Y,32)<2)|(np.mod(xo,64)<2); lit=(np.mod(Y,32)==2)
a[...,:3][mortar]*=0.80                      # the joints show through the paint, as on a sprayed wall
a[...,:3][lit&~mortar]=np.minimum(255,a[...,:3][lit&~mortar]*1.06)
Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(OUT+'sign.png')
