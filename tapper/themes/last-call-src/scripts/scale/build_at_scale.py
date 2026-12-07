"""Build the theme's pictures that are not poses at another scale, into a folder outside the theme.

    python3 scripts/scale/build_at_scale.py OUT_DIR [--scale 8] [--poses FITTED_THEME_DIR] [--theme THEME_DIR]
                                            [--gp PATH] [--plan] [ID...]

Run from the theme's source folder (last-call-src), with GP_GAMES_DIR set as for any gp command. It makes no
paid call and changes nothing in the theme or in this folder:

    OUT_DIR/src      a copy of this folder for `gp theme element build --src`: the element records rewritten for
                     the scale (below), the scripts copied, runway/, lost-inputs/, pose-run/ and elements/kept
                     linked
    OUT_DIR/work     a copy of the theme (../last-call/theme, or --theme: a copy taken while approvals are
                     landing in the theme) the build reads its inputs from and writes into
    OUT_DIR/theme    what was built, by the paths the theme has: only the pictures made at the scale
    OUT_DIR/built.txt, stand-ins.txt, build.log

How the scale enters a record (the format, gp-element 1, has no scale of its own: see README of this folder):

    env     a record whose script takes the scale: `[step.env] THEME_SCALE = "N"` is added to each script step,
            and every size, place and box of its other steps and of its outputs is multiplied by N/2
    closed  a record with no script: every `size`, `at` and `box` of its steps, its outputs' sizes and a nudge's
            `by` multiplied by N/2. The source (a model's kept result, a pose's kept picture) is read whole, so
            the picture is cut from it that much larger
    block   a record whose picture is drawn at scale 2 by rule (a drawn source, or a script with no scale): left
            as it is, and one `scale` step with `filter = "nearest"` added for each output. Nothing is gained
            but the pixel size
    (none)  every other record is left out: its pictures stay at scale 2

A record reads pictures of the theme (`theme:art/...`): the poses' pictures among them must be at the scale
too. --poses names a theme folder fitted at the scale (its art/NAME.png are taken by name). A picture it lacks
is enlarged from the theme's own with no smoothing and listed in stand-ins.txt: the result is then right in
place and shape and wrong in detail. mug-23.png and glass-pour.png, which no record makes, are made by
unrecorded.py; break-fall.png by a record written here from break-burst's steps with the backdrop found by
itself (at scale 2 it is the theme's picture but for a mean of 0.42 a channel on a fifth of its pixels: the
theme's was cut with `gp theme look cut`, which kept no record).
"""
import os
import re
import shutil
import subprocess
import sys
import tomllib

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
THEME = os.path.join(os.path.dirname(SRC), 'last-call', 'theme')

ENV = """mug-full mug-clear font beer-layers drink-bands drink-glass drink-glass-guest drink-player-beer
tap tap-pour tap-pour-stream hand-22 close-up-a04 close-up-a05 close-up-a06 close-up-a07 tip bonus-fountain
bonus-spray bonus-cans saloon-lamps sports-blimp sports-umbrella trophies trophies-fright trophies-hearts""".split()
CLOSED = 'tap-up tap-pulled break-burst break-shatter break-fall break-fall-flipped mug-held cask cart punk-keg hover-keg-long'.split()
BLOCK = 'tap-stream'.split()
# The break's fall, which has no record: break-burst's steps on the kept result, to the size the theme has.
BREAK_FALL = '''format = "gp-element 1"
id = "break-fall"
note = "Written by scripts/scale/build_at_scale.py: the breaking glass's fall, cut from its kept result (pose-run/free/break-fall.png) by break-burst's steps."
class = "item"

[source]
kind = "derived"

[[source.input]]
name = "fall"
sha256 = "unknown"
from = "file:pose-run/free/break-fall.png"

[[step]]
op = "key"
as = "keyed"
color = "auto"
rim = true

[[step]]
op = "cut"
on = "keyed"
as = "object"
objects = "all"

[[step]]
op = "scale"
on = "object"
as = "small"
size = [160, 112]
filter = "area_hard"

[[output]]
file = "art/obj/break-fall.png"
from = "small"
size = [160, 112]
sha256 = "0000000000000000000000000000000000000000000000000000000000000000"
feeds = []
'''


