"""space-traffic: what moves in the space bar's void, pieces/space/planets.png, comet.png and convoy.png.

Recovered from session 76824d30, 2026-11-24T22:09:58Z (Bash heredoc). Changed from the session's text, and
nothing else: the three pictures are written to OUT (pieces/space/ of the working theme); the command's first
two lines, which made ship_strip.png (see space-ship.py), the lines that edited art.txt and the look are left
out. No input. The comet's tail is a seeded random draw, random.Random(4), which nothing before it draws from.

Also changed, 2026-12-07: it takes the theme's scale (THEME_SCALE, 2 when it is not set). The shapes are drawn
through sdraw.py with the numbers of scale 2, so a round or a slant steps by one pixel of the larger picture.
Over scale 2 a planet is shaded at the picture's own pixels and where scale 2 mixes two shades in a checker it
has the colour half way between them; each grain of the comet's tail is the same square at the same place.
The three strips scroll and come round at their own width, and a picture over 4096 pixels on a side is refused
by some phones: the comet is 2048 wide at scale 2, so 4 is the largest scale this script is to be given.
"""
import os,math,random
from PIL import Image, ImageDraw
from sdraw import K, S, SDraw
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT
rnd=random.Random(4)
def sphere(d,cx,cy,r,cols,bands=False):
    if K>1:
        mix=lambda p,q: tuple((u+v)//2 for u,v in zip(p,q))
        for yf in range((cy-r)*K,(cy+r+1)*K):
            for xf in range((cx-r)*K,(cx+r+1)*K):
                dx,dy=(xf+0.5)/K-0.5-cx,(yf+0.5)/K-0.5-cy
                if dx*dx+dy*dy<=(r+0.25)**2:
                    l=(-dx*0.6-dy*0.7)/r
                    k=0 if l>0.35 else 1 if l>-0.1 else 2 if l>-0.55 else 3
                    c=cols[k]
                    if k in (1,2) and (l>0.25 or -0.2<l<-0.1 or l<-0.45): c=mix(c,cols[max(0,k-1) if l>0 else min(3,k+1)])
                    if bands and (yf//K-cy)%7 in (0,1): c=tuple(max(0,v-22) for v in c)
                    d.d.point((xf,yf),fill=c+(255,))
        return
    for y in range(cy-r,cy+r+1):
        for x in range(cx-r,cx+r+1):
            dx,dy=x-cx,y-cy
            if dx*dx+dy*dy<=r*r:
                l=(-dx*0.6-dy*0.7)/r                    # lit from the upper left
                k=0 if l>0.35 else 1 if l>-0.1 else 2 if l>-0.55 else 3
                if k in (1,2) and (x+y)%2==0 and (l>0.25 or -0.2<l<-0.1 or l<-0.45): k=max(0,k-1) if l>0 else min(3,k+1)
                c=cols[k]
                if bands and (y-cy)%7 in (0,1): c=tuple(max(0,v-22) for v in c)
                d.point((x,y),fill=c+(255,))
# far planets: dim, so they stay in the back
pl=Image.new('RGBA',(S(1344),S(80)),(0,0,0,0)); d=SDraw(pl)
sphere(d,300,40,30,[(196,150,96),(160,110,70),(110,70,50),(60,36,34)],bands=True)
d.arc((252,30,348,52),10,170,fill=(150,130,110,255),width=2); d.arc((246,28,354,54),15,165,fill=(104,90,84,255),width=1)
sphere(d,300,34,30,[(196,150,96),(160,110,70),(110,70,50),(60,36,34)],bands=True) if False else None
d.arc((252,30,348,52),190,350,fill=(96,84,78,255),width=1)
sphere(d,900,30,12,[(150,170,190),(110,128,150),(70,84,104),(36,44,60)])
d.point((896,26),fill=(90,104,124,255)); d.ellipse((902,32,906,35),fill=(70,84,104,255))
pl.save(P+'planets.png')
# a comet: a bright head, its tail streaming behind (to the right, since it flies left)
cm=Image.new('RGBA',(S(2048),S(40)),(0,0,0,0)); d=SDraw(cm)
for i in range(150):
    t=i/150.0; x=600+i; h=max(1,int(7*(1-t)))
    for y in range(20-h,20+h+1):
        if rnd.random()<(1-t)**1.2 and (x+y)%2==0 or t<0.12:
            c=(255,250,220) if t<0.1 else (170,220,255) if t<0.45 else (90,130,200)
            d.point((x,y),fill=c+(255,))
d.ellipse((592,14,606,26),fill=(200,235,255,255)); d.ellipse((594,16,603,24),fill=(255,255,255,255))
cm.save(P+'comet.png')
# a far convoy: three small craft flying right, engines glowing behind them
cv=Image.new('RGBA',(S(1600),S(36)),(0,0,0,0)); d=SDraw(cv)
for i,(x,y) in enumerate(((300,8),(340,20),(268,24))):
    d.polygon([(x,y+3),(x+16,y+3),(x+22,y+5),(x+16,y+7),(x,y+7)],fill=(120,126,140,255))
    d.polygon([(x+4,y),(x+10,y+3),(x+2,y+3)],fill=(90,96,110,255))
    d.line((x+2,y+4,x+16,y+4),fill=(176,182,196,255))
    d.rectangle((x-4,y+4,x-1,y+6),fill=(255,170,60,255)); d.point((x-5,y+5),fill=(255,230,150,255))
cv.save(P+'convoy.png')
