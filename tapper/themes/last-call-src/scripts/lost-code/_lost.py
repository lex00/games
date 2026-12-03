"""What the recovered scripts of this folder share: the two folders, and the kept runway scripts some import.

A script here reads every input from IN and writes every output to OUT, by plain file name. Run by gp as an
element record's script step, IN and OUT are GP_ELEMENT_IN and GP_ELEMENT_OUT (docs/formats/element.md,
"A script step"); run by hand, LOST_IN and LOST_OUT.

Several of the session's commands imported runway/object16.py (cut, down) or ran it, and it reads its samples
beside itself (runway/samples/NAME.png). runway() lays that out under OUT/_runway from the byte copies in
kept/ and the samples given in IN, and puts the folder on sys.path, so `from object16 import cut, down` is the
kept script's own code. Nothing outside IN and OUT is read or written, and nothing is fetched.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
RUNWAY = OUT + '_runway/'


def runway(*samples):
    """kept/*.py copied to OUT/_runway, each named sample of IN to OUT/_runway/samples, the folder importable."""
    os.makedirs(RUNWAY + 'samples', exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, 'kept'))):
        if f.endswith('.py'):
            shutil.copyfile(os.path.join(HERE, 'kept', f), RUNWAY + f)
    for n in samples:
        shutil.copyfile(IN + n, RUNWAY + 'samples/' + n)
    if RUNWAY not in sys.path:
        sys.path.insert(0, RUNWAY)
    return RUNWAY


def object16(*args):
    """python3 runway/object16.py ARGS, the kept script as it is, its prints sent to stderr."""
    subprocess.run([sys.executable, RUNWAY + 'object16.py', *args], cwd=OUT, check=True, stdout=sys.stderr)