def mode(rid):
    if rid in ENV or rid.startswith('drink-guest-beer'):
        return 'env'
    return 'closed' if rid in CLOSED else 'block' if rid in BLOCK else None


def times(line, k):
    """The numbers of a `key = [a, b, ...]` line multiplied by k."""
    head, body = line.split('[', 1)
    nums = [int(v) * k for v in body.split(']')[0].split(',')]
    return f"{head}[{', '.join(str(n) for n in nums)}]"


def rewrite(text, how, scale):
    k = scale // 2
    lines = text.split('\n')
    if how == 'block':
        rec = tomllib.loads(text)
        steps, out, i = [], [], 0
        for o in rec['output']:
            w, h = o['size']
            steps.append(f'[[step]]\nop = "scale"\non = "{o["from"]}"\nas = "{o["from"]}-x{k}"\nsize = [{w * k}, {h * k}]\nfilter = "nearest"\n')
        first = lines.index('[[output]]')
        tail = '\n'.join(lines[first:])
        for o in rec['output']:
            tail = tail.replace(f'from = "{o["from"]}"\nsize = [{o["size"][0]}, {o["size"][1]}]',
                                f'from = "{o["from"]}-x{k}"\nsize = [{o["size"][0] * k}, {o["size"][1] * k}]')
        return '\n'.join(lines[:first]) + '\n'.join(steps) + '\n' + tail
    out, section, script, has_env = [], '', False, False
    for n, line in enumerate(lines):
        if line.startswith('['):
            # a script step's env goes before its first table of inputs or outputs
            if section == '[[step]]' and script and not has_env and line != '[step.env]':
                out += ['[step.env]', f'THEME_SCALE = "{scale}"', '']
                has_env = True
            if line == '[[step]]':
                rest = '\n'.join(lines[n + 1:]).split('\n[[step]]')[0].split('\n[[output]]')[0]
                script, has_env = 'op = "script"' in rest, False
            section = line
            out.append(line)
            if line == '[step.env]' and script:
                out.append(f'THEME_SCALE = "{scale}"')
                has_env = True
            continue
        key = line.split(' = ')[0]
        if (section in ('[[step]]', '[[step.layer]]') and key in ('size', 'at', 'box')) or \
           (section == '[[output]]' and key == 'size') or (section == '[[shown_with]]' and key == 'at') or \
           (section == '[source.nudge]' and key == 'by'):
            line = times(line, k)
        out.append(line)
    return '\n'.join(out)


