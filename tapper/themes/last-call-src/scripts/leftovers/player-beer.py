"""drink-player-beer: runway/player_beer.py THEME, as kept. Outputs theme/art/drink/beer-player-41-1.png to -6.png.

player_beer.py reads THEME/art/drink/glass-player-41.png and his two approved pictures of pose R14,
THEME/art/sprite-player-41.png and sprite-bartender_part-24.png, and imports three constants of drinkmug.py
(ART_W, BAND_ROWS, BAND_X), which imports the list DRINK of drinkers.py. Importing those two reads no file:
the kit's paths drinkers.py names are opened only by its own main, which is not called. The wrapper puts the
three inputs in theme/art and calls player_beer.write as its own __main__ does; the art.txt lines it prints
are not this record's output.
"""
import os
import sys

from _left import OUT, give, lay

lay('art/drink')
give('glass-player-41.png', 'theme/art/drink/glass-player-41.png')
give('sprite-player-41.png', 'theme/art/sprite-player-41.png')
give('sprite-bartender_part-24.png', 'theme/art/sprite-bartender_part-24.png')
import player_beer  # noqa: E402

sys.stdout = sys.stderr
player_beer.write(os.path.join(OUT, 'theme'))
