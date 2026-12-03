"""punk-leak: the leak's four pictures of runway/keg.py, as kept. Outputs theme/pieces/punk/leak0.png to leak3.png.

keg.py THEME writes the keg (cut from samples/steelkeg16.png, with a pipe drawn over it) and the leak, a loop
of four pictures drawn from constants with Pillow's ellipse, arc and rectangle: the pool at the keg's foot,
a ring spreading in it, foam flecks and the trickle down the keg's side. The keg is now a prompt record of
its own (punk-keg), so only the leak is made here: keg.leak(n) for n 0 to 3, each mirrored left to right and
saved as keg.main does. keg.py imports flood from paintings16.py, which reads nothing when imported, and
leak() reads no file.
"""
import os

from PIL import Image

from _left import THEME, lay

lay('pieces/punk')
import keg  # noqa: E402

for n in range(4):
    keg.leak(n).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(THEME, f'pieces/punk/leak{n}.png'))
