"""drink-glass: the bartender's empty glass (art/drink/glass-player-41.png), by runway/drinkmug.py's own code.
Output glass-player-41.png.

drinkmug.py THEME SHEET --glass --pieces PIECES --approved COPY wrote three glasses and read the board's
pictures from PIECES for two of them (drink-glass-guest.py makes those). This one it cut round the approved
pictures of the theme alone, and its three functions are called here as glasses() calls them:

    base = glass_art(mug-23)                              mug-23 emptied, its side handle off, turned a quarter,
                                                          fitted to the glass's box, a dark rim round it
    fig  = approved_figure(COPY, 'glass-player-41')       his own pixels: art/sprite-player-41.png at x 0 and
                                                          art/sprite-bartender_part-24.png at x 64 (pose R14)
    player_glass(base, fig)                               the glass 4 pixels up, the loop drawn at his fist, clear
                                                          wherever fig has a pixel from his hand's rows down

The three inputs are laid out as the copy of a theme the functions read (out/theme/art/...). No picture of
the board is read: piece(), needed() and guests() are not called. The checks glasses() prints (handle_check)
and the sheet are left out; they write no picture.
"""
import os
import shutil

from PIL import Image

from _adopted import IN, OUT

import drinkmug as D  # noqa: E402

copy = os.path.join(OUT, 'theme')
os.makedirs(os.path.join(copy, 'art'), exist_ok=True)
for name, _ in D.APPROVED['glass-player-41']:
    shutil.copyfile(os.path.join(IN, f'{name}.png'), os.path.join(copy, 'art', f'{name}.png'))
base = D.glass_art(Image.open(os.path.join(IN, 'mug-23.png')).convert('RGBA'))
fig = D.approved_figure(copy, 'glass-player-41')
D.player_glass(base, fig).save(os.path.join(OUT, 'glass-player-41.png'))
