"""punk-speakers: pieces/punk/speaker0.png and speaker1.png, the two horn loudspeakers on the punk bar's right wall.

Recovered from session 76824d30:
  A  2026-11-24T20:22:53Z (Bash heredoc)  samples/speaker16.png keyed by its own backdrop and brought to 78 game
                                          pixels high, laid over a piece of the wall's steel
  B  2026-11-24T20:23:33Z (Bash heredoc)  the backdrop's pink left in the cabinet made wall, in place

The two boxes of the board's own speakers, (426,46,448,96) and (474,158,496,208), are numbers typed in A; no
picture of the original is read for these two pictures. (A also opened the kit's screen_78a1.png, for a look
it saved to a work folder: those lines are left out.)

Changed from the session's text, and nothing else: speaker16.png and steel.png are read from IN (runway/samples
and pieces/punk of the working theme), paintings16.py's flood imported from the kept copy (see _lost.py), the
two pictures written to OUT, and B reads A's from OUT; the paid call that made speaker16.png at the head of A's
command, the lines that edited art.txt, the look and the prints are left out.

Added 2026-12-07, for the theme's scale: THEME_SCALE (2 when it is not set, which runs the session's numbers as
they were). Over 2 the speaker is brought down from the sample to that many times the size (the sample holds
it 1798 high, 23 pixels a game pixel) and every place and box is multiplied. steel.png is taken at whatever
size it is given: when it is not the full screen at this script's scale it is first brought to that size with
Pillow's BILINEAR resize, as the page enlarges the wall itself, so the steel behind the speaker is no sharper
than the wall's own file. Over 2 the thin rim of the backdrop's magenta round the speaker is made grey (unpink).
"""
import os
import numpy as np
from PIL import Image
from _lost import IN, OUT, runway
runway()
from paintings16 import flood
from sdraw import K

def unpink(o, hole=None):
    """Over scale 2 only: the backdrop's magenta left in the object's own edge pixels (a thin dark purple rim that
    scale 2 is too coarse to show as one) is taken out, each such pixel within K - 1 of the edge made grey at its
    green value, which is the dark of the outline it is part of. hole: pixels that count as outside too."""
    al=o[...,3]>0; out=~al if hole is None else ~al|hole; near=out.copy()
    for _ in range(K-1):
        n=near.copy(); n[1:]|=near[:-1]; n[:-1]|=near[1:]; n[:,1:]|=near[:,:-1]; n[:,:-1]|=near[:,1:]; near=n
    r,g,b=(o[...,c].astype(int) for c in range(3))
    m=al&~out&near&(r-g>30)&(b-g>25)
    o[...,0][m]=o[...,1][m]; o[...,2][m]=o[...,1][m]

# ---- A
a=np.asarray(Image.open(IN+'speaker16.png').convert('RGB')).astype(int)
bg=np.median(a[:30,:30].reshape(-1,3),axis=0); near=np.abs(a-bg).sum(axis=2)<110
h,w=near.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
solid=~flood(near,rim); ys,xs=np.nonzero(solid); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; solid=solid[ys.min():ys.max()+1,xs.min():xs.max()+1]
GH=78; oh=GH*2; ow=round(a.shape[1]*oh/a.shape[0]); ow,oh=ow*K,oh*K
pre=np.dstack([a*solid[...,None],solid*255.0]); f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((ow,oh),Image.BOX))
al=f(pre[...,3])/255; o=np.zeros((oh,ow,4),np.uint8)
for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255)
o[...,3]=np.where(al>=0.5,255,0)
if K>1:
    r_,g_,b_=(o[...,c].astype(int) for c in range(3)); unpink(o,(r_>150)&(b_>120)&(g_<110)&(r_-g_>70))
sp=Image.fromarray(o,'RGBA')
steel=Image.open(IN+'steel.png').convert('RGBA')
if steel.size!=(1024*K,960*K): steel=steel.resize((1024*K,960*K),Image.BILINEAR)
steel.convert('RGB').save(OUT+'_steel.png')      # the steel at this scale, for B
M=2*K                                              # pixels a game pixel
for i,(bx0,by0,bx1,by1) in enumerate(((426,46,448,96),(474,158,496,208))):
    cx=(bx0+bx1)/2; gw=ow/M
    x0=int(min(bx0-2, cx-gw/2)); x0=min(x0,512-int(gw)-1); y0=by0-14
    x1=max(bx1+2,x0+int(gw)+1); y1=max(by1+8,y0+GH)
    pc=Image.new('RGBA',((x1-x0)*M,(y1-y0)*M),(0,0,0,0))
    pc.paste(steel.crop(((bx0-2)*M,(by0-2)*M,(bx1+2)*M,(by1+8)*M)),((bx0-2-x0)*M,(by0-2-y0)*M))
    pc.alpha_composite(sp,(0 if x0+gw<=512 else 0,0)); pc.save(f'{OUT}speaker{i}.png')
# ---- B
st=Image.open(OUT+'_steel.png').convert('RGB').load()
for i,(x0,y0) in enumerate(((420,32),(468,144))):
    im=Image.open(f'{OUT}speaker{i}.png').convert('RGBA'); px=im.load(); n=0
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a and r>150 and b>120 and g<110 and r-g>70: px[x,y]=st[x0*M+x,y0*M+y]+(255,); n+=1
    im.save(f'{OUT}speaker{i}.png')
os.remove(OUT+'_steel.png')
