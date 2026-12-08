"""sports-props-made: pieces/sports/prop_keys.png, prop_mugs.png and prop_mugtrio.png, on the ballpark's steps.

Recovered from session 76824d30:
  mugtrio  2026-11-24T17:44:15Z (Bash heredoc): art/obj/mug-0e.png at 0.52, three in a line
  keys     2026-11-24T17:44:48Z (Bash heredoc): drawn, no input
  mugs     2026-11-24T17:46:10Z (Bash heredoc): art/obj/mug-17.png at 0.62, a pair. It replaced a pair a command
           of 17:36:11Z had made

Changed from the session's text, and nothing else: mug-0e.png and mug-17.png are read from IN (art/obj/ of the
working theme) and the three pictures written to OUT (pieces/sports/); art.txt, the look and the prints are
left out.

The scale (added 2026-12-07): THEME_SCALE, 2 when it is not set, which gives the bytes above. TK is the scale over
2. The two mugs are the theme's own (art/obj/mug-0e.png and mug-17.png, 64 by 64 at scale 2), read at whatever
scale the theme has them: each is brought from its own pixels to TK times the size it had here at 2, so with the
theme's mugs at 8 the mugs here hold a scale of 8. The keys go through sdraw.py's SDraw.
"""
import os
from PIL import Image
from sdraw import K as TK, SDraw
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT

# ---- mugtrio
m=Image.open(IN+'mug-0e.png').convert('RGBA'); MK=m.width//64; m=m.crop(m.getbbox())   # MK: the mug's pixels to a pixel of scale 2
mw,mh=(m.width,m.height) if MK==1 else (m.width/MK,m.height/MK)
s=m.resize((round(mw*0.52)*TK,round(mh*0.52)*TK),Image.BOX); px=s.load()
for y in range(s.height):
    for x in range(s.width):
        r,g,b,a=px[x,y]; px[x,y]=(r,g,b,255 if a>=110 else 0)
# three in a line down one step: each 18 lower and 6 right of the last, as the steps lean, the nearest drawn last
trio=Image.new('RGBA',(s.width+12*TK,s.height+36*TK),(0,0,0,0))
for i in range(3): trio.alpha_composite(s,(6*i*TK,18*i*TK))
trio.save(P+'prop_mugtrio.png'); w,h=trio.size

# ---- keys
O=(38,24,18,255); B=(232,190,80,255); BH=(255,236,150,255); BD=(150,96,20,255); S=(204,210,222,255); SD=(128,134,150,255); R=(214,60,48,255)
im=Image.new('RGBA',(36*TK,26*TK),(0,0,0,0)); d=SDraw(im)
# the ring
d.ellipse((2,2,15,15),outline=O,width=4); d.ellipse((4,4,13,13),outline=S,width=2); d.arc((4,4,13,13),200,300,fill=(250,252,255,255),width=1)
def key(x0,y0,x1,y1,col,hi):
    d.line((x0,y0,x1,y1),fill=O,width=5); d.line((x0,y0,x1,y1),fill=col,width=3); d.line((x0,y0-1,x1,y1-1),fill=hi,width=1)
    # its teeth, near the tip
    for t in (0.62,0.8):
        tx,ty=x0+(x1-x0)*t,y0+(y1-y0)*t
        d.rectangle((tx,ty+1,tx+2,ty+4),fill=O); d.rectangle((tx,ty+1,tx+1,ty+3),fill=col)
key(12,11,31,8,B,BH); key(11,13,29,19,S,(250,252,255,255)); key(9,14,22,23,B,BH)
# a little red tag on the ring
d.rounded_rectangle((0,13,8,22),radius=2,fill=O); d.rounded_rectangle((1,14,7,21),radius=1,fill=R); d.point((3,16),fill=(250,238,206,255))
im.save(P+'prop_keys.png'); w,h=im.size

# ---- mugs
m=Image.open(IN+'mug-17.png').convert('RGBA'); MK=m.width//64; m=m.crop(m.getbbox())   # MK: the mug's pixels to a pixel of scale 2
mw,mh=(m.width,m.height) if MK==1 else (m.width/MK,m.height/MK)
s=m.resize((round(mw*0.62)*TK,round(mh*0.62)*TK),Image.BOX); px=s.load()
for y in range(s.height):
    for x in range(s.width):
        r,g,b,a=px[x,y]; px[x,y]=(r,g,b,255 if a>=110 else 0)
# the pair stands on one step, the second a little lower and right of the first as the steps lean
pair=Image.new('RGBA',(s.width+6*TK,s.height+18*TK),(0,0,0,0)); pair.alpha_composite(s,(0,0)); pair.alpha_composite(s,(6*TK,18*TK))
pair.save(P+'prop_mugs.png'); w,h=pair.size
