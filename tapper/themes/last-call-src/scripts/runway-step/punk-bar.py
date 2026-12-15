"""punk-bar: runway/pbar.py THEME, as kept, then scripts/punk_bar_kick.py (a byte copy under kept/) on it: each
bar's kick two board rows higher, floor in the rows it leaves (the owner, 2026-12-11: "punk bar changes
approved"). Input floor.png (theme/pieces/punk/floor.png). Output theme/pieces/punk/bar.png.

punk_bar_kick.py also moves the corners of the two bar_ends pieces, which are not this record's: it is given
two empty ones here, which it leaves as they are, and they are removed after."""
import os

from PIL import Image

from _step import OUT, THEME, give, kept, lay

lay('pieces/punk')
kept('pbar.py', 'theme')
give('floor.png', 'theme/pieces/punk/floor.png')
ends = [os.path.join(THEME, 'pieces/punk', n) for n in ('bar_ends_7121.png', 'bar_ends_78a1.png')]
for e in ends:
    Image.new('RGBA', (4096, 3840), (0, 0, 0, 0)).save(e)
kept('punk_bar_kick.py', OUT)
for e in ends + [os.path.join(THEME, 'pieces/punk/floor.png')]:
    os.remove(e)
