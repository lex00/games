"""trophies: runway/object16.py, as kept, three times. Outputs buck.png, buck_right.png, moose.png.

The moose hangs on the left wall, so it is the sample turned round: the script's own `flip`.
"""
from _step import kept, lay, px, sample

lay()
sample('jackalope16.png', 'moose16.png')
kept('object16.py', 'jackalope16', 'buck.png', px(152), px(240))
kept('object16.py', 'jackalope16', 'buck_right.png', px(124), px(196))
kept('object16.py', 'moose16', 'moose.png', px(150), px(166), 'flip')
