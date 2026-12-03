"""tap: the four pictures of runway/tap16.py, as kept, that read nothing. Outputs theme/art/obj/tap-09.png,
tap-06.png, tap-03.png and theme/pieces/saloon/idle_tap.png.

tap16.py THEME draws the brass tap once (tap(UP), tap(PULLED): Pillow's ellipse, rounded_rectangle, polygon
and line on a 64 by 64 canvas, from constants) and cuts it for each picture. Its main also writes the two
pour pictures, which read the pour glass and two of the bartender's approved pictures; those are the record
tap-pour's (tap-pour.py). So the first four saves of main are run here by calling the script's own
functions with its own constants, in main's order, and nothing else of it.
"""
import os

from _left import THEME, lay

lay('art/obj', 'pieces/saloon')
import tap16  # noqa: E402

up, pulled = tap16.tap(tap16.UP), tap16.tap(tap16.PULLED)
up.save(os.path.join(THEME, 'art/obj/tap-09.png'))
up.save(os.path.join(THEME, 'pieces/saloon/idle_tap.png'))
tap16.keep(tap16.shifted(up, 12), tap16.BOX_06).save(os.path.join(THEME, 'art/obj/tap-06.png'))
tap16.keep(tap16.shifted(pulled, 12), tap16.BOX_03).save(os.path.join(THEME, 'art/obj/tap-03.png'))
