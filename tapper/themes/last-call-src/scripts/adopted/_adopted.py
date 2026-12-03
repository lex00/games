"""What the wrappers of this folder share: the step's two folders, and the kept runway scripts.

gp runs a script step in a fresh folder: in/ (the declared inputs, GP_ELEMENT_IN), out/ (empty, the working
folder, GP_ELEMENT_OUT) and script/ (a read-only copy of this folder), with HOME set to that folder
(docs/formats/element.md, "A script step"). The kept scripts were written to run in a checkout: they read
their samples from a folder build_lib.py names (a work folder that is gone) and write into a theme folder.
A wrapper lays that out inside out/ and runs the kept script's own code, a byte copy under kept/ of the
file of the same name in runway/:

    out/runway/NAME.py           the copies of kept/, importable
    out/runway/samples/NAME.png  a declared input (a sample), where build_lib.load is pointed
    out/theme/...                the theme folder a script is given

By hand, ADOPTED_IN and ADOPTED_OUT name the two folders. Nothing outside them is read or written, and
nothing is fetched.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get('GP_ELEMENT_IN') or os.environ['ADOPTED_IN']
OUT = os.environ.get('GP_ELEMENT_OUT') or os.environ['ADOPTED_OUT']
RUNWAY = os.path.join(OUT, 'runway')
THEME = os.path.join(OUT, 'theme')


def lay(*folders):
    """kept/*.py copied to out/runway and that folder put first on sys.path; the theme's folders made."""
    os.makedirs(os.path.join(RUNWAY, 'samples'), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, 'kept'))):
        if f.endswith('.py'):
            shutil.copyfile(os.path.join(HERE, 'kept', f), os.path.join(RUNWAY, f))
    for d in folders:
        os.makedirs(os.path.join(THEME, d), exist_ok=True)
    if RUNWAY not in sys.path:
        sys.path.insert(0, RUNWAY)


def sample(name):
    """A declared input put in out/runway/samples, and build_lib (as kept) told to read its samples there:
    its R names a work folder that is gone, and load() reads R when it is called."""
    shutil.copyfile(os.path.join(IN, name), os.path.join(RUNWAY, 'samples', name))
    import build_lib
    build_lib.R = os.path.join(RUNWAY, 'samples')
