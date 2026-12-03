"""saloon-sign-left: pieces/saloon/sign_left.png, the saloon's sign made smaller and leant for the left wall.

Recovered from session 76824d30, 2026-11-24T04:55:27Z (Bash heredoc). The same command also took the 13th
painting's front view out of its leant picture (pieces/front/picture.png, since replaced by another script) and
edited art.txt: those lines are left out. Changed otherwise only in that sign.png is read from IN and
sign_left.png written to OUT (the session used pieces/saloon/ of the working theme).
"""
import os
from PIL import Image
import numpy as np
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
# the sign for the left wall: smaller, its right side higher as the saloon's painting hangs
sg=Image.open(IN+'sign.png').convert('RGBA').resize((160,124),Image.LANCZOS); a=np.asarray(sg); rise=48
out=np.zeros((124+rise,160,4),np.uint8)
for x in range(160):
    dy=int(round(rise*(1-x/159))); out[dy:dy+124,x]=a[:,x]
Image.fromarray(out,'RGBA').save(OUT+'sign_left.png')
