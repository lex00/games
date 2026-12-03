"""space-craft: runway/craft.py THEME, as kept. Outputs theme/pieces/space/craft0..2.png."""
from _step import art_txt, kept, lay, sample

lay('pieces/space')
sample('hovercraft16.png')
art_txt()
kept('craft.py', 'theme')
