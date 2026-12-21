"""roundeyed-fronts: the round-eyed alien's arm and legs drawn in front of his mug and glass, and the empty
mug he throws back with his figure cut out of it, by scripts/roundeyed-catch-front.py's own code (a byte copy
under kept/). Inputs: his catching, drinking and throwing pictures in each colour bank
(sprite-customer-e7, -e3 and -e6, -bank0, -bank1 and -bank3) and the empty mug (mug-17.png). Outputs, in
theme/art/drink: catch-front-bankB.png, drink-front-bankB.png and mug-17-behind-bankB-DX.png for DX 0 to 36
by 2. Run again after a refit or a new approval of any of those poses, or a new empty mug."""
import os
import runpy
import shutil
import sys

from _adopted import HERE, IN, THEME

os.makedirs(os.path.join(THEME, 'art/obj'), exist_ok=True)
os.makedirs(os.path.join(THEME, 'art/drink'), exist_ok=True)
for n in sorted(os.listdir(IN)):
    shutil.copyfile(os.path.join(IN, n), os.path.join(THEME, 'art/obj' if n == 'mug-17.png' else 'art', n))

sys.argv = ['roundeyed-catch-front.py', THEME]
runpy.run_path(os.path.join(HERE, 'kept', 'roundeyed-catch-front.py'), run_name='__main__')
