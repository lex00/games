"""space-sky: the space bar's void, pieces/space/stars_far.png, stars_near.png and twinkle0.png to twinkle3.png.

Recovered from session 76824d30, in the order the commands ran:
  A  2026-11-24T21:55:00Z (Bash heredoc)  stars_far (replaced by C), stars_near
  B  2026-11-24T22:12:10Z (Bash heredoc)  stars_far as a galaxy (replaced by C), the four twinkle pictures
  C  2026-11-24T22:12:27Z (Bash heredoc)  stars_far again, with dust lanes

Changed from the session's text, and nothing else:
  - the pictures are written to OUT (pieces/space/ of the working theme). No input;
  - A's and B's first stars_far are not saved. Their lines that draw from the command's one seeded generator
    are kept, since those draws come before the near stars' and the twinkles'; B's lines that only shade the
    galaxy (core, lvl, steps, the arms, the dust) draw no random number and are left out;
  - B placed a twinkle only where all four rooms are plain void, which it read from the room listings
    (cells-screen_8021, _87a1, _8f21, _96a1.txt: the tile codes of the original's screens, files that are gone).
    This script does not read them. B drew places from the seeded generator until 46 passed that test; here a
    drawn place passes when it is one of the 46 in KEPT. KEPT was found by running B's draws and keeping each
    place the four shipped pictures have a star at, so it holds what the listings decided and nothing more. The
    test of the lanes is B's own and is kept;
  - the swatches and rules A and B made from the original's screens, art.txt, the looks and the prints are left out.

Also changed, 2026-12-07: it takes the theme's scale (THEME_SCALE, 2 when it is not set), for stars_far alone.
Over scale 2 the galaxy's light is worked out again at the picture's own pixels from the same seeded clouds, and
where scale 2 steps between two colours in a checker it runs smoothly from one to the other (the checker's own
average at each level of light); the arms' tint is half as strong all over where scale 2 has it on every other
pixel. Every star is drawn from the same seeded draws as at scale 2, at the same place, a square as large on
screen. stars_near and the four twinkle pictures hold only such squares on clear, so a larger file would hold
nothing more: they are written at scale 2 whatever the scale.
"""
import os
import numpy as np
from PIL import Image
from sdraw import K
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT

# ---- A
rng=np.random.default_rng(21); H,Wd=960,1024
far=np.zeros((H,Wd,3),np.uint8)
# faint wisps of colour, never brighter than a few steps off black, so a cell's edge can't be seen against the board's black
yy,xx=np.mgrid[0:H,0:Wd]
for cx,cy,r,col in ((220,180,260,(10,4,16)),(760,520,300,(4,8,18)),(380,820,240,(12,4,8))):
    d=np.exp(-(((xx-cx)/r)**2+((yy-cy)/(r*0.6))**2)); far=np.clip(far+(d[...,None]*np.array(col)).astype(np.uint8),0,255).astype(np.uint8)
for _ in range(520):
    x,y=rng.integers(0,Wd-2),rng.integers(0,H-2); b=int(rng.choice([70,90,120,160])); c=rng.choice([0,1,2]); col=[b,b,b]; col[c]=min(255,b+40); far[y:y+2,x:x+2]=col
near=np.zeros((H,Wd,4),np.uint8)
for _ in range(70):
    x,y=rng.integers(4,Wd-6),rng.integers(4,H-6); col=(255,255,255,255) if rng.random()<0.6 else ((170,220,255,255) if rng.random()<0.5 else (255,220,170,255))
    near[y:y+2,x:x+2]=col
    if rng.random()<0.35:
        near[y-2:y+4,x:x+2]=col; near[y:y+2,x-2:x+4]=col; near[y:y+2,x:x+2]=(255,255,255,255)
Image.fromarray(near,'RGBA').save(P+'stars_near.png')

