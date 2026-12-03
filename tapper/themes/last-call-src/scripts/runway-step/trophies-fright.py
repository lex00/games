"""trophies-fright: runway/ohno.py THEME, as kept. Outputs theme/pieces/saloon/buck_right_oh.png, moose_oh.png."""
from _step import give, kept, lay, sample

lay('pieces/saloon')
sample('jackalope16.png', 'jackalope16-ohno.png', 'moose16.png', 'moose16-ohno.png')
give('buck_right.png', 'theme/pieces/saloon/buck_right.png')
give('moose.png', 'theme/pieces/saloon/moose.png')
kept('ohno.py', 'theme')
