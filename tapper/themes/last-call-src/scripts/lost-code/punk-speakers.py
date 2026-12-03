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
"""
import numpy as np
from PIL import Image
from _lost import IN, OUT, runway
runway()
from paintings16 import flood
# ---- A
a=np.asarray(Image.open(IN+'speaker16.png').convert('RGB')).astype(int)
bg=np.median(a[:30,:30].reshape(-1,3),axis=0); near=np.abs(a-bg).sum(axis=2)<110
h,w=near.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
solid=~flood(near,rim); ys,xs=np.nonzero(solid); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; solid=solid[ys.min():ys.max()+1,xs.min():xs.max()+1]
GH=78; oh=GH*2; ow=round(a.shape[1]*oh/a.shape[0])
pre=np.dstack([a*solid[...,None],solid*255.0]); f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((ow,oh),Image.BOX))
al=f(pre[...,3])/255; o=np.zeros((oh,ow,4),np.uint8)
for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255)
o[...,3]=np.where(al>=0.5,255,0); sp=Image.fromarray(o,'RGBA')
steel=Image.open(IN+'steel.png').convert('RGBA')
for i,(bx0,by0,bx1,by1) in enumerate(((426,46,448,96),(474,158,496,208))):
    cx=(bx0+bx1)/2; gw=ow/2
    x0=int(min(bx0-2, cx-gw/2)); x0=min(x0,512-int(gw)-1); y0=by0-14
    x1=max(bx1+2,x0+int(gw)+1); y1=max(by1+8,y0+GH)
    pc=Image.new('RGBA',((x1-x0)*2,(y1-y0)*2),(0,0,0,0))
    pc.paste(steel.crop(((bx0-2)*2,(by0-2)*2,(bx1+2)*2,(by1+8)*2)),((bx0-2-x0)*2,(by0-2-y0)*2))
    pc.alpha_composite(sp,(0 if x0+gw<=512 else 0,0)); pc.save(f'{OUT}speaker{i}.png')
# ---- B
st=Image.open(IN+'steel.png').convert('RGB').load()
for i,(x0,y0) in enumerate(((420,32),(468,144))):
    im=Image.open(f'{OUT}speaker{i}.png').convert('RGBA'); px=im.load(); n=0
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a and r>150 and b>120 and g<110 and r-g>70: px[x,y]=st[x0*2+x,y0*2+y]+(255,); n+=1
    im.save(f'{OUT}speaker{i}.png')
