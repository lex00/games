"""sports-bleachers: runway/bleachers.py OUT.png, as kept, with its own tier width (48). Output bleachers.png.

bleachers.py takes the theme's scale itself (THEME_SCALE, 2 when it is not set): the picture is 1024 by 960 times
the scale over 2.
"""
from _step import kept, lay, sample

lay()
sample('concrete16.png', 'concrete-fine.png')
kept('bleachers.py', 'bleachers.png')
