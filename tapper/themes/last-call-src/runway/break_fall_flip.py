"""The breaking glass's fall picture for the board's flipped frames (row breaking-glass-fall-drawn-upside-down).

    python3 runway/break_fall_flip.py THEME
    (as made: THEME ../last-call/theme)

The board draws the break's falling 12 and 13 as its rising ones flipped top to bottom, and the page flips
the theme's picture with them. art/obj/break-fall.png (spill along its bottom, shards above) is written
turned top to bottom as art/obj/break-fall-flipped.png, so the board's flip puts it the right way up.
Nothing is drawn anew: the picture is the generated one, mirrored.
"""
import os
import sys

from PIL import Image

theme = sys.argv[1]
src = os.path.join(theme, 'art', 'obj', 'break-fall.png')
Image.open(src).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(os.path.join(theme, 'art', 'obj', 'break-fall-flipped.png'))
