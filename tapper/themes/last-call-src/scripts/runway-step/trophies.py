"""trophies: runway/object16.py, as kept, three times. Outputs buck.png, buck_right.png, moose.png.

The moose hangs on the left wall, so it is the sample turned round: the script's own `flip`.
"""
from _step import kept, lay, sample

lay()
sample('jackalope16.png', 'moose16.png')
kept('object16.py', 'jackalope16', 'buck.png', '152', '240')
kept('object16.py', 'jackalope16', 'buck_right.png', '124', '196')
kept('object16.py', 'moose16', 'moose.png', '150', '166', 'flip')
