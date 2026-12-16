"""mug-clear: the three empty mugs as clear glass, and the glass under the tap. Inputs objects.png
(runway/samples/objects.png), mug-empty-frosted.png (the element mug-empty's picture) and mug-tipped.png
(the element mug-tipped's picture). Outputs
theme/art/obj/mug-17.png, mug-10.png, mug-14.png and glass-pour.png.

The upright empty mug is the element mug-empty's: the image model's mug, made on the theme's magenta ground
so the opening inside its handle is clear (the owner, 2026-12-14; the sheet's mug was made on white and its
handle's opening stayed white in every picture made from it). It is laid in frosted/mug-17.png, where the
sheet's cell 5 was. mug-10 is frosted/mug-17.png turned 45 degrees, by runway/objects.py's own lines
(_mugs.py). Then runway/clear_mugs.py as kept, its clear(path, 2) for each of the two.

mug-14, the tipped mug that spills its beer, is the element mug-tipped's picture as that record makes it,
fitted in the sprite's box already (the owner, 2026-12-15, of the pictures on the pending page: "all the
new sprites look good"). Until then it was the sheet's cell 4, cleared like the others; the model's glass
is clear as made, so it is written as it is. The upright mug's handle (the columns left of its wall) stays whole glass: clear()
finds the inside by colour and would thin the handle's pale middle.

glass-pour.png is the same upright mug with its inside fainter and no sheen, so the beer drawn in it shows:
clear() with TINT 0.06 and no SHEEN. Until 2026-12-14 it was the frosted mug with a fixed box made faint
(scripts/scale/unrecorded.py), and no record made it.
"""
import os

from PIL import Image

from _adopted import IN, OUT, THEME
from _mugs import K, S, mugs

frosted = os.path.join(OUT, 'frosted')
os.makedirs(frosted, exist_ok=True)
new = Image.open(os.path.join(IN, 'mug-empty-frosted.png')).convert('RGBA')
if new.size != (32 * S, 32 * S):
    new = new.resize((32 * S, 32 * S), Image.LANCZOS)
new.save(f'{frosted}/mug-17.png')
mugs(['mug-10'], frosted)                # mug-10 is read from frosted/mug-17.png
import clear_mugs  # noqa: E402  (kept/clear_mugs.py, laid in out/runway by mugs)

HANDLE = 13 * S // 2                     # the upright mug's wall starts here: 52 of 256 at scale 8
handle = new.crop((0, 0, HANDLE, 32 * S))
os.makedirs(os.path.join(THEME, 'art/obj'), exist_ok=True)
tipped = Image.open(os.path.join(IN, 'mug-tipped.png')).convert('RGBA')
assert tipped.size == (32 * S, 32 * S), tipped.size
tipped.save(os.path.join(THEME, 'art/obj', 'mug-14.png'))
for n in ('mug-17', 'mug-10'):
    im, k = clear_mugs.clear(f'{frosted}/{n}.png', 2 * K)  # the depth in pixels: 2 at scale 2
    if n == 'mug-17':
        im.paste(handle, (0, 0))
    im.save(os.path.join(THEME, 'art/obj', f'{n}.png'))
clear_mugs.TINT, clear_mugs.SHEEN = 0.06, []
im, k = clear_mugs.clear(f'{frosted}/mug-17.png', 2 * K)
im.paste(handle, (0, 0))
im.save(os.path.join(THEME, 'art/obj', 'glass-pour.png'))
