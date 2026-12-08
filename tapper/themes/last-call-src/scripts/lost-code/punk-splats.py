"""punk-splats: pieces/punk/puke0.png and puke1.png, the two splats on the punk bar's back wall.

Recovered from session 76824d30, 2026-11-24T19:47:47Z (Bash heredoc), which replaced the pictures a command of
19:47:30Z had written with a first form of the same function.

Changed from the session's text, and nothing else:
  - the session measured the box of each of the original's two splats on the kit's picture of the original's
    screen (theme-kits/tapper/board/screen_7121.png, its pixels of colour (0, 146, 0)) and made each picture
    12 wider and 12 taller than its box, at twice the size. This script does not read that picture: BOXES holds
    the two sizes, 14 by 26 each, taken back from the shipped pictures (52 by 76 is twice 14 + 12 by 26 + 12).
    Where the boxes stand on the screen is not needed for the pictures;
  - the pictures are written to OUT; the lines that edited art.txt and drew a look are left out.

Added 2026-12-07, for the theme's scale: THEME_SCALE (2 when it is not set, which runs the session's numbers as
they were). The splat's numbers are pixels at scale 2; over 2 the same blobs, drips and specks, from the same
random draws, are drawn through sdraw.py at the picture's own pixels, and the bands of light and dark are told
by the middle of each of those pixels.
"""
import os,random
from PIL import Image
from sdraw import K, SDraw
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT
BOXES=[(14,26),(14,26)]      # (x1-x0, y1-y0) of each original splat
O=(30,40,18,255)
def splat(seed,w,h):
    rnd=random.Random(seed); S=2; W2,H2=w*S,h*S; im=Image.new('RGBA',(W2*K,H2*K),(0,0,0,0)); d=SDraw(im)
    cx,cy=W2/2,H2*0.34
    blobs=[(cx+rnd.gauss(0,W2*0.13),cy+rnd.gauss(0,H2*0.08),rnd.uniform(W2*0.14,W2*0.24)) for _ in range(7)]
    drips=[(cx+rnd.uniform(-W2*0.26,W2*0.26),rnd.uniform(H2*0.6,H2*0.94),rnd.choice([2,2,3])) for _ in range(3)]
    specks=[(cx+rnd.gauss(0,W2*0.3),cy+rnd.gauss(0,H2*0.2),rnd.choice([1,1,2])) for _ in range(7)]
    def lay(grow,col):
        for x,y,r in blobs: d.ellipse((x-r-grow,y-r*0.8-grow,x+r+grow,y+r*0.8+grow),fill=col)
        for x,y1,r in drips: d.rounded_rectangle((x-r-grow,cy-grow,x+r+grow,y1+grow),radius=r+grow,fill=col); d.ellipse((x-r-1-grow,y1-r-grow,x+r+1+grow,y1+r+2+grow),fill=col)
        for x,y,r in specks: d.ellipse((x-r-grow,y-r-grow,x+r+grow,y+r+grow),fill=col)
    lay(2,O); lay(0,(124,168,44,255))
    p=im.load()
    for y in range(H2*K):
        for x in range(W2*K):
            if p[x,y]==(124,168,44,255):
                t=(((y+0.5)/K-0.5)-cy)/(H2*0.3)
                if t>0.3: p[x,y]=(92,134,34,255)
                elif t<-0.3: p[x,y]=(164,200,70,255)
    for _ in range(7):
        x,y=cx+rnd.gauss(0,W2*0.12),cy+rnd.gauss(0,H2*0.07)
        if 0<=int(x)<W2 and 0<=int(y)<H2 and p[int(x)*K,int(y)*K][3]: d.ellipse((x-2,y-1,x+1,y+1),fill=rnd.choice([(214,190,96,255),(196,150,70,255),(232,220,150,255)]))
    x,y,r=blobs[0]; d.arc((x-r*0.7,y-r*0.6,x+r*0.1,y),190,260,fill=(226,244,170,255),width=2)
    return im
for i,(bw,bh) in enumerate(BOXES):
    w,h=bw+12,bh+12; sp=splat(41+i*7,w,h); sp.save(f'{P}puke{i}.png')
