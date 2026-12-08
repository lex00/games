"""punk-walls: the punk bar's walls and floor, pieces/punk/steel.png, steel_shade.png, blocks.png, blocks_shade.png, floor.png.

Recovered from session 76824d30, in the order the commands ran:
  A  2026-11-24T19:36:27Z (Bash heredoc)  steel (replaced by B), blocks, floor
  B  2026-11-24T19:53:43Z (Bash heredoc)  steel again, every mark running up and down
  C  2026-11-24T20:25:29Z (Bash heredoc)  steel_shade, blocks_shade

Changed from the session's text, and nothing else:
  - concrete16.png is read from IN (the session read runway/samples/concrete16.png) and the pictures are written
    to OUT (pieces/punk/ of the working theme); C reads B's steel and A's blocks from OUT;
  - A's first steel is still computed, since its random draws come before the blocks' and the floor's in the one
    seeded generator, but it is not saved;
  - A's and C's other work is left out: the swatches and the rules read from the original's screens and the room
    listings, the offline look, art.txt. None of it feeds these five pictures. B's crop for a look is left out.

Added 2026-12-07, for the theme's scale: THEME_SCALE (2 when it is not set, which runs the session's numbers as
they were). The numbers are pixels at scale 2. Over 2 the steel and the blocks, which are drawn by rule, are
drawn larger: every joint, rib, block and mortar line at the same place with its edge on the larger picture's
pixels, the ribs' shading, the grime and the streaks' fading worked out at the middle of each of those pixels,
the grain and each rib's and streak's random draw kept as at scale 2 (a grain is a square), and a rivet, a
square of 4 at scale 2, drawn as a round of the same width with its shadow under it. The two shades follow.
The floor at scale 2 is a sample brought down (concrete16.png, 1365 by 1280 of it, which was asked for with
large pixels); over 2 it is cut the same way from concrete-fine.png (see the floor's lines).
"""
import os
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdraw import K


def big(a):
    """A picture's worth of numbers made at scale 2, each a K by K square (a row of them: K wide)."""
    if K == 1: return a
    return np.repeat(a, K, axis=1) if a.shape[0] == 1 else np.repeat(np.repeat(a, K, axis=0), K, axis=1)


def grid(H, Wd):
    """Y, X: the pixel of scale 2 a pixel is in, with its part of it, for edges as written. Yc, Xc: its middle
    in the pixels of scale 2, for shading. At scale 2 all four are the pixel's own numbers."""
    Y, X = np.mgrid[0:H*K, 0:Wd*K]
    if K == 1: return Y, X, Y, X
    return Y/K, X/K, (Y+0.5)/K-0.5, (X+0.5)/K-0.5

IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT

