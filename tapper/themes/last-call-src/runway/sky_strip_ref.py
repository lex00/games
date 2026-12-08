"""The picture sent to the image model as the shape of the ballpark's sky strip (the record sports-clouds-fine).
    python3 runway/sky_strip_ref.py [OUT.png]      (from this folder; default runway/samples/sky-strip-ref.png)
It runs scripts/lost-code/sports-sky.py at scale 2 in a scratch folder on the samples kept here (sky16.png and
turf16.png, both a model's pictures of ours) and takes its sky.png: the strip of sky, 1024 by 160 for 512 by 80
game pixels, with the three clouds laid on. That strip, twice as large (Pillow LANCZOS), is set across the middle of
a 2048 by 880 picture, rows 280 to 600, and the picture above and below it is filled with the strip's own top and
bottom rows' blue (each row's median), so the model is shown the strip as a band of a wider sky. 2048 by 880 is the
shape of the model's 3840 by 1648, where the band is rows 525 to 1125. Nothing of the original game is read.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'samples', 'sky-strip-ref.png')
with tempfile.TemporaryDirectory() as tmp:
    env = {k: v for k, v in os.environ.items() if k != 'THEME_SCALE'}
    env.update(LOST_IN=os.path.join(HERE, 'samples'), LOST_OUT=tmp)
    subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'lost-code', 'sports-sky.py')], check=True,
                   env=env, cwd=tmp)
    strip = Image.open(os.path.join(tmp, 'sky.png')).convert('RGB')
big = strip.resize((2048, 320), Image.LANCZOS)
a = np.asarray(big)
ref = np.zeros((880, 2048, 3), np.uint8)
ref[:280] = np.median(a[0], axis=0).astype(np.uint8)
ref[600:] = np.median(a[-1], axis=0).astype(np.uint8)
ref[280:600] = a
Image.fromarray(ref, 'RGB').save(out)
