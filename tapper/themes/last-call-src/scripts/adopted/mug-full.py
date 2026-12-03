"""mug-full: the two full mugs, cut from samples/objects.png by runway/objects.py's own lines (_mugs.py).
Input objects.png (runway/samples/objects.png). Outputs theme/art/obj/mug-0e.png and mug-16.png: cells 2 and 3
of the sheet, mirrored, each fitted into its sprite's measured box, the window in the handle made clear."""
import os

from _adopted import THEME
from _mugs import mugs

mugs(['mug-0e', 'mug-16'], os.path.join(THEME, 'art/obj'))
