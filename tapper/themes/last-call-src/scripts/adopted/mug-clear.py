"""mug-clear: the three empty mugs as clear glass. Input objects.png (runway/samples/objects.png).
Outputs theme/art/obj/mug-17.png, mug-10.png and mug-14.png.

First the frosted pictures runway/objects.py made, by its own lines (_mugs.py), into frosted/: mug-14 and
mug-17 from cells 4 and 5 of the sheet, mug-10 from mug-17 turned 45 degrees. They are byte for byte the
files of games commit 3fa388f, the theme's frosted mugs before clear_mugs.py ran (b789cbf); the work folder
it read them from then (mugs-before) is gone. Then runway/clear_mugs.py as kept, its clear(path, 2) for
each, in the order of its WHOLE list. clear_mugs.py's main also clears mug-24, mug-59 and the three shards,
which are not this record's pictures and are not made here.
"""
import os

from _adopted import OUT, THEME
from _mugs import K, mugs

frosted = os.path.join(OUT, 'frosted')
mugs(['mug-14', 'mug-17', 'mug-10'], frosted)
import clear_mugs  # noqa: E402  (kept/clear_mugs.py, laid in out/runway by mugs)

os.makedirs(os.path.join(THEME, 'art/obj'), exist_ok=True)
for n in ('mug-17', 'mug-10', 'mug-14'):
    im, k = clear_mugs.clear(f'{frosted}/{n}.png', 2 * K)  # the depth in pixels: 2 at scale 2
    im.save(os.path.join(THEME, 'art/obj', f'{n}.png'))
