"""mug-full: the two full mugs, cut from samples/objects.png by runway/objects.py's own lines (_mugs.py).
Input objects.png (runway/samples/objects.png). Outputs theme/art/obj/mug-0e.png and mug-16.png: cells 2 and 3
of the sheet, mirrored, each fitted into its sprite's measured box, the window in the handle made clear.
Then scripts/mug_handle.py's own clearing of mug-0e's handle (a byte copy under kept/): the hole of the handle
was opaque white, and the owner approved it see-through on 2026-12-10 ("yes on mug pictures")."""
import os

from _adopted import THEME
from _mugs import mugs

mugs(['mug-0e', 'mug-16'], os.path.join(THEME, 'art/obj'))

import numpy as np
from PIL import Image

import mug_handle  # kept/mug_handle.py, copied beside the other kept scripts by _mugs' lay()

art = os.path.join(THEME, 'art')
new = mug_handle.cleared(art, 'obj/mug-0e.png')
Image.fromarray(np.asarray(new)).save(os.path.join(art, 'obj/mug-0e.png'))