# ---- A
H,Wd=960,1024; Y,X=np.mgrid[0:H,0:Wd]; rng=np.random.default_rng(5)
fine=rng.normal(0,1,(H,Wd)); vs=np.repeat(rng.normal(0,1,(H//40+2,Wd)),40,axis=0)[:H]
# side walls: corrugated steel sheet, a rib every 16 game pixels with its bright ridge where the board has its light stripe
t=np.mod(X,32)/32.0
shade=0.62+0.38*np.exp(-((t-0.47)/0.16)**2)-0.10*np.exp(-((t-0.97)/0.06)**2)-0.10*np.exp(-((t-0.03)/0.06)**2)
base=np.array([150,156,164.])
steel=shade[...,None]*base+vs[...,None]*3+fine[...,None]*2
# sheets joined every 240 rows with a row of rivets, and rust weeping under some
seam=(np.mod(Y,240)<3); steel[seam]*=0.6
riv=(np.mod(Y,240)>=8)&(np.mod(Y,240)<12)&(np.mod(X,32)>=13)&(np.mod(X,32)<17); steel[riv]=(206,210,216)
rust=np.clip(1.2-np.mod(Y,240)/70.0,0,1)*(np.repeat(rng.random((1,Wd//32+1)),32,axis=1)[:, :Wd]>0.72)
steel=steel*(1-0.35*rust[...,None])+np.array([150,84,40.])*0.35*rust[...,None]
# the back wall: painted cinder blocks, paler, so the room has a far end
bw,bh=64,32
Y,X,Yc,Xc=grid(H,Wd)
row=Y//bh; xo=X+(row%2)*(bw//2)
mortar=(np.mod(Y,bh)<2)|(np.mod(xo,bw)<2)
blk=(row*7+xo//bw*13)%5
block=np.array([176,178,182.])[None,None,:]+(blk[...,None]-2)*3+big(fine)[...,None]*2.5
block[np.mod(Y,bh)//1==2]+=12; block[mortar]=(120,122,128)
grime=np.clip((Yc-300)/700.0,0,0.25); block=block*(1-grime[...,None])
Image.fromarray(np.clip(block,0,255).astype(np.uint8),'RGB').save(P+'blocks.png')
del block,blk,mortar,xo,row,grime
Y,X=np.mgrid[0:H,0:Wd]
# the floor: dark worn concrete from the painted concrete texture, with scuffs
con=np.asarray(Image.open(IN+'concrete16.png').convert('RGB').crop((0,0,1365,1280)).resize((1024,960),Image.BOX)).astype(float)
fl=con*0.40+np.array([8,8,12.])
scuff=(rng.random((H,Wd))<0.0008); 
for dy in range(0,2):
    for dx in range(0,9): fl[np.roll(np.roll(scuff,dy,0),dx,1)]*=1.25
if K>1:
    # over scale 2 the floor is cut from concrete-fine.png, the same concrete asked for again with fine detail (the
    # record punk-concrete-fine): the same crop brought to the scale (1365 across for 512 game pixels, so at 4 it
    # is enlarged by half), its colour brought to the old sample's so the floor keeps its tone, the same scuffs
    fine_=np.asarray(Image.open(IN+'concrete-fine.png').convert('RGB').crop((0,0,1365,1280)).resize((1024*K,960*K),Image.BICUBIC)).astype(float)
    fine_+=con.mean((0,1))-fine_.mean((0,1))
    fl=fine_*0.40+np.array([8,8,12.])
    for dy in range(0,2):
        for dx in range(0,9): fl[big(np.roll(np.roll(scuff,dy,0),dx,1))]*=1.25
Image.fromarray(np.clip(fl,0,255).astype(np.uint8),'RGB').save(P+'floor.png')

# ---- B
H,Wd=960,1024; Y,X=np.mgrid[0:H,0:Wd]; rng=np.random.default_rng(5)
fine=rng.normal(0,1,(H,Wd))
# every mark on the side walls runs up and down: the ribs, a sheet joint every sixth rib with its rivets down it, and
# faint streaks of rust and rain. Nothing runs across, so the walls read as standing up.
Y,X,Yc,Xc=grid(H,Wd)
t=np.mod(Xc,32)/32.0
shade=0.62+0.38*np.exp(-((t-0.47)/0.16)**2)-0.10*np.exp(-((t-0.97)/0.06)**2)-0.10*np.exp(-((t-0.03)/0.06)**2)
steel=shade[...,None]*np.array([150,156,164.])+big(fine)[...,None]*2
col=np.repeat(rng.normal(0,1,(1,Wd//32+1)),32,axis=1)[:, :Wd]            # each rib a touch lighter or darker than its neighbour
steel+=big(col)[...,None]*4
joint=(np.mod(X,192)>=30)&(np.mod(X,192)<34); steel[joint]*=0.55          # a joint between sheets, in a valley
riv=(np.mod(X,192)>=24)&(np.mod(X,192)<28)&(np.mod(Y,48)>=20)&(np.mod(Y,48)<24); steel[riv]=(210,214,220)
riv2=(np.mod(X,192)>=24)&(np.mod(X,192)<28)&(np.mod(Y,48)>=24)&(np.mod(Y,48)<26)
if K>1:
    # a rivet is a round, 4 across where the square was, and its shadow the same round 2 lower, where the rivet does not cover it
    rx,ry=np.mod(Xc+0.5,192)-26,np.mod(Yc+0.5,48)
    steel[riv]=(shade[...,None]*np.array([150,156,164.])+big(fine)[...,None]*2+big(col)[...,None]*4)[riv]
    riv=rx*rx+(ry-22)**2<4; riv2=(rx*rx+(ry-24)**2<4)&~riv; steel[riv]=(210,214,220)
steel[riv2]*=0.6
streak=(np.repeat(rng.random((1,Wd//8+1)),8,axis=1)[:, :Wd]>0.9)
fall=np.clip(1.0-np.abs(np.mod(Yc+big(np.repeat(rng.integers(0,960,(1,Wd//8+1)),8,axis=1)[:, :Wd]),960)-300)/300.0,0,1)
r=(big(streak)*fall*0.30)[...,None]; steel=steel*(1-r)+np.array([146,86,44.])*r
Image.fromarray(np.clip(steel,0,255).astype(np.uint8),'RGB').save(P+'steel.png')

# ---- C
st=np.asarray(Image.open(P+'steel.png').convert('RGB')).astype(float); Image.fromarray((st*0.62).astype(np.uint8)).save(P+'steel_shade.png')
bl=np.asarray(Image.open(P+'blocks.png').convert('RGB')).astype(float); Image.fromarray((bl*0.70).astype(np.uint8)).save(P+'blocks_shade.png')
