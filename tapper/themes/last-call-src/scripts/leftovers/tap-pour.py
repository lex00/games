"""tap-pour: runway/tap16.py THEME, as kept, for its two pour pictures. Outputs theme/art/obj/pour-02.png and
pour-05.png.

tap16.py lays the pour glass (THEME/art/obj/glass-pour.png) behind his fist in each of the two pour sprites,
with a hole wherever his approved picture draws (THEME/art/sprite-bartender_part-02.png, pose R07's, and
sprite-bartender_part-05.png, pose R08's), and the spout's end above it. The wrapper puts the inputs in
theme/ and draws the two pour pictures as tap16.main does (the tap's own four are the record tap's). The spout's end is cut from the image model's tap (tap-up, art/obj/tap-ai-up.png)
held to tap16.py's outline, as the record tap's pictures are, so the pour's spout matches the tap's.
"""
import os

from _left import OUT, give, lay, outlined

lay('art/obj', 'pieces/saloon')
give('glass-pour.png', 'theme/art/obj/glass-pour.png')
give('sprite-bartender_part-02.png', 'theme/art/sprite-bartender_part-02.png')
give('sprite-bartender_part-05.png', 'theme/art/sprite-bartender_part-05.png')
give('tap-ai-up.png', 'theme/art/obj/tap-ai-up.png')
import tap16  # noqa: E402
from PIL import Image  # noqa: E402

t = os.path.join(OUT, 'theme')
model_up = Image.open(os.path.join(t, 'art/obj/tap-ai-up.png')).convert('RGBA')
up = outlined(model_up, tap16.tap(tap16.UP))
glass = Image.open(f'{t}/art/obj/glass-pour.png').convert('RGBA')
end = tap16.keep(tap16.shifted(up, -52), tap16.BOX_02)
for part in ('02', '05'):
    his = Image.open(f'{t}/art/sprite-bartender_part-{part}.png').convert('RGBA')
    pour = Image.new('RGBA', (32 * tap16.S, 32 * tap16.S), (0, 0, 0, 0))  # tap16.S: the theme's scale, THEME_SCALE, 2 by default
    pour.alpha_composite(tap16.behind(glass, his))
    pour.alpha_composite(end)
    pour.save(f'{t}/art/obj/pour-{part}.png')
