"""The round-eyed alien's arm and legs, cut from his catching picture, to draw over the mug he caught.

The game draws his catch (poses Q02, EF02, EG02) as sprite-customer-e2 beside sprite-customer-e7, and
the original's e7 holds the mug with his arm and legs in front of it. The theme draws its own mug on e7
with an `also` line, which covered him (the owner, 2026-12-09: 'when he slides back he should be sitting
with arm and legs out which are rendered in FRONT of the mug'). This writes, for each colour bank,
theme/art/drink/catch-front-bankB.png: the rows of art/sprite-customer-e7-bankB.png from his arm down,
which art.txt draws after the mug.

    python3 -I roundeyed-catch-front.py THEME_DIR      (the folder holding art.txt)

It writes the same for his drinking picture (Q01, EF01, EG01; sprite-customer-e3), which he slides back
in: theme/art/drink/drink-front-bankB.png, the columns of art/sprite-customer-e3-bankB.png from his raised
arm and legs rightward, which art.txt draws after his glass.

Run it again after a refit or a new approval of any of those six poses.
"""
import sys
from PIL import Image

# The first row kept, in game pixels from the picture's top: just above his arm.
ARM_TOP = {'0': 16, '1': 16, '3': 19}

theme = sys.argv[1]
for bank, top in ARM_TOP.items():
    src = Image.open(f'{theme}/art/sprite-customer-e7-bank{bank}.png').convert('RGBA')
    scale = src.width // 32
    out = Image.new('RGBA', src.size, (0, 0, 0, 0))
    box = (0, top * scale, src.width, src.height)
    out.paste(src.crop(box), box)
    out.save(f'{theme}/art/drink/catch-front-bank{bank}.png')
    print(f'catch-front-bank{bank}.png: rows {top * scale} to {src.height} of {src.size}')

# The first column kept of his drinking picture, in game pixels from its left: where his raised arm starts.
LIMBS_LEFT = {'0': 17, '1': 17, '3': 17}
for bank, left in LIMBS_LEFT.items():
    src = Image.open(f'{theme}/art/sprite-customer-e3-bank{bank}.png').convert('RGBA')
    scale = src.width // 32
    out = Image.new('RGBA', src.size, (0, 0, 0, 0))
    box = (left * scale, 0, src.width, src.height)
    out.paste(src.crop(box), box)
    out.save(f'{theme}/art/drink/drink-front-bank{bank}.png')
    print(f'drink-front-bank{bank}.png: columns {left * scale} to {src.width} of {src.size}')

# His throw-back (Q03, EF03, EG03; sprite-customer-e6, the half with his arm and legs): the empty mug he
# throws (sprite-bonus_object-17) starts 6 below that sprite and slides right 2 pixels a step, to 36. The
# board draws the mug after him, so the theme's mug covered his arm and legs. For each place the mug stands,
# theme/art/drink/mug-17-behind-bankB-DX.png is the mug with every pixel of his picture cut out of it, so he
# is in front of it. Facing right only: where he faces left the mug goes left, and no picture is made.
MUG_DY = 6
mug = Image.open(f'{theme}/art/obj/mug-17.png').convert('RGBA')
for bank in ARM_TOP:
    him = Image.open(f'{theme}/art/sprite-customer-e6-bank{bank}.png').convert('RGBA')
    scale = him.width // 32
    solid = him.split()[3].point(lambda a: 255 if a > 96 else 0)
    for dx in range(0, 38, 2):
        mask = Image.new('L', mug.size, 0)
        mask.paste(solid, (-dx * scale, -MUG_DY * scale))
        out = mug.copy()
        out.paste((0, 0, 0, 0), (0, 0), mask)
        out.save(f'{theme}/art/drink/mug-17-behind-bank{bank}-{dx}.png')
    print(f'mug-17-behind-bank{bank}-0.png to -36.png')
