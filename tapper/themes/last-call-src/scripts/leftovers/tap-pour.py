"""tap-pour: runway/tap16.py THEME, as kept, for its two pour pictures. Outputs theme/art/obj/pour-02.png and
pour-05.png.

tap16.py lays the pour glass (THEME/art/obj/glass-pour.png) behind his fist in each of the two pour sprites,
with a hole wherever his approved picture draws (THEME/art/sprite-bartender_part-02.png, pose R07's, and
sprite-bartender_part-05.png, pose R08's), and the spout's end above it. The wrapper puts the three inputs in
theme/ and runs tap16.main whole: it writes the four tap pictures too, which are the record tap's and are
not declared outputs here.
"""
import os
import sys

from _left import OUT, give, lay

lay('art/obj', 'pieces/saloon')
give('glass-pour.png', 'theme/art/obj/glass-pour.png')
give('sprite-bartender_part-02.png', 'theme/art/sprite-bartender_part-02.png')
give('sprite-bartender_part-05.png', 'theme/art/sprite-bartender_part-05.png')
import tap16  # noqa: E402

sys.argv = ['tap16.py', os.path.join(OUT, 'theme')]
sys.stdout = sys.stderr
tap16.main()
