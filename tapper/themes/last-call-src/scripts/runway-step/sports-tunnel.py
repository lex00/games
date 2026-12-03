"""sports-tunnel: runway/hood.py OUT.png, as kept. Output hood.png, which the record then mirrors.

hood.py reads the bars' painting by a path under the home (a work folder that is gone): the declared
input bar_all.png is put at that path under the step's own home.
"""
from _step import give, kept, lay

lay()
give('bar_all.png', '~/.gameprinter/work/themes/tapper-pixel/repo/theme/pieces/sports/bar_all.png')
kept('hood.py', 'hood.png')
