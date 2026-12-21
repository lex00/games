"""mug-23: a guest's full mug, its foam spilling. The full mug as runway/objects.py's own lines cut it from
samples/objects.png (_mugs.py, mug-0e before its handle is cleared), cut to its box and fitted into 24 by 32
game pixels standing on the bottom row (objects.py: "A customer's full mug, its foam spilling (23, x 0 to 23):
the full mug with its head, in that box"; scripts/scale/unrecorded.py made it so with no record). Then
scripts/mug_handle.py's own clearing of its handle's hole (a byte copy under kept/), which the owner approved
see-through on 2026-12-10 ("yes on mug pictures"). Input objects.png. Output theme/art/obj/mug-23.png."""
import os

import numpy as np
from PIL import Image

from _adopted import OUT, THEME
from _mugs import S, mugs

k = S // 2
work = os.path.join(OUT, 'full')
os.makedirs(work, exist_ok=True)
mugs(['mug-0e'], work)
full = Image.open(os.path.join(work, 'mug-0e.png')).convert('RGBA')
c23 = Image.new('RGBA', (64 * k, 64 * k))
fm = full.crop(full.getbbox())
f = min(48 * k / fm.width, 64 * k / fm.height)
fm = fm.resize((round(fm.width * f), round(fm.height * f)), Image.LANCZOS)
c23.alpha_composite(fm, ((48 * k - fm.width) // 2, 64 * k - fm.height))
art = os.path.join(THEME, 'art')
os.makedirs(os.path.join(art, 'obj'), exist_ok=True)
c23.save(os.path.join(art, 'obj/mug-23.png'))

import mug_handle  # noqa: E402  (kept/mug_handle.py, on the path after mugs' lay())

Image.fromarray(np.asarray(mug_handle.cleared(art, 'obj/mug-23.png'))).save(os.path.join(art, 'obj/mug-23.png'))
