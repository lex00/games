"""bonus-cans: the three cans of the bonus round, drawn with Pillow from constants. Outputs can-57.png (closed),
can-58.png (opened) and can-59.png (on its side). No input.

Not a kept script: the code is the inline command of session 76824d30 (claude1, project
-Users-alex-Documents-checkouts-lex00-gameprinter) at 2026-11-24T05:27:15Z, the last of three that wrote these
files that night (05:24:54, 05:25:25, 05:27:15); they landed as games commit b46dec4. Its text is kept as it
was, with these changes and no other:

- The pictures are written to the step's working folder. The session wrote art/obj/can-57.png, can-58.png and
  can-59.png of its theme copy, and a contact sheet (cans-new.png), which is left out.
- The mask. The session kept each pixel only where a picture of the original's can sprite had one (orig-57.png,
  orig-58.png and orig-59.png in a work folder, the 32 by 32 sprite doubled). No picture of the original is
  read here. In its place are two masks written as boxes, BOXES_UP for the standing cans and BOXES_SIDE for
  the can on its side: nine boxes in all, each a whole number of the game's pixels (two of ours). Their numbers
  were read from the shipped pictures, from the rows and columns where the shipped outline is inside the
  drawing's own (hw below, and the turned can): the standing can's lid in three steps and its foot, the lying
  can's ring end in three steps and its right end at x 62. So what they hold of the original is what the shipped
  pictures already hold of it: those steps of its outline. Elsewhere the boxes are wide open and the outline is
  hw's, the session's own numbers.

What it does: a flat label (bands, lines, a star) is drawn 64 by 64, the can's outline is the pixels inside
hw's half width about x 21 and inside the mask, the edge is drawn dark, the label is shaded across, and the
ring or the mouth is laid on the lid unshaded. The can on its side is the closed can turned a quarter and
kept inside its own mask, its edge drawn again.
"""
import math
import os

from PIL import Image, ImageDraw

OUT = os.environ.get('GP_ELEMENT_OUT') or os.environ['LEFT_OUT']
# The theme's scale: THEME_SCALE, 2 when it is not set. Every number below is in the pixels of scale 2 (a 64 by
# 64 picture); at another even scale the same shapes are drawn K times as large (N a side), not enlarged.
S = int(os.environ.get('THEME_SCALE', '2'))
K = S // 2
N = 32 * S


def bx(b):
    """A box of scale-2 pixels, both ends counted, in this scale's pixels."""
    return (b[0] * K, b[1] * K, b[2] * K + K - 1, b[3] * K + K - 1)