# ---- B
rng=np.random.default_rng(33); H,Wd=960,1024; yy,xx=np.mgrid[0:H,0:Wd]
far=np.zeros((H,Wd,3),float)
# the galaxy: a broad band of light across the void from lower left to upper right, in dithered clouds
t=(xx*0.55+yy*0.83-560)/1.0                 # distance across the band
along=(xx*0.83-yy*0.55)
def noise(scale,seed):
    r=np.random.default_rng(seed); g=r.random((H//scale+2,Wd//scale+2))
    return np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((Wd,H),Image.BICUBIC)).astype(float)/255
n=noise(64,1)*0.6+noise(24,2)*0.3+noise(8,3)*0.1
band=np.exp(-(t/150.0)**2)*(0.45+0.9*n)
far=np.zeros((H,Wd,3),np.uint8)
# stars: many faint ones, thicker in the band
dens=0.0012+0.006*np.clip(band,0,1)
m=rng.random((H,Wd))<dens
ys,xs=np.nonzero(m)
for y,x in zip(ys,xs):
    b=int(rng.choice([80,110,150,200,240],p=[0.35,0.3,0.2,0.1,0.05])); c=rng.integers(0,3); col=[b,b,b]; col[c]=min(255,b+35)
    far[y,x]=col
    if b>=200 and y+1<H and x+1<Wd: far[y:y+2,x:x+2]=col
# twinkling stars: only where every one of the four rooms is plain void, and off the lanes things fly along
KEPT = {(380, 786), (417, 594), (437, 929), (127, 29), (806, 10), (666, 34), (159, 19), (504, 185), (837, 597), (153, 36), (735, 9), (410, 715), (510, 916), (647, 206), (950, 15), (500, 784), (498, 198), (460, 212), (716, 160), (839, 601), (11, 9), (358, 597), (442, 930), (494, 8), (791, 30), (789, 15), (35, 11), (643, 160), (379, 922), (464, 43), (754, 925), (851, 34), (478, 155), (826, 599), (332, 194), (525, 940), (422, 710), (602, 785), (396, 202), (309, 208), (624, 41), (711, 215), (270, 167), (50, 23), (23, 15), (822, 948)}
lanes=[(24,74),(160,208),(262,296),(358,388)]
spots=[]
while len(spots)<46:
    x,y=int(rng.integers(8,Wd-8)),int(rng.integers(8,H-8)); gy=y//2
    if (x,y) in KEPT and not any(a<=gy<=b for a,b in lanes): spots.append((x,y,int(rng.integers(0,4)),rng.choice(['w','b','y'])))
COL={'w':(255,255,255,255),'b':(170,220,255,255),'y':(255,226,170,255)}
for f in range(4):
    im=np.zeros((H,Wd,4),np.uint8)
    for x,y,ph,c in spots:
        k=(f+ph)%4; col=COL[c]
        if k==0: im[y:y+2,x:x+2]=(120,120,140,255)
        elif k in (1,3): im[y:y+2,x:x+2]=col
        else:
            im[y:y+2,x:x+2]=(255,255,255,255); im[y-4:y+6,x:x+2]=col; im[y:y+2,x-4:x+6]=col; im[y:y+2,x:x+2]=(255,255,255,255)
    Image.fromarray(im,'RGBA').save(f'{P}twinkle{f}.png')

# ---- C
rng=np.random.default_rng(33); H,Wd=960,1024; yy,xx=np.mgrid[0:H,0:Wd]
t=(xx*0.55+yy*0.83-560); along=(xx*0.83-yy*0.55)
def noise(scale,seed):
    r=np.random.default_rng(seed); g=r.random((H//scale+2,Wd//scale+2))
    return np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((Wd,H),Image.BICUBIC)).astype(float)/255
n=noise(64,1)*0.6+noise(24,2)*0.3+noise(8,3)*0.1
band=np.exp(-(t/150.0)**2)*(0.45+0.9*n); core=np.exp(-(t/50.0)**2)*np.exp(-((along-150)/260.0)**2)
# thin dust lanes running along the band, taken out of the light before it is stepped, so they read as streaks
streak=noise(6,7)*0.5+np.asarray(Image.fromarray((np.random.default_rng(8).random((H//6+2,Wd//90+2))*255).astype(np.uint8)).resize((Wd,H),Image.BICUBIC)).astype(float)/255*0.5
lane=np.exp(-((t-18)/14.0)**2)*0.55+np.exp(-((t+46)/10.0)**2)*0.35
lvl=np.clip(band*0.9+core*0.9-lane*(0.5+streak),0,1.6)
steps=np.array([(0,0,0),(14,8,30),(30,16,58),(58,34,96),(120,84,150),(214,180,210)],float)
q=lvl*3.4+(((xx+yy)%2)*0.5-0.25)+(((xx//2+yy//2)%2)*0.3-0.15)
far=steps[np.clip(q.astype(int),0,5)]
arm=np.exp(-((t+170)/60.0)**2)*n; far+=np.where((arm>0.42)&((xx+yy)%2==0),1,0)[...,None]*np.array([0,26,34.])
arm=np.exp(-((t-190)/70.0)**2)*noise(40,5); far+=np.where((arm>0.45)&((xx+yy)%2==1),1,0)[...,None]*np.array([34,6,20.])
far=np.clip(far,0,255).astype(np.uint8)
m=rng.random((H,Wd))<(0.0012+0.006*np.clip(band,0,1)); ys,xs=np.nonzero(m)
stars=[]
for y,x in zip(ys,xs):
    b=int(rng.choice([80,110,150,200,240],p=[0.35,0.3,0.2,0.1,0.05])); c=rng.integers(0,3); col=[b,b,b]; col[c]=min(255,b+35); far[y,x]=col
    big=b>=200 and y+1<H and x+1<Wd
    if big: far[y:y+2,x:x+2]=col
    stars.append((y,x,col,2 if big else 1))
if K>1:
    # the same light at the picture's own pixels: xx and yy in the pixels of scale 2, at each pixel's middle
    Hf,Wf=H*K,Wd*K; yy,xx=np.mgrid[0:Hf,0:Wf]; xx=(xx+0.5)/K-0.5; yy=(yy+0.5)/K-0.5
    t=(xx*0.55+yy*0.83-560); along=(xx*0.83-yy*0.55)
    def noise(scale,seed):
        r=np.random.default_rng(seed); g=r.random((H//scale+2,Wd//scale+2))
        return np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((Wf,Hf),Image.BICUBIC)).astype(float)/255
    n=noise(64,1)*0.6+noise(24,2)*0.3+noise(8,3)*0.1
    band=np.exp(-(t/150.0)**2)*(0.45+0.9*n); core=np.exp(-(t/50.0)**2)*np.exp(-((along-150)/260.0)**2)
    streak=noise(6,7)*0.5+np.asarray(Image.fromarray((np.random.default_rng(8).random((H//6+2,Wd//90+2))*255).astype(np.uint8)).resize((Wf,Hf),Image.BICUBIC)).astype(float)/255*0.5
    lane=np.exp(-((t-18)/14.0)**2)*0.55+np.exp(-((t+46)/10.0)**2)*0.35
    lvl=np.clip(band*0.9+core*0.9-lane*(0.5+streak),0,1.6)
    # scale 2 adds -0.4, -0.1, 0.1 or 0.4 to q by the pixel's place and takes the whole step: on average the colour
    # of step n from n + 0.4 to n + 0.6, running to the next step's over the 0.8 that follows
    q=lvl*3.4; lo=np.floor(q-0.6); w=np.clip((q-0.6-lo)/0.8,0,1)[...,None]
    far=steps[np.clip(lo.astype(int),0,5)]*(1-w)+steps[np.clip(lo.astype(int)+1,0,5)]*w
    arm=np.exp(-((t+170)/60.0)**2)*n; far+=np.where(arm>0.42,0.5,0)[...,None]*np.array([0,26,34.])
    arm=np.exp(-((t-190)/70.0)**2)*noise(40,5); far+=np.where(arm>0.45,0.5,0)[...,None]*np.array([34,6,20.])
    far=np.clip(np.rint(far),0,255).astype(np.uint8)
    for y,x,col,sz in stars: far[y*K:(y+sz)*K,x*K:(x+sz)*K]=col
Image.fromarray(far,'RGB').save(P+'stars_far.png')
