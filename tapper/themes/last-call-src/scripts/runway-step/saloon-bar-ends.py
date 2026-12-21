"""saloon-bar-ends: the saloon bars' round caps, pieces/saloon/bar_ends_9e21.png, bar_ends_a5a1.png,
bar_ends_saloon.png and bar_ends_attract_demo.png, by scripts/scale/bar_caps_at_scale.py T2 THEME N ROOMS as
kept (a byte copy under kept/): where the caps are is read from the overlays of scale 2, and each cap's pixels
are the built room's one tile back along the bar, a little darker toward the tip.

The script reads the room from `gp theme look coverage --rooms`'s pictures, which hold the ROM's board beside
the room and stay outside every repo. Its inputs here are only the room's pixels the caps copy
(room-NAME.png, written by scripts/scale/bar_caps_room_strips.py from those pictures: the theme's own bar
beside each free end, every other pixel clear), laid back in the right half of a picture of the size the
script expects. Inputs: t2-bar_ends_NAME.png (the overlays as they were at scale 2, games commit 834d4eb8's
parent) and room-NAME.png. Outputs theme/pieces/saloon/bar_ends_NAME.png."""
import os

from PIL import Image

from _step import IN, K, OUT, give, kept, lay

lay('pieces/saloon')
rooms = os.path.join(OUT, 'rooms')
os.makedirs(rooms, exist_ok=True)
for n in sorted(os.listdir(IN)):
    if n.startswith('t2-'):
        give(n, f't2/pieces/saloon/{n[3:]}')
    elif n.startswith('room-'):
        strips = Image.open(os.path.join(IN, n)).convert('RGB')
        both = Image.new('RGB', (strips.width * 2, strips.height))
        both.paste(strips, (strips.width, 0))
        both.save(os.path.join(rooms, f'room-screen_{n[5:]}'), compress_level=1)
kept('bar_caps_at_scale.py', 't2', 'theme', str(2 * K), 'rooms')
