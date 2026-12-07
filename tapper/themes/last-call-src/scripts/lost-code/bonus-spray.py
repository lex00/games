"""bonus-spray: art/obj/spray-69.png, the drop at the can's mouth, and art/obj/blank.png, a clear picture.

Recovered from session 76824d30:
  spray-69  2026-11-24T05:36:42Z (Bash heredoc). The same command drew spray-68.png from a seeded random draw;
            that picture was replaced by blank.png ten minutes later and is not in the theme, so its lines are
            left out. spray-69 uses no random number.
  blank     2026-11-24T05:46:15Z (Bash heredoc, the fountain's command): one line.

Changed from the session's text: the two pictures are written to OUT (the session wrote art/obj/ of the working
theme); the print is left out. No input.
"""
import os
from PIL import Image, ImageDraw
S = int(os.environ.get('THEME_SCALE', '2'))  # the theme's scale; the pixel numbers below were written for 2
K = S // 2                                   # and are multiplied by K at another even scale
N = 32 * S
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
O=(38,24,18,255); FOAM=(255,250,235,255); BEER=(240,176,64,255); DEEP=(193,130,28,255); WHITE=(255,255,255,255)
# the single drop at the can's mouth, in the original's box (x 10 to 19, y 0 to 8)
im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im)
bx=lambda x0,y0,x1,y1: (x0*K,y0*K,x1*K+K-1,y1*K+K-1)   # a box of scale-2 pixels, both ends counted
for (x,y,s,col) in [(28,10,4,FOAM),(33,6,3,BEER),(25,5,2,FOAM),(31,13,2,DEEP),(36,11,2,FOAM),(23,12,2,BEER)]:
    d.ellipse(bx(x-s-1,y-s-1,x+s+1,y+s+1),fill=O)
for (x,y,s,col) in [(28,10,4,FOAM),(33,6,3,BEER),(25,5,2,FOAM),(31,13,2,DEEP),(36,11,2,FOAM),(23,12,2,BEER)]:
    d.ellipse(bx(x-s,y-s,x+s,y+s),fill=col)
im.save(OUT+'spray-69.png')
Image.new('RGBA',(N,N),(0,0,0,0)).save(OUT+'blank.png')