def main():
    args = sys.argv[1:]
    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            v = args[i + 1]
            del args[i:i + 2]
            return v
        return default
    scale = int(opt('--scale', '8'))
    poses = opt('--poses')
    global THEME
    THEME = os.path.abspath(opt('--theme', THEME))
    gp = opt('--gp', os.path.expanduser('~/.gameprinter/bin/gp'))
    plan = '--plan' in args
    if plan:
        args.remove('--plan')
    out, ids = os.path.abspath(args[0]), args[1:]
    k = scale // 2
    assert scale % 2 == 0 and scale >= 2, 'the scale is an even number, 2 or more'
    assert not os.path.commonpath([out, os.path.dirname(SRC)]) == os.path.dirname(SRC), 'OUT_DIR is outside the theme and its source'
    recs = {}
    for f in sorted(os.listdir(os.path.join(SRC, 'elements'))):
        if f.endswith('.toml'):
            recs[f[:-5]] = open(os.path.join(SRC, 'elements', f)).read()
    recs['break-fall'] = BREAK_FALL
    todo = [r for r in recs if mode(r) and (not ids or r in ids)]
    if plan:
        for r in recs:
            print(f'{mode(r) or "left at scale 2":16} {r}')
        return
    src, work, res = (os.path.join(out, d) for d in ('src', 'work', 'theme'))
    for d in (src, work, res):
        if os.path.exists(d):
            sys.exit(f'{d} is there already: give an empty OUT_DIR')
    os.makedirs(os.path.join(src, 'elements'))
    owner = {o['file']: r for r in todo for o in tomllib.loads(recs[r])['output']}
    for r in todo:
        text = rewrite(recs[r], mode(r), scale)
        # a picture of the theme that a record built here makes is read from that record, so it is built first
        text = re.sub(r'from = "theme:([^"]+)"', lambda m: f'from = "element:{owner[m[1]]}#{m[1]}"' if m[1] in owner and owner[m[1]] != r else m[0], text)
        with open(os.path.join(src, 'elements', r + '.toml'), 'w') as f:
            f.write(text)
    shutil.copytree(os.path.join(SRC, 'scripts'), os.path.join(src, 'scripts'), ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(os.path.join(SRC, 'elements', 'shapes'), os.path.join(src, 'elements', 'shapes'))
    os.symlink(os.path.join(SRC, 'elements', 'kept'), os.path.join(src, 'elements', 'kept'))
    for d in ('runway', 'lost-inputs', 'pose-run'):
        os.symlink(os.path.join(SRC, d), os.path.join(src, d))
    shutil.copytree(THEME, work)
    # the theme's pictures the records read: at the scale from --poses, else enlarged as stand-ins
    made = {o['file'] for r in todo for o in tomllib.loads(recs[r])['output']} | {'art/obj/mug-23.png', 'art/obj/glass-pour.png'}
    reads = set()
    for r in todo:
        rec = tomllib.loads(recs[r])
        for i in rec['source'].get('input', []) + [i for s in rec.get('step', []) for i in s.get('inputs', [])]:
            if i['from'].startswith('theme:') and i['from'][6:] not in made:
                reads.add(i['from'][6:])
    stand = []
    for p in sorted(reads):
        fitted = os.path.join(poses, p) if poses else None
        im = Image.open(os.path.join(THEME, p))
        if fitted and os.path.exists(fitted) and Image.open(fitted).size == (im.width * k, im.height * k):
            shutil.copyfile(fitted, os.path.join(work, p))
        else:
            im.convert('RGBA').resize((im.width * k, im.height * k), Image.NEAREST).save(os.path.join(work, p))
            stand.append(p)
    with open(os.path.join(out, 'stand-ins.txt'), 'w') as f:
        f.write(''.join(p + '\n' for p in stand))
    subprocess.run([sys.executable, os.path.join(HERE, 'unrecorded.py'), work, str(scale)], check=True, cwd=SRC)
    cmd = [gp, 'theme', 'element', 'build', 'tapper', 'last-call', '--run-scripts', '--write', '--src', src, '--theme-dir', work] + todo
    with open(os.path.join(out, 'build.log'), 'w') as log:
        code = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    # what was built, by the theme's paths
    lines = []
    for r in todo:
        for o in tomllib.loads(open(os.path.join(src, 'elements', r + '.toml')).read())['output']:
            p = os.path.join(work, o['file'])
            size = Image.open(p).size if os.path.exists(p) else None
            ok = size == tuple(o['size']) and (k == 1 or size != Image.open(os.path.join(THEME, o['file'])).size if os.path.exists(os.path.join(THEME, o['file'])) else True)
            if ok:
                os.makedirs(os.path.dirname(os.path.join(res, o['file'])), exist_ok=True)
                shutil.copyfile(p, os.path.join(res, o['file']))
            lines.append(f"{o['file']} {size[0]}x{size[1]} {r} {mode(r)}{'' if ok else ' NOT BUILT'}\n" if size else f"{o['file']} - {r} {mode(r)} NOT BUILT\n")
    for n in ('mug-23', 'glass-pour'):
        p = f'art/obj/{n}.png'
        os.makedirs(os.path.join(res, 'art', 'obj'), exist_ok=True)
        shutil.copyfile(os.path.join(work, p), os.path.join(res, p))
        w, h = Image.open(os.path.join(res, p)).size
        lines.append(f'{p} {w}x{h} unrecorded.py env\n')
    with open(os.path.join(out, 'built.txt'), 'w') as f:
        f.write(''.join(sorted(lines)))
    bad = sum('NOT BUILT' in l for l in lines)
    print(f'{len(lines) - bad} pictures at scale {scale} in {res}; {bad} not built; {len(stand)} inputs are stand-ins (stand-ins.txt); gp exit {code} (build.log)')


if __name__ == '__main__':
    main()
