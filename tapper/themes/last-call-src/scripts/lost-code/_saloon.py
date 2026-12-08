"""What saloon-bar-tiles.py, bonus-counter.py and saloon-floor-edges.py share to take the theme's scale.

The three were written in the pixels of scale 2, 32 to a cell. K is the scale over 2 (THEME_SCALE, 2 when it is
not set). With K = 1 every helper here does what the script's own line did, so the pictures of scale 2 come out
byte for byte. Over 2:

- before(): the bar's top, front and foot as runway/build.py first cut them from samples/materials.png, dark,
  before the bar was made deeper and before the mahogany. At scale 2 the top and the front are the two kept
  pictures of commit 3fa388f (IN/t001-before.png or t001.png, and t01b), which build.py still gives byte for
  byte; over 2 the kept copy of build.py is run with --tiles at twice the scale, so a part that is stretched
  after has the swatch's own pixels to stretch from. The foot comes from that run at every scale, since the
  theme's own t01a is red now and the counter's front must be made from the dark one and turned red once.
- cut(): a box of a tile brought to a size, both in the numbers of scale 2. At scale 2 it is the crop and the
  resize the script had; over 2 it is the same box of the larger tile brought to the larger size with LANCZOS.
- at(): the place of a pixel of the larger picture in the numbers of scale 2, measured at the pixel's middle,
  so a rule written as "x < 30 - y" draws its slant in steps of one pixel of the larger picture.
- fit(): a theme picture given as an input, brought to the cell's size at this scale whatever size the theme
  holds it at (it is that size already when the records are built in order).
- mahogany(): the rule of kept/mahogany.py.
"""
import os
import shutil
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'kept'))
from mahogany import mahogany as _mahogany  # noqa: E402

IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
K = int(os.environ.get('THEME_SCALE', '2')) // 2
Q = 1 if K == 1 else 2          # how many times finer than the cell the tiles of before() are
C = 32 * K                      # a cell


def at(v):
    """Pixel v of the larger picture in the numbers of scale 2 (its middle); v itself at scale 2."""
    return v if K == 1 else (v + 0.5) / K - 0.5


def fit(im, w=32, h=32):
    im = im.convert('RGBA')
    size = (w * K, h * K)
    if im.size == size:
        return im
    return im.resize(size, Image.BOX if im.width > size[0] else Image.NEAREST)


def cut(src, box, size=None, filt=Image.NEAREST):
    """src.crop(box).resize(size, filt) in the numbers of scale 2; src is a tile of before() over scale 2."""
    if K == 1:
        im = src.crop(box)
        return im.resize(size, filt) if size else im
    f = src.width // 32
    size = size or (box[2] - box[0], box[3] - box[1])
    return src.crop(tuple(v * f for v in box)).resize((size[0] * K, size[1] * K), Image.LANCZOS)


def before(first_names=('t001-before.png', 't01b-before.png')):
    """(top, front, foot): the dark tiles as build.py cut them, Q times finer than a cell."""
    work = OUT + '_build/'
    os.makedirs(work + 'runway/samples', exist_ok=True)
    os.makedirs(work + 'tiles', exist_ok=True)
    for f in ('build.py', 'mahogany.py'):
        shutil.copyfile(os.path.join(HERE, 'kept', f), work + 'runway/' + f)
    shutil.copyfile(IN + 'materials.png', work + 'runway/samples/materials.png')
    env = dict(os.environ, THEME_SCALE=str(2 * K * Q))
    subprocess.run([sys.executable, work + 'runway/build.py', 'tiles', '--tiles'], cwd=work, env=env, check=True,
                   stdout=sys.stderr)
    got = [Image.open(work + f'tiles/{n}.png').convert('RGBA') for n in ('t001', 't01b', 't01a')]
    if K == 1:
        got[0] = Image.open(IN + first_names[0]).convert('RGBA')
        got[1] = Image.open(IN + first_names[1]).convert('RGBA')
    for im in got:
        im.load()
    shutil.rmtree(work)
    return got


def cell(tile):
    """A tile of before() at the cell's own size, for a rule that reads it pixel by pixel."""
    return tile if tile.width == C else tile.resize((C, C), Image.BOX)


def mahogany(im):
    return _mahogany(im)[0]
