"""saloon-sign-left: pieces/saloon/sign_left.png, the saloon's sign made smaller and leant for the left wall.

Recovered from session 76824d30, 2026-11-24T04:55:27Z (Bash heredoc). The same command also took the 13th
painting's front view out of its leant picture (pieces/front/picture.png, since replaced by another script) and
edited art.txt: those lines are left out. Changed otherwise only in that sign.png is read from IN and
sign_left.png written to OUT (the session used pieces/saloon/ of the working theme).

Changed on 2026-12-07 (the rooms at 8 pixels a game pixel): it takes the theme's scale (THEME_SCALE, 2 when not
set). K is the scale over 2: the sign is brought to 160 * K by 124 * K from the theme's sign.png at whatever
size the theme holds it, and the rise is 48 * K, stepping by one pixel of the larger picture.
"""
import os
from PIL import Image
import numpy as np
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
# the sign for the left wall: smaller, its right side higher as the saloon's painting hangs
K = int(os.environ.get('THEME_SCALE', '2')) // 2
W, H = 160 * K, 124 * K
sg=Image.open(IN+'sign.png').convert('RGBA').resize((W,H),Image.LANCZOS); a=np.asarray(sg); rise=48*K
out=np.zeros((H+rise,W,4),np.uint8)
for x in range(W):
    dy=int(round(rise*(1-x/(W-1)))); out[dy:dy+H,x]=a[:,x]
Image.fromarray(out,'RGBA').save(OUT+'sign_left.png')
