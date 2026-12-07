"""drink-guest-beer-batter-bank1: runway/guest_beer.py THEME GLASS FIGURE batter-bank1, as kept. Outputs
theme/art/drink/beer-batter-bank1-1.png to -6.png.

guest_beer.py reads the guests' glass (THEME/art/drink/glass-24.png) and batter-bank1's (the second room's ball player with a bat, bank 1) approved
drinking picture (THEME/art/sprite-customer-b1-bank1.png, pose DQ01), and imports three constants of
drinkmug.py (ART_W, BAND_ROWS, BAND_X) and two functions of player_beer.py (beer, inside), which read no
file on import. The wrapper puts the two inputs in theme/art and calls guest_beer.write as its own
__main__ does. Written by runway/new_guest_beer.py.
"""
import os
import sys

from _left import OUT, give, lay

lay('art/drink')
give('glass-24.png', 'theme/art/drink/glass-24.png')
give('sprite-customer-b1-bank1.png', 'theme/art/sprite-customer-b1-bank1.png')
import guest_beer  # noqa: E402

sys.stdout = sys.stderr
t = os.path.join(OUT, 'theme')
guest_beer.write(t, f'{t}/art/drink/glass-24.png', f'{t}/art/sprite-customer-b1-bank1.png', 'batter-bank1')
