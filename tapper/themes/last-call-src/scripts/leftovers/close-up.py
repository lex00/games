"""close-up-a04 to close-up-a07: runway/close_up.py, as kept, for one of the bonus round's close-up poses (A04 to A07).

close_up.py SRC THEME reads, for each pose, the pose's picked picture and its frame.json's paste (rect and
fit_to) from SRC/pose-run, and the pose's three fitted pieces from THEME/art, and writes
THEME/art/close/bartender-POSE.png. It loops over all four poses; a record here is one pose, so that a pose
approved again names its own close-up and no other. The wrapper sets close_up.POSES to the one pose and
calls close_up.main as it is.

The step's inputs are pictures only, so what close_up.py reads that is no picture is given in the step's env
and written here as the files the script opens:

    POSE     A04, A05, A06 or A07
    RECT     the paste's rect of pose-run/poses/POSE/frame.json, "x,y,w,h"
    FIT_TO   the paste's fit_to of the same file

    in/picked.png                the pose's approved picture (pose:POSE@SHA), put at src/pose-run/kept/picked.png,
                                 with a poses/POSE.toml that says picked = "picked"
    in/sprite-bonus_object-NN.png  the pose's three fitted pieces, put in theme/art

Output theme/art/close/bartender-POSE.png.
"""
import json
import os
import sys

from _left import OUT, give, lay

pose = os.environ['POSE']
rect = [int(v) for v in os.environ['RECT'].split(',')]
fit_to = [int(v) for v in os.environ['FIT_TO'].split(',')]

lay('art/close')
import close_up  # noqa: E402

parts = close_up.POSES[pose]
close_up.POSES = {pose: parts}
run = os.path.join(OUT, 'src', 'pose-run')
os.makedirs(os.path.join(run, 'poses', pose))
with open(os.path.join(run, 'poses', f'{pose}.toml'), 'w') as f:
    f.write(f'cell = "{pose}"\npicked = "picked"\n')
with open(os.path.join(run, 'poses', pose, 'frame.json'), 'w') as f:
    json.dump({'paste': {'rect': rect, 'fit_to': fit_to}}, f)
give('picked.png', 'src/pose-run/kept/picked.png')
for code in parts:
    give(f'sprite-bonus_object-{code}.png', f'theme/art/sprite-bonus_object-{code}.png')
sys.argv = ['close_up.py', os.path.join(OUT, 'src'), os.path.join(OUT, 'theme')]
sys.stdout = sys.stderr
close_up.main()
