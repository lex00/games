"""mug-held: the full mug in a guest's hand, by scripts/mug_handle.py's own held() (a byte copy under kept/):
art/obj/mug-23.png with its handle's hole cleared, and the mug's pixels removed where a guest's fist is (every
art/sprite-*customer-23*.png, grown by 2 pixels), so the fist closes round the handle. The owner approved it on
2026-12-10 ("yes on mug pictures"). Inputs mug-23.png and the fists' pictures. Output theme/art/obj/mug-held.png."""
import os
import shutil

from PIL import Image

from _adopted import IN, THEME, lay

lay('art/obj')
for n in sorted(os.listdir(IN)):
    shutil.copyfile(os.path.join(IN, n), os.path.join(THEME, 'art/obj' if n == 'mug-23.png' else 'art', n))

import mug_handle  # noqa: E402  (kept/mug_handle.py, on the path after lay())

art = os.path.join(THEME, 'art')
Image.fromarray(mug_handle.held(art)).save(os.path.join(art, 'obj/mug-held.png'))
