"""sports-bar-ends: the ballpark's smoothed bar ends, pieces/sports/bar_ends.png, by
scripts/scale/bar_ends_at_scale.py T2 THEME N as kept (a byte copy under kept/): the overlay made at scale 2
(runway/bar_ends.py, whose inputs are gone) says which painting each of its pixels copies; the same pixels are
taken from the paintings as they are now, at the theme's scale.

Inputs: the room's seven paintings and its overlay as they were at scale 2 (t2-NAME.png, from games commit
834d4eb8's parent, kept in lost-inputs/scale2/pieces/sports), and bar_all.png, backdrop.png and bleachers.png as
they are now. Output theme/pieces/sports/bar_ends.png."""
import os

from _step import IN, K, give, kept, lay

lay('pieces/sports')
for n in sorted(os.listdir(IN)):
    if n.startswith('t2-'):
        give(n, f't2/pieces/sports/{n[3:]}')
    else:
        give(n, f'theme/pieces/sports/{n}')
kept('bar_ends_at_scale.py', 't2', 'theme', str(2 * K))
