"""punk-posters: the punk room's long window on the left wall (pieces/punk/posters.png, 136 by 648 at scale 2). Output
posters.png.

The file's name is from its first hour. runway/posters.py laid two gig posters and then one tall banner
(samples/banner16.png) in the window's frame, 136 by 612; that is the script kept in runway/. Nine minutes
after the banner the same session (76824d30, claude1, project -Users-alex-Documents-checkouts-lex00-gameprinter)
put a window there instead, by two inline commands, and that is the picture that landed (games commit 2958633):

- 2026-11-24T20:09:53Z: samples/window16.png (gpt_image_2, 1280:1920, medium, 5 credits, task aa9adddc, the
  words of prompts/window16.txt, made by gen.py at 20:09:12Z, a script taken out on 2026-12-17) cut from its backdrop, brought to 128 by 572 with
  Pillow's BOX resize and laid at 0,16 on the piece: posters.py's own steel mask under it.
- 2026-11-24T21:56:34Z: the piece made 648 high, and steel painted on 64 more pixels of it.

The first command's text is kept below as it was, with these changes and no other:

- The sample and steel.png are read from the step's inputs and the picture is written to the working folder.
  The session read runway/samples/window16.png and repo/theme/pieces/punk/steel.png and wrote the theme, and a
  preview sheet beside the board's screen, which is left out.
- The window's box. The session measured it from refs/window-crop.png, a cut of the board's own screen, which
  was never in a repo and is not read here. It printed the four numbers it got, `window box game 0.0 64.0 32.0
  318.0`, and they are written below as numbers: where the board's window is, in game pixels. From the
  original: that box.
- The steel. Both commands painted the wall's steel wherever the board's two screens of this room have a pixel
  that is not wall grey, inside the band the window leans in (posters.py's window_mask, and the second
  command's rows 300 to 347 left of x 10), so that nothing of the board's window shows beside ours. The
  screens are the original's and are not read here. STEEL says what stands in for the mask:
    band   every pixel of that band, and of that second box, that the window does not cover: the same two
           shapes with the test of the board's pixel left out, by the session's own numbers. Every pixel the
           shipped file has steel on is in it, and more.
    none   no steel: the window alone.
  Neither gives the shipped file. The record's note has the counts.

The second command's change of size is the canvas's height here, 648.

Added 2026-12-07, for the theme's scale: THEME_SCALE (2 when it is not set, which runs the numbers above as they
were). Over 2 the window is brought down to that many times the size from samples/window-fine.png (window16.png
holds it 426 by 1763, 6.2 to 6.7 pixels a game pixel, in large pixels; window-fine.png is the same window asked
for again the same day, smoothly painted and about 8.4 pixels a game pixel), the band is the same game pixels, and
steel.png is taken at whatever size it is given: when it is not the full screen at this script's scale it is
first brought to that size with Pillow's BILINEAR resize. Over 2 the thin rim of the backdrop's magenta round the
window is made grey (unpink).
"""
import os

import numpy as np
from PIL import Image

from _adopted import IN, OUT

from paintings16 import flood  # noqa: E402
from sdraw import K  # noqa: E402

M = 2 * K                                   # pixels a game pixel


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


X0, Y0, X1, Y1 = 0, 24, 68, 348            # the piece's box, game pixels (posters.py's, with the second command's 348)
HIGH = 124                                  # the band's height at any column (posters.py)


def top(x):
    return 32 + 3 * (60 - x)


def band_mask():
    """posters.py's window_mask and the second command's box, with no board pixel tested: by game pixel."""
    m = np.zeros((Y1 - Y0, X1 - X0), bool)
    for y in range(Y0, 330):
        for x in range(X0, min(X1, 64)):
            if top(x) - 3 <= y <= top(x) + HIGH + 6:
                m[y - Y0, x - X0] = True
    m[300 - Y0:348 - Y0, 0:10] = True
    return m


gx0, gx1, gy0, gy1 = 0.0, 64.0, 32.0, 318.0
# over scale 2 the window is cut from window-fine.png, the same window asked for again with fine detail (the record
# punk-window-fine, its first result, which was sent window16.png as the shape to keep): it holds the window 2399
# pixels tall for 286 game pixels, 8.4 a game pixel, so it gives a scale of 8
a=np.asarray(Image.open(os.path.join(IN, 'window-fine.png' if K>1 else 'window16.png')).convert('RGB')).astype(int)
bg=np.median(a[:30,:30].reshape(-1,3),axis=0); near=np.abs(a-bg).sum(axis=2)<110
h,w=near.shape; rim=[(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)]
solid=~flood(near,rim); ys,xs=np.nonzero(solid); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; solid=solid[ys.min():ys.max()+1,xs.min():xs.max()+1]
ow,oh=round((gx1-gx0)*M),round((gy1-gy0)*M)
pre=np.dstack([a*solid[...,None],solid*255.0]); f=lambda ch: np.asarray(Image.fromarray(ch.astype(np.float32),'F').resize((ow,oh),Image.BOX))
al=f(pre[...,3])/255; o=np.zeros((oh,ow,4),np.uint8)
for c in range(3): o[...,c]=np.clip(np.where(al>0,f(pre[...,c])/np.maximum(al,1e-6),0),0,255)
o[...,3]=np.where(al>=0.5,255,0)
if K>1: unpink(o)
W_,H_=(X1-X0)*M,(Y1-Y0)*M
piece=np.zeros((H_,W_,4),np.uint8)
if os.environ.get('STEEL', 'band') == 'band':
    steel=Image.open(os.path.join(IN, 'steel.png')).convert('RGB')
    if steel.size!=(1024*K,960*K): steel=steel.resize((1024*K,960*K),Image.BILINEAR)
    steel=np.asarray(steel)
    m=np.repeat(np.repeat(band_mask(),M,axis=0),M,axis=1); piece[...,:3][m]=steel[Y0*M:Y1*M,X0*M:X1*M][m]; piece[...,3][m]=255
im=Image.fromarray(piece,'RGBA'); im.alpha_composite(Image.fromarray(o,'RGBA'),(round((gx0-X0)*M),round((gy0-Y0)*M))); im.save(os.path.join(OUT, 'posters.png'))
