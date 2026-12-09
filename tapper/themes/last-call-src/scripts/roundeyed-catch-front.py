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
