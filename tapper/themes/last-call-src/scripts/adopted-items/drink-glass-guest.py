"""drink-glass-guest: the guests' empty glasses (art/drink/glass-1f.png and glass-24.png), by
runway/drinkmug.py's own code with the hole cut round the theme's own cowboy. Outputs glass-1f.png, glass-24.png.

drinkmug.py cut these two for the board's cowboy: board_figure() of sprite-customer-1f as gp theme look piece
drew it from the ROM into a folder outside any repo (--pieces). That picture is the original's and is not
read here. In its place the figure is the theme's own picture of the same guest in the same 32 by 32 box,
the input cowboy.png (the record says which file: art/sprite-customer-1f-bank3.png, pose B01, the one art.txt
draws), read as approved_figure() reads an approved picture: a pixel is his where its alpha is over 0, at
x 0 of the glass's art. Everything else is drinkmug.py's code, called as glasses() calls it:

    base = glass_art(mug-23)
    glass-1f = holed(with_handle(base), fig, HAND_ROW)    the loop at his fist, clear where he has a pixel
                                                          from his hand's rows down
    glass-24 = shared_glass(base, fig)                    the same glass with its body clear from the hand's
                                                          rows down, the loop kept and cut the same way

So the two pictures are not the shipped ones: our cowboy's hand is not the board's, pixel for pixel, and the
hole follows the hand it is given. The record's note has the count.
"""
import os
import shutil

from PIL import Image

from _adopted import IN, OUT

import drinkmug as D  # noqa: E402

copy = os.path.join(OUT, 'theme')
os.makedirs(os.path.join(copy, 'art'), exist_ok=True)
shutil.copyfile(os.path.join(IN, 'cowboy.png'), os.path.join(copy, 'art', 'cowboy.png'))
D.APPROVED['glass-1f'] = (('cowboy', 0),)
base = D.glass_art(Image.open(os.path.join(IN, 'mug-23.png')).convert('RGBA'))
fig = D.approved_figure(copy, 'glass-1f')
D.holed(D.with_handle(base), fig, D.HAND_ROW).save(os.path.join(OUT, 'glass-1f.png'))
D.shared_glass(base, fig).save(os.path.join(OUT, 'glass-24.png'))
