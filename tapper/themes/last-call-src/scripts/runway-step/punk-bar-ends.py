"""punk-bar-ends: the punk club's smoothed bar ends, pieces/punk/bar_ends_7121.png and bar_ends_78a1.png.

Three kept scripts in the order they were run on the theme (byte copies under kept/):
1. runway/pbar.py THEME: the bars' painting as it was before the kick, which the next step copies pixels from.
2. scripts/scale/bar_ends_at_scale.py T2 THEME N: each overlay made at scale 2 (runway/bar_ends.py, whose inputs
   are gone) says which painting each of its pixels copies; the same pixels are taken from the paintings as they
   are now, at the theme's scale.
3. scripts/punk_bar_kick.py: each bar's kick two board rows higher, the overlays' bottom corners with it (the
   owner, 2026-12-11: "punk bar changes approved").

Inputs: the room's eight paintings and overlays as they were at scale 2 (t2-NAME.png, from games commit
834d4eb8's parent, kept in lost-inputs/scale2/pieces/punk), and floor.png, steel.png and blocks.png as they are
now. Outputs theme/pieces/punk/bar_ends_7121.png and bar_ends_78a1.png."""
import os

from _step import IN, K, OUT, give, kept, lay

lay('pieces/punk')
kept('pbar.py', 'theme')
for n in sorted(os.listdir(IN)):
    if n.startswith('t2-'):
        give(n, f't2/pieces/punk/{n[3:]}')
    else:
        give(n, f'theme/pieces/punk/{n}')
kept('bar_ends_at_scale.py', 't2', 'theme', str(2 * K))
kept('punk_bar_kick.py', OUT)
