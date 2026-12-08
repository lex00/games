"""sports-bar: runway/bar.py OUT.png LEG.png, as kept. Outputs bar_all.png, bar_leg.png.

bar.py takes the theme's scale itself (THEME_SCALE, 2 when it is not set): each picture is 1024 by 960 times the
scale over 2.
"""
from _step import kept, lay

lay()
kept('bar.py', 'bar_all.png', 'bar_leg.png')
