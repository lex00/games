"""tip: art/obj/tip-4d.png, the tip on the bar.

Recovered from session 76824d30:
  A  2026-11-24T06:31:24Z  python3 runway/object16.py tip16 W/tip-fit.png 54 30, then (Bash heredoc) the fit laid
                           at (2, 30) of a clear 64 by 64 picture
  B  2026-11-24T06:59:14Z  (Bash heredoc) colour raised and a dark line drawn round the shape, from a copy of A's
                           picture the command before it had made (tip-soft.png). That command, 06:59:06Z, drew a
                           2 pixel line; B replaced it eight seconds later, from the same copy.

Changed from the session's text: tip16.png is read from IN and object16.py run from the kept copy (see _lost.py);
tip-fit.png and tip-soft.png, which were in ~/.gameprinter/work/themes/last-call-floor, are written to OUT;
tip-4d.png is written to OUT; the lines that edited art.txt and drew a comparison sheet are left out.
"""
import os
from PIL import Image, ImageEnhance
S = int(os.environ.get('THEME_SCALE', '2'))  # the theme's scale; the pixel numbers below were written for 2
K = S // 2                                   # and are multiplied by K at another even scale
N = 32 * S
from _lost import OUT, runway, object16
runway('tip16.png')
W=OUT
# ---- A
object16('tip16', W+'tip-fit.png', str(54*K), str(30*K))
im=Image.new('RGBA',(N,N),(0,0,0,0)); im.alpha_composite(Image.open(W+'tip-fit.png').convert('RGBA'),(2*K,30*K)); im.save(W+'tip-soft.png')
# ---- B
src=Image.open(W+'tip-soft.png').convert('RGBA')
rgb=ImageEnhance.Contrast(ImageEnhance.Color(src.convert('RGB')).enhance(1.25)).enhance(1.2)
rgb=ImageEnhance.Brightness(rgb).enhance(1.08)
out=Image.merge('RGBA',(*rgb.split(),src.split()[3])); a=src.split()[3].load(); po=out.load()
O=(24,14,10,255)
solid=[[a[x,y]>0 for x in range(N)] for y in range(N)]
NEAR=[(dx*d,dy*d) for d in range(1,K+1) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))]   # the line is one scale-2 pixel wide each side of the edge
for y in range(N):
    for x in range(N):
        if not solid[y][x] and any(0<=x+dx<N and 0<=y+dy<N and solid[y+dy][x+dx] for dx,dy in NEAR): po[x,y]=O
        elif solid[y][x] and not all(0<=x+dx<N and 0<=y+dy<N and solid[y+dy][x+dx] for dx,dy in NEAR): po[x,y]=O
out.save(OUT+'tip-4d.png')
