"""What the wrappers of this folder share: the step's two folders, and the kept runway scripts.

gp runs a script step in a fresh folder: in/ (the declared inputs, GP_ELEMENT_IN), out/ (empty, the working
folder, GP_ELEMENT_OUT) and script/ (a read-only copy of this folder), with HOME set to that folder
(docs/formats/element.md, "A script step"). The kept scripts were written to run in a checkout, on a theme
folder they are given. A wrapper lays that out inside out/ and runs the kept script's own code, a byte copy
under kept/ of the file of the same name in runway/:

    out/runway/NAME.py   the copies of kept/, importable
    out/theme/...        the theme folder a script is given, with each declared input where the script reads it

By hand, LEFT_IN and LEFT_OUT name the two folders. Nothing outside them is read or written, and nothing is
fetched.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get('GP_ELEMENT_IN') or os.environ['LEFT_IN']
OUT = os.environ.get('GP_ELEMENT_OUT') or os.environ['LEFT_OUT']
RUNWAY = os.path.join(OUT, 'runway')
THEME = os.path.join(OUT, 'theme')


def lay(*folders):
    """kept/*.py copied to out/runway and that folder put first on sys.path; the theme's folders made."""
    os.makedirs(RUNWAY, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, 'kept'))):
        if f.endswith('.py'):
            shutil.copyfile(os.path.join(HERE, 'kept', f), os.path.join(RUNWAY, f))
    for d in folders:
        os.makedirs(os.path.join(THEME, d), exist_ok=True)
    if RUNWAY not in sys.path:
        sys.path.insert(0, RUNWAY)


def give(name, to):
    """A declared input put where the script reads it, a path from out/."""
    to = os.path.join(OUT, to)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(os.path.join(IN, name), to)
    return to


def outlined(model, script):
    """The model's picture inside the script's outline: every pixel the script draws, and no other. A pixel the
    model left clear, or tinted by its magenta backdrop (red and blue well over green), takes the script's own."""

    def keyed(c):
        return c[3] == 0 or (c[0] > 120 and c[2] > 100 and c[1] < c[0] * 0.6)

    from PIL import Image
    out = Image.new('RGBA', script.size, (0, 0, 0, 0))
    mp, sp, op = model.load(), script.load(), out.load()
    for y in range(script.size[1]):
        for x in range(script.size[0]):
            if sp[x, y][3] > 0:
                op[x, y] = sp[x, y] if keyed(mp[x, y]) else mp[x, y][:3] + (255,)
    return out
