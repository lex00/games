"""tap: the four pictures of runway/tap16.py, as kept, of which the pulled one reads his approved picture (sprite-bartender_part-03). Outputs theme/art/obj/tap-09.png,
tap-06.png, tap-03.png and theme/pieces/saloon/idle_tap.png.

tap16.py THEME draws the brass tap once (tap(UP), tap(PULLED): Pillow's ellipse, rounded_rectangle, polygon
and line on a 64 by 64 canvas, from constants) and cuts it for each picture. Its main also writes the two
pour pictures, which read the pour glass and two of the bartender's approved pictures; those are the record
tap-pour's (tap-pour.py). So the first four saves of main are run here by calling the script's own
functions with its own constants, in main's order, and nothing else of it.
"""
import os

from PIL import Image

from _left import THEME, give, lay

lay('art/obj', 'pieces/saloon')
give('sprite-bartender_part-03.png', 'theme/art/sprite-bartender_part-03.png')
import tap16  # noqa: E402

up, pulled = tap16.tap(tap16.UP), tap16.tap(tap16.PULLED)
up.save(os.path.join(THEME, 'art/obj/tap-09.png'))
up.save(os.path.join(THEME, 'pieces/saloon/idle_tap.png'))
tap16.keep(tap16.shifted(up, 12), tap16.BOX_06).save(os.path.join(THEME, 'art/obj/tap-06.png'))
his03 = Image.open(os.path.join(THEME, 'art/sprite-bartender_part-03.png')).convert('RGBA')
tap16.clear_of(tap16.shifted(pulled, 12), his03).save(os.path.join(THEME, 'art/obj/tap-03.png'))
