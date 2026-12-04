"""drink-guest-beer: runway/guest_beer.py THEME GLASS none guest, as kept. Outputs
theme/art/drink/beer-guest-1.png to -6.png: the attract mode's beer every drinker shares, cut round no
figure.

guest_beer.py reads the guests' glass (THEME/art/drink/glass-24.png) and imports three constants of
drinkmug.py (ART_W, BAND_ROWS, BAND_X) and two functions of player_beer.py (beer, inside), which read no
file on import. The wrapper puts the glass in theme/art and calls guest_beer.write as its own __main__
does.
"""
import os
import sys

from _left import OUT, give, lay

lay('art/drink')
give('glass-24.png', 'theme/art/drink/glass-24.png')
import guest_beer  # noqa: E402

sys.stdout = sys.stderr
t = os.path.join(OUT, 'theme')
guest_beer.write(t, f'{t}/art/drink/glass-24.png', 'none', 'guest')
