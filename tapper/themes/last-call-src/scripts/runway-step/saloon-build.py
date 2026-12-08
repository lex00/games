"""saloon-tiles and saloon-pieces: runway/build.py OUT_DIR, as kept, run from the folder that holds runway/.

Outputs theme/pieces/saloon/NAME.png. build.py writes more than the two records name (the bar's tiles, the
cask, the leant paintings, theme/art/tap09.png, theme/pieces/front/paintingNN.png): later work replaced
those, and they are not outputs here.

The kept script reads THEME_SCALE itself (the step's env passes through to it) and writes every picture K
times as large, K the scale over 2. It imports kept/mahogany.py, which lay() copies beside it.
"""
from _step import kept, lay, sample

lay('pieces/saloon', 'art')
sample('materials.png', 'pieces.png', 'cask2.png', 'paintings.png', 'sign.png')
kept('build.py', 'theme/pieces/saloon')
