"""The moose trophy on the right wall: pieces/saloon/moose_right.png, moose_right_oh.png and moose_right_hearts.png.

    python3 scripts/saloon-moose-right.py THEME_DIR

No element record makes these three. Each is its left-wall picture turned left to right and nothing else:
moose.png, moose_oh.png and moose_hearts.png (the records trophies, trophies-fright and trophies-hearts),
pixel for pixel, which is what the theme held at scale 2 (the three pairs were compared there on 2026-12-07,
and this script run on that theme writes the three pictures it has, pixel for pixel; the files differ only
in how the PNG is packed). So this reads the three
left-wall pictures of THEME_DIR at whatever size they are and writes their mirrors beside them, at that size.
Run it after those three records are built. It reads nothing else, writes nothing else and makes no call.
"""
import os
import sys

from PIL import Image

d = os.path.join(sys.argv[1], 'pieces', 'saloon')
for name in ('moose', 'moose_oh', 'moose_hearts'):
    im = Image.open(os.path.join(d, name + '.png')).convert('RGBA')
    to = name.replace('moose', 'moose_right', 1)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(d, to + '.png'))
    print(f'{to}.png: {name}.png mirrored, {im.width} by {im.height}')
