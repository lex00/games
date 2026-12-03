"""space-portfront: runway/portfront.py THEME, as kept. Output theme/pieces/space/portfront.png."""
from _step import give, kept, lay, sample

lay('pieces/space')
sample('collar16.png')
give('bay.png', 'theme/pieces/space/bay.png')
give('bar.png', 'theme/pieces/space/bar.png')
kept('portfront.py', 'theme')