def near(d):
    """The four neighbours at each distance up to d scale-2 pixels."""
    return [(dx * i, dy * i) for i in range(1, d * K + 1) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
# Each box is x0, y0, x1, y1, the last column and row inside it.
BOXES_UP = ((16, 0, 25, 1), (12, 2, 29, 3), (8, 4, 33, 5), (0, 6, 63, 61), (8, 62, 33, 63))
BOXES_SIDE = ((0, 40, 1, 49), (2, 38, 5, 51), (6, 32, 7, 57), (8, 28, 61, 61))


def boxes(bs):
    """The mask as a picture: solid inside any of the boxes, clear elsewhere."""
    m = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for b in bs: ImageDraw.Draw(m).rectangle(bx(b), fill=(255, 255, 255, 255))
    return m


O=(38,24,18,255); NAVY=(34,84,150); CREAM=(250,238,206); ORANGE=(240,150,40); GOLD=(223,194,85); SIL=(204,210,222); SILD=(128,134,150); TAB=(252,253,255,255); HOLE=(20,14,12,255)
CX=21.0
def hw(y):
    # the lid is seen from above, as the original draws it: the ring stands up in the middle of its far edge
    if y<1: return 4.5
    if y<2: return 6.5
    if y<3: return 9
    if y<4: return 11
    if y<5: return 13.5
    if y<6: return 15
    if y<56: return 16.5
    if y<61: return 16.5-(y-56)*0.5
    if y<63: return 13.5
    return 11.5
def star(d,cx,cy,r,fill,outline):
    pts=[(cx+(r if i%2==0 else r*0.45)*math.cos(-math.pi/2+i*math.pi/5),cy+(r if i%2==0 else r*0.45)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
    d.polygon(pts,fill=outline); d.polygon([(cx+(x-cx)*0.78,cy+(y-cy)*0.78) for x,y in pts],fill=fill)
def can(opened, orig):
    flat=Image.new('RGB',(N,N),NAVY); d=ImageDraw.Draw(flat)
    row=lambda y,fill: d.rectangle(bx((0,y,64,y)),fill=fill)        # a line one scale-2 pixel high, right across
    d.rectangle(bx((0,0,64,15)),fill=SIL); d.rectangle(bx((0,56,64,64)),fill=SIL)
    d.rectangle(bx((0,16,64,20)),fill=CREAM); d.rectangle(bx((0,51,64,55)),fill=CREAM)
    row(22,GOLD); row(49,GOLD)
    star(d,CX*K,36*K+(K-1)/2,10*K,ORANGE,CREAM)
    row(14,SILD); row(15,O[:3]); row(56,SILD); row(61,SILD)
    marks=Image.new('RGBA',(N,N),(0,0,0,0)); k=ImageDraw.Draw(marks)
    if opened:   # the mouth, in the middle of the lid
        k.rectangle(bx((CX-4,2,CX+3,12)),fill=HOLE); k.rectangle(bx((CX-6,9,CX+5,13)),fill=HOLE); k.rectangle(bx((CX-2,0,CX+1,2)),fill=HOLE)
    else:        # the ring, in the middle and standing proud of the lid, and its stem
        k.ellipse(bx((CX-7,0,CX+6,11)),fill=O); k.ellipse(bx((CX-5.5,1,CX+4.5,10)),fill=TAB); k.ellipse(bx((CX-3,3.5,CX+2,7.5)),fill=HOLE)
        k.rectangle(bx((CX-3,10,CX+2,14)),fill=O); k.rectangle(bx((CX-1.5,10,CX+0.5,13)),fill=TAB)
    m=boxes(orig).load()
    inside=lambda x,y: 0<=x<N and 0<=y<N and abs(x+0.5-CX*K)<=hw(y/K)*K and m[x,y][3]>0
    out=Image.new('RGBA',(N,N),(0,0,0,0)); po=out.load(); pf=flat.load(); pm=marks.load()
    for y in range(N):
        for x in range(N):
            if not inside(x,y): continue
            if not all(inside(x+dx,y+dy) for dx,dy in near(1)) or (y>=6*K and not all(inside(x+dx,y) for dx,dy in near(2) if dy==0)): po[x,y]=O; continue
            if pm[x,y][3]: po[x,y]=pm[x,y]; continue
            t=(x+0.5-CX*K)/(16.5*K)
            f=1.05-0.38*max(0,t)**1.2-0.12*max(0,-t-0.75)*4
            if -0.62<t<-0.42 and y//K>15: f+=0.28
            r,g,b=pf[x,y]; po[x,y]=(min(255,int(r*f)),min(255,int(g*f)),min(255,int(b*f)),255)
    return out
c57=can(False,BOXES_UP); c58=can(True,BOXES_UP); c57.save(os.path.join(OUT,'can-57.png')); c58.save(os.path.join(OUT,'can-58.png'))
# on its side, as the original lays it: the closed can turned, the ring at the left end's middle
b=c57.getbbox(); body=c57.crop(b).rotate(90,expand=True)
m=boxes(BOXES_SIDE); mb=m.getbbox()
side=Image.new('RGBA',(N,N),(0,0,0,0)); side.alpha_composite(body.crop((0,0,min(body.width,N-mb[0]),body.height)),(mb[0],mb[1]+((mb[3]-mb[1])-body.height)//2))
ps=side.load(); mm=m.load()
keep=[[ps[x,y][3]>0 and mm[x,y][3]>0 for x in range(N)] for y in range(N)]
for y in range(N):
    for x in range(N):
        if not keep[y][x]: ps[x,y]=(0,0,0,0)
        elif not all(0<=x+dx<N and 0<=y+dy<N and keep[y+dy][x+dx] for dx,dy in near(1)): ps[x,y]=O
side.save(os.path.join(OUT,'can-59.png'))
