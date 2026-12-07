"""beer-layers: the part of runway/objects.py, as kept, that cuts the beer's layers and the foam from the full mug.

objects.py whole can't run: it names a work folder that is gone and measures the lifted sprites. Its lines
from `fa = np.asarray(full)...` to the foam's save read only the full mug's picture (the input mug-0e.png)
and constants, so those lines are run alone, with `full` the input and `O` the working folder.
Outputs beer-7f.png, beer-21.png, beer-0b.png, beer-0c.png, foam-0d.png.
"""
import os

import numpy as np
from PIL import Image

from _step import HERE, IN

src = open(os.path.join(HERE, 'kept', 'objects.py')).read().split('\n')
first = next(i for i, line in enumerate(src) if line.startswith('fa = np.asarray(full)'))
last = next(i for i, line in enumerate(src) if 'foam-0d.png' in line and '.save(' in line)
K = int(os.environ.get('THEME_SCALE', '2')) // 2  # objects.py's lines read K: 1 at the theme's scale 2
scope = {'K': K, 'np': np, 'Image': Image, 'full': Image.open(os.path.join(IN, 'mug-0e.png')).convert('RGBA'), 'O': '.', 'lines': []}
exec(compile('\n'.join(src[first:last + 1]), 'objects.py', 'exec'), scope)
