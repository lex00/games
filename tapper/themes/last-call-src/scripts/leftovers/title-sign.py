"""title-sign: the Last Call sign at its 14 fill stages, pieces/logo/fill-01.png to fill-14.png, and pieces/logo/black.png.

Two model pictures go in: the full sign (runway/samples/title.png) and the same sign with empty glass letters
(runway/samples/title-empty.png, the record title-empty's call r1). runway/title2.py (the byte copy kept/title2.py)
fills each letter from the empty picture to the full one. The black piece is 32 by 32 opaque black.

title2.py takes the theme's scale itself (THEME_SCALE, 2 when it is not set): the 14 pieces are 832 by 320 times
the scale over 2. The black piece is flat and stays 32 by 32 at every scale.
"""
import os
import runpy
import sys

from PIL import Image

from _left import HERE, IN, OUT

sys.argv = ['title2.py', os.path.join(IN, 'title.png'), os.path.join(IN, 'title-empty.png'), OUT]
sys.stdout = sys.stderr
runpy.run_path(os.path.join(HERE, 'kept', 'title2.py'), run_name='__main__')
Image.new('RGBA', (32, 32), (0, 0, 0, 255)).save(os.path.join(OUT, 'black.png'))
