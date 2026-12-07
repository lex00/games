"""R02 of Last Call's bartender, made from R01's approved picture: the same
drawing with only the wiping arm turned in toward his body about the shoulder,
so the head, body and legs are the same pixels in both frames.
usage: wipe_r02.py R01.png OUT.png [DEGREES]"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]
deg = float(sys.argv[3]) if len(sys.argv) > 3 else 25.0
im = Image.open(src).convert("RGB")
W, H = im.size
sx, sy = W / 720.0, H / 1440.0
P = lambda pts: [(x * sx, y * sy) for x, y in pts]
# the arm, hand and rag, as a region of R01's picture (720 by 1440 units)
ARM = P([(138, 382), (168, 318), (214, 298), (262, 366), (262, 600), (336, 640), (336, 792),
         (0, 792), (0, 640), (58, 600), (58, 480)])
PIVOT = (222 * sx, 372 * sy)
px = im.load()
def ground(p):
    r, g, b = p
    return r > 170 and b > 170 and g < 120 and abs(r - b) < 70
def vest(p):
    # the vest's blue and its dark blue line: no part of the arm
    r, g, b = p
    return b > r + 25 and b > g + 10 or (r < 70 and g < 80 and b < 110 and b >= r)
poly = Image.new("L", (W, H), 0)
ImageDraw.Draw(poly).polygon(ARM, fill=255)
mask = Image.new("L", (W, H), 0)
mp, pp = mask.load(), poly.load()
for y in range(H):
    for x in range(W):
        if pp[x, y] and not ground(px[x, y]) and not vest(px[x, y]):
            mp[x, y] = 255
# thin lines along the region's edge are no part of the arm
mask = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
mp = mask.load()
# the ground's colour, from the top left corner
bg = px[int(8 * sx), int(700 * sy)] if ground(px[int(8 * sx), int(700 * sy)]) else px[2, 2]
bg = px[2, 2]
base = im.copy()
grow = mask.filter(ImageFilter.MaxFilter(5))
# the shoulder under his chin stays as R01 has it
ImageDraw.Draw(grow).rectangle([int(214 * sx), 0, W, int(372 * sy)], fill=0)
base.paste(Image.new("RGB", (W, H), bg), (0, 0), grow)
arm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
arm.paste(im, (0, 0), mask)
arm = arm.rotate(deg, resample=Image.BICUBIC, center=PIVOT)
# nothing of the turned arm above the shoulder's own top
ImageDraw.Draw(arm).rectangle([0, 0, W, int(348 * sy)], fill=(0, 0, 0, 0))
ImageDraw.Draw(arm).polygon(P([(120, 330), (214, 330), (214, 368), (150, 356)]), fill=(0, 0, 0, 0))
# only the arm itself: loose specks of the turned piece go
al = arm.getchannel("A").point(lambda v: 255 if v > 40 else 0)
ap = al.load()
seen = bytearray(W * H)
best = []
for y0_ in range(0, H, 3):
    for x0_ in range(0, W, 3):
        if ap[x0_, y0_] and not seen[y0_ * W + x0_]:
            comp, stack = [], [(x0_, y0_)]
            seen[y0_ * W + x0_] = 1
            while stack:
                x, y = stack.pop()
                comp.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and ap[nx, ny] and not seen[ny * W + nx]:
                        seen[ny * W + nx] = 1
                        stack.append((nx, ny))
            if len(comp) > len(best):
                best = comp
keep = Image.new("L", (W, H), 0)
kp = keep.load()
for x, y in best:
    kp[x, y] = 255
keep = keep.filter(ImageFilter.MaxFilter(3))
clear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
arm = Image.composite(arm, clear, keep)
# the vest the rag hid in R01: the vest beside it, mirrored into the gap
x0, x1, y0, y1 = int(270 * sx), int(336 * sx), int(630 * sy), int(766 * sy)
bp = base.load()
for y in range(y0, y1):
    for x in range(x0, x1):
        if ground(bp[x, y]) or mp[x, y]:
            bp[x, y] = px[min(W - 1, 2 * x1 - x), y]
# the shoulder's top went with the arm: ground where it was
ImageDraw.Draw(base).polygon(P([(100, 296), (214, 296), (214, 372), (100, 372)]), fill=bg)
res = base.convert("RGBA")
res.alpha_composite(arm)
# his head stays in front of the arm: R01's own head over the result
HEAD = P([(206, 0), (720, 0), (720, 300), (520, 330), (450, 364), (300, 374), (226, 348), (206, 300)])
hm = Image.new("L", (W, H), 0)
ImageDraw.Draw(hm).polygon(HEAD, fill=255)
hp = hm.load()
for y in range(int(376 * sy)):
    for x in range(W):
        if hp[x, y] and ground(px[x, y]):
            hp[x, y] = 0
res.paste(im, (0, 0), hm)
res.convert("RGB").save(out)
print(out, im.size, "arm turned", deg, "degrees about", PIVOT)
