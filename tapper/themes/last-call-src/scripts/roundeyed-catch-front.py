"""The round-eyed alien's arm and legs, cut from his catching picture, to draw over the mug he caught.

The game draws his catch (poses Q02, EF02, EG02) as sprite-customer-e2 beside sprite-customer-e7, and
the original's e7 holds the mug with his arm and legs in front of it. The theme draws its own mug on e7
with an `also` line, which covered him (the owner, 2026-12-09: 'when he slides back he should be sitting
with arm and legs out which are rendered in FRONT of the mug'). This writes, for each colour bank,
theme/art/drink/catch-front-bankB.png: the rows of art/sprite-customer-e7-bankB.png from his arm down,
which art.txt draws after the mug.

    python3 -I roundeyed-catch-front.py THEME_DIR      (the folder holding art.txt)

Run it again after a refit or a new approval of Q02, EF02 or EG02.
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
