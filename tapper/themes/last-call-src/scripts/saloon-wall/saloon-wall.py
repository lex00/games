#!/usr/bin/env python3
"""saloon-wall: what hangs on the saloon's walls in its playing rooms, from the bonus room's own pieces.

The owner on 2026-12-08: "i want to try making the saloon back wall like the saloon bonus level with the painting
and the lamps / and the last call sign on the left wall", then of the trial "looks good is it centered on the back
wall though?", and of the centred one "saloon approved".

Sixteen pictures, drawn by rule with no model call, at 8 picture pixels a game pixel:

- pieces/saloon/wallpic00.png to wallpic12.png: the bonus room's thirteen paintings (pieces/front/wide00.png to
  wide12.png, 2000 by 1308) at 0.44 of their size, 880 by 576, which is 110 by 72 game pixels. The back wall is
  clear of the game's pictures only above y 80 (the guests' and the bartender's heads reach that high along the
  top bar), so 72 is as high as a painting can be there.
- pieces/saloon/walllamp_l.png and walllamp_r.png: the bonus room's brass lamps (pieces/saloon/lamp_l.png and
  lamp_r.png, 160 by 512) at 0.6, 96 by 304, which is 12 by 38 game pixels.
- pieces/saloon/sign_wall.png: the LAST CALL sign (pieces/saloon/sign.png, its plank alone) on the left wall's
  lines. The left wall is drawn as a shear: a line across it rises SLOPE picture pixels for each one to the right
  (measured on the old wall painting, pieces/saloon/picture.png, whose edges rise 684 over 430). The plank is
  squeezed to ACROSS of its width, stretched DOWN in height, sheared by SLOPE, and darkened a little, the side
  wall being out of the light. It is 464 by 1158, 58 by 144.75 game pixels.

art.txt places them in the rooms screen_saloon, screen_a5a1 and screen_9e21: the painting and a lamp each side on
the back wall's centre at the `sign_at` cell, and the sign at the `picture_top` cell, where the old wall painting
hung. If the back wall or the left wall changes its shape, measure again (`gp theme look coverage --rooms`).

Run by gp as an element record's script step: reads GP_ELEMENT_IN, writes GP_ELEMENT_OUT. By hand, IN and OUT.
"""
import os
import numpy as np
from PIL import Image

IN = os.environ.get("GP_ELEMENT_IN") or os.environ["IN"]
OUT = os.environ.get("GP_ELEMENT_OUT") or os.environ["OUT"]
SLOPE = 1.59     # the left wall's lines: picture pixels up for each one to the right
ACROSS = 464     # the sign's width on the wall, picture pixels (58 game pixels), of the plank's 1152
DOWN = 1.25      # the sign's height on the wall against the plank's own
SHADE = 0.92     # the side wall is a little out of the light
PLANK = (0, 280, 1152, 616)   # the plank in sign.png, which has clear rows above and below it


def piece(name):
    return Image.open(os.path.join(IN, name)).convert("RGBA")


def hard(im):
    """Every pixel solid or clear, with no colour left under a clear one."""
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)


for i in range(13):
    piece(f"wide{i:02d}.png").resize((880, 576), Image.LANCZOS).save(os.path.join(OUT, f"wallpic{i:02d}.png"))
for s in "lr":
    hard(piece(f"lamp_{s}.png").resize((96, 304), Image.LANCZOS)).save(os.path.join(OUT, f"walllamp_{s}.png"))
flat = piece("sign.png").crop(PLANK)
c = ACROSS / flat.width
height = round(flat.height * DOWN) + round(SLOPE * ACROSS)
on = flat.transform((ACROSS, height), Image.AFFINE, (1 / c, 0, 0, SLOPE / DOWN, 1 / DOWN, -SLOPE * ACROSS / DOWN), Image.BICUBIC)
a = np.asarray(on).astype(float)
a[..., :3] *= SHADE
hard(Image.fromarray(a.astype("uint8"))).save(os.path.join(OUT, "sign_wall.png"))
