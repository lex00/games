"""space-disc: runway/disc.py THEME, as kept. Output theme/pieces/space/disc.png.

disc.py also writes the rail tile t0ee.png from the board's screen in the local kit (the original's pixels),
which is no part of this record. So the script can run to its end, the kit's screen is stood in for by a
black picture of the same size under the step's own home: the tile it then writes is clear and is not an
output. art.txt is stood in for by a file that already has the disc's rules, so none are written.
"""
import os

from PIL import Image

from _step import art_txt, kept, lay, sample

lay('pieces/space')
sample('disc16.png')
art_txt('sdisc\n')
kit = os.path.expanduser('~/.gameprinter/work/theme-kits/tapper/board')
os.makedirs(kit, exist_ok=True)
Image.new('RGB', (512, 480), (0, 0, 0)).save(os.path.join(kit, 'screen_8021.png'))
kept('disc.py', 'theme')
