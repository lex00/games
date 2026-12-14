"""Three pictures of the theme that element records read and that have no record of their own, made at a scale.

    python3 scripts/scale/unrecorded.py OUT_THEME_DIR [SCALE]

SCALE is the theme's scale, 2 when left out (THEME_SCALE is set from it for the scripts run here). Run from
the theme's source folder (last-call-src). Writes into OUT_THEME_DIR/art/obj:

    mug-23.png      a customer's full mug: the full mug mug-0e (scripts/adopted/mug-full.py) cut to its box and
                    fitted into 24 by 32 game pixels, standing on the bottom row. runway/objects.py's lines.
    glass-pour.png  the glass under the tap, as scripts/adopted/mug-clear.py makes it (the record mug-clear,
                    which has made it since 2026-12-14).

At scale 2 mug-23 came out pixel for pixel as the theme had it (checked 2026-12-07). No picture of the game is read, and no call is made.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))


def adopted(script, work, scale):
    """Run a wrapper of scripts/adopted by hand on runway/samples/objects.png, in a folder of its own."""
    i, o = os.path.join(work, script, 'in'), os.path.join(work, script, 'out')
    os.makedirs(i), os.makedirs(o)
    os.symlink(os.path.join(SRC, 'runway', 'samples', 'objects.png'), os.path.join(i, 'objects.png'))
    os.symlink(os.path.join(SRC, 'elements', 'unshipped', 'art', 'obj', 'mug-empty-frosted.png'),
               os.path.join(i, 'mug-empty-frosted.png'))
    env = dict(os.environ, ADOPTED_IN=i, ADOPTED_OUT=o, THEME_SCALE=str(scale), PYTHONDONTWRITEBYTECODE='1')
    env.pop('GP_ELEMENT_IN', None), env.pop('GP_ELEMENT_OUT', None)
    subprocess.run([sys.executable, os.path.join(SRC, 'scripts', 'adopted', script + '.py')], check=True, env=env,
                   stdout=subprocess.DEVNULL)
    return o


def main():
    out = os.path.join(sys.argv[1], 'art', 'obj')
    scale = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    k = scale // 2
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        full = Image.open(os.path.join(adopted('mug-full', work, scale), 'theme/art/obj/mug-0e.png')).convert('RGBA')
        pour = Image.open(os.path.join(adopted('mug-clear', work, scale), 'theme/art/obj/glass-pour.png')).convert('RGBA')
    # objects.py: "A customer's full mug, its foam spilling (23, x 0 to 23): the full mug with its head, in that box."
    c23 = Image.new('RGBA', (64 * k, 64 * k))
    fm = full.crop(full.getbbox())
    f = min(48 * k / fm.width, 64 * k / fm.height)
    fm = fm.resize((round(fm.width * f), round(fm.height * f)), Image.LANCZOS)
    c23.alpha_composite(fm, ((48 * k - fm.width) // 2, 64 * k - fm.height))
    c23.save(os.path.join(out, 'mug-23.png'))
    # The glass under the tap is scripts/adopted/mug-clear.py's own picture since 2026-12-14 (the record mug-clear).
    pour.save(os.path.join(out, 'glass-pour.png'))


if __name__ == '__main__':
    main()
