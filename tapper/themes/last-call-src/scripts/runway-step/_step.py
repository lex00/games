"""What every wrapper in this folder uses to run a kept script of runway/ as an element record's script step.

gp runs a script step in a fresh folder: in/ (the declared inputs, GP_ELEMENT_IN), out/ (empty, the working
folder, GP_ELEMENT_OUT) and script/ (a read-only copy of this folder), with HOME set to that folder
(docs/formats/element.md, "A script step"). The kept scripts were written to run in a checkout: they read
their samples beside themselves (runway/samples), write into a theme folder, and some read or write a work
folder under the home. So a wrapper lays that out inside the step's own folders and then runs the kept
script as it is, a byte copy under kept/:

    out/runway/NAME.py           the copies of kept/, run from here, so samples/ beside them can be filled
    out/runway/samples/NAME.png  a declared input (sample)
    out/theme/...                the theme folder the script is given, with the folders it writes into
    $HOME/.gameprinter/work/...  a work file a script names by the home, made here from a declared input

Nothing outside the step's folder is read or written, and nothing is fetched.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ['GP_ELEMENT_IN']
OUT = os.environ['GP_ELEMENT_OUT']
RUNWAY = os.path.join(OUT, 'runway')
THEME = os.path.join(OUT, 'theme')
# The theme's scale: THEME_SCALE, 2 when it is not set. A wrapper that gives a kept script its sizes gives them
# in the pixels of scale 2 through px(), which multiplies them for another even scale.
K = int(os.environ.get('THEME_SCALE', '2')) // 2


def px(n):
    return str(n * K)


def lay(*folders):
    """The kept scripts copied to out/runway, and the theme's folders made (pieces/space, art/obj ...)."""
    os.makedirs(os.path.join(RUNWAY, 'samples'), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, 'kept'))):
        if f.endswith('.py'):
            shutil.copyfile(os.path.join(HERE, 'kept', f), os.path.join(RUNWAY, f))
    for d in folders:
        os.makedirs(os.path.join(THEME, d), exist_ok=True)


def give(name, to):
    """A declared input put where the script reads it: a path from out/, or from the home with ~/."""
    to = os.path.expanduser(to) if to.startswith('~/') else os.path.join(OUT, to)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(os.path.join(IN, name), to)
    return to


def sample(*names):
    for n in names:
        give(n, f'runway/samples/{n}')


def art_txt(text=''):
    """A stand-in art.txt for a script that also writes rules: the rules are not this record's output."""
    with open(os.path.join(THEME, 'art.txt'), 'w') as f:
        f.write(text)


def kept(script, *args):
    """Run a kept script as it is, from out/, its prints sent to stderr."""
    subprocess.run([sys.executable, os.path.join(RUNWAY, script), *args], cwd=OUT, check=True, stdout=sys.stderr)
