"""space-ship: pieces/space/ship.png, the ship at the top of the space bar, and ship_strip.png, the strip it flies on.

Recovered from session 76824d30:
  A  2026-11-24T22:04:06Z (Bash heredoc)  samples/ship16.png keyed by its own backdrop and brought to size
  B  2026-11-24T22:09:58Z (Bash heredoc, its first two lines)  the ship at (410, 0) of a clear strip 1344 wide

Changed from the session's text, and nothing else: ship16.png is read from IN (runway/samples), paintings16.py's
flood imported from the kept copy (see _lost.py), the two pictures written to OUT, and B reads A's from OUT; the
paid call that made ship16.png at the head of A's command, the lines that edited art.txt, the look and the
prints are left out. The rest of B's command drew the planets, the comet and the convoy: see space-traffic.py.

Also changed, 2026-12-07: it takes the theme's scale (THEME_SCALE, 2 when it is not set). The ship is cut from
the same part of the sample (about 19 pixels a game pixel) at its size of scale 2 times the scale over 2. The
strip scrolls and comes round at its own width, and a picture over 4096 pixels on a side is refused by some
phones, so the strip is made at the largest scale, not over the one asked for, that keeps it at or under 4096
wide (1344 at scale 2, so 4 when 8 is asked for), with the ship cut from the sample at that size.
"""
import numpy as np
from PIL import Image
from _lost import IN, OUT, runway
runway()
from paintings16 import flood
from sdraw import K
from rim import no_rim
# ---- A
a=np.asarray(Image.open(IN+'ship16.png').convert('RGB')).astype(int)
bg=np.median(a[:30,:30].reshape(-1,3),axis=0); near=np.abs(a-bg).sum(axis=2)<110
h,w=near.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
solid=~flood(near,rim); ys,xs=np.nonzero(solid); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; solid=solid[ys.min():ys.max()+1,xs.min():xs.max()+1]
GW=96; ow=GW*2; oh=round(a.shape[0]*ow/a.shape[1])
if oh>66*2: oh=132; ow=round(a.shape[1]*oh/a.shape[0])
if K>1: solid=no_rim(a,solid)       # the sample's violet edge, which scale 2 averages away (runway/rim.py)
pre=np.dstack([a*solid[...,None],solid*255.0])
def cut(k):
    # the ship at k times its size of scale 2
    w_,h_=ow*k,oh*k; f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((w_,h_),Image.BOX))
    al=f(pre[...,3])/255; o=np.zeros((h_,w_,4),np.uint8)
    for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255)
    o[...,3]=np.where(al>=0.5,255,0); return Image.fromarray(o,'RGBA')
cut(K).save(OUT+'ship.png')
# ---- B
P=OUT
KS=K
while 1344*KS>4096: KS//=2
ship=Image.open(P+'ship.png').convert('RGBA') if KS==K else cut(KS)
st=Image.new('RGBA',(1344*KS,ship.height),(0,0,0,0)); st.alpha_composite(ship,(410*KS,0)); st.save(P+'ship_strip.png')
