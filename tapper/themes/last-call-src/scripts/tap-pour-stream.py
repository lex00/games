"""tap-pour-stream: the pour's four pictures, art/obj/pour-0.png to pour-3.png, cut from runway/samples/pour16.png.

pour16.png is one gpt_image_2 painting (runway/prompts/pour16.txt, the fountain's painting and the canyon as
references): a twisted rope of beer falling into ornate foam curls, on magenta. The magenta is keyed out, the rope
(x 598 to 692) brought down to 5 pixels wide and the curls (x 67 to 1212, y 1110 down) to 30 by 21, their landing
point 12 rows down. Each picture is the rope from the spout down to one level of beer with the curls sitting there:
the empty mug's floor (row 58), then the levels of the board's beer pieces (rows 38, 22 and 6), all inside the
mug's glass (x 14 to 43, rows 0 to 58) on a 64-pixel canvas, the rope at x 28 where the spout is.
"""
import os
import numpy as np
from PIL import Image

IN = os.environ['GP_ELEMENT_IN'] + '/'
OUT = os.environ['GP_ELEMENT_OUT'] + '/'

src = np.asarray(Image.open(IN + 'pour16.png').convert('RGB')).astype(int)
r, g, b = src[..., 0], src[..., 1], src[..., 2]
key = (r > 140) & (b > 140) & (g < 110)
P = Image.fromarray(np.dstack([src.astype(np.uint8), np.where(key, 0, 255).astype(np.uint8)]))


def shrink(im, size):
    s = im.resize(size, Image.LANCZOS)
    a = np.asarray(s).copy()
    a[..., 3] = np.where(a[..., 3] > 120, 255, 0)
    return Image.fromarray(a)


rope = shrink(P.crop((598, 0, 692, 1300)), (5, 72))
churn = shrink(P.crop((67, 1110, 1212, 1919)), (30, 21))
LAND, CX = 12, 28
for k, surf in enumerate([58, 38, 22, 6]):
    im = Image.new('RGBA', (64, 64))
    im.alpha_composite(rope.crop((0, 0, 5, max(surf, 1))), (CX - 2, 0))
    c, top = churn, surf - LAND
    if top < 0:
        c, top = c.crop((0, -top, 30, 21)), 0
    im.alpha_composite(c, (CX - 14, top))
    a = np.asarray(im).copy()
    a[59:, :, 3] = 0
    a[:, :14, 3] = 0
    a[:, 44:, 3] = 0
    Image.fromarray(a).save(OUT + f'pour-{k}.png')
