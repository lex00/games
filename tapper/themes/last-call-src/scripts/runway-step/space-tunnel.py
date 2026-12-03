"""space-tunnel: the three kept scripts that make the tunnel, in the order they were run.

refit_bay.py cuts samples/bay16b.png to the work file bay-solid.png, port.py opens the port in it and
writes theme/pieces/space/bay.png, and tunnel_lamps.py dims the lamps on it and writes lamps0..4.png and
none.png. The work folder the last two name by the home is made under the step's own home.
"""
import os

from _step import kept, lay, sample

lay('pieces/space')
sample('bay16b.png')
work = os.path.expanduser('~/.gameprinter/work/themes/last-call-floor')
os.makedirs(work, exist_ok=True)
kept('refit_bay.py', os.path.join(work, 'bay-solid.png'))
kept('port.py', 'theme')
kept('tunnel_lamps.py', 'theme')
