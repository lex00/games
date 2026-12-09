"""The theme's rooms on Root Beer Tapper: a block for each room, written for rbtapper's own tile codes.

    python3 rootbeer_rooms.py THEME_DIR [--set rbtapper] [--check]

Every `#+ room SCREEN sets=tapper,tapperg,tappera` block of THEME_DIR/theme/art.txt sorts the screen's cells into
classes by the Budweiser sets' background tile codes (`tile=`). Root Beer Tapper draws the same screens, cell for
cell in the same layout, with tile codes of its own, so those classes find other cells there, or none, and the
room is left to the board. This script writes, for each such block, a second block with `sets=SET` whose classes
hold the same cells on SET's screen as on tapper's.

It reads the two lifts' screens (the 32 by 30 tile words gp lifted from the person's own romsets, under
$GP_HOME/work/assets/tapper and tapper@SET; run `gp theme look play ... --run rbtapper-start` once to make the
second). For each class with `tile=` tests it takes the cells those tests hold on tapper's screen, then the SET
codes all of whose cells on SET's screen are among them: those become the class's `tile=` tests. A cell of the
class whose SET code is also drawn outside the class (the back wall's sign is narrower on SET, and some door and
logo cells are plain wall or black there) gets a class of its own named CLASS__N, `tile=` its code with its `col=`
and `row=`, and every rule on CLASS is written again on it after the rule's own line (a `room_react` with the
`room_react_when`, `_drift` and `_stagger` lines under it), and a `!CLASS` test gets `!CLASS__N` beside it. So
every class holds the same cells on both sets, as far as its `tile=` tests go; its colour tests are kept as they
are and read SET's own colours. Every other line of a block is copied as it is.

The two sets also mirror some cells otherwise (the bar tops of the saloon: tapper draws its tile mirrored, rbtapper
its own tile unmirrored), and the room mirrors a one-cell piece and a room_at's piece and offset with its cell. So a
room_at or room_react on one to four anchor cells mirrored otherwise is placed from the nearest cell SET mirrors as
tapper mirrors the anchor, its offset moved by the cells between (the same picture at the same place); and a
one-cell piece filled on cells mirrored otherwise, unless it is the same turned round, is laid there as a copy of
itself turned left to right (theme/pieces/rootbeer/NAME-mx.png, written from the theme's own piece), the class
split in two by `!` tests. A room_react on more cells mirrored otherwise is named and left as it is.

The blocks go between two marker lines after the last Budweiser room, and a run replaces what is between them, so
run it again after the Budweiser blocks change. --check writes nothing and exits 1 when art.txt differs from what
it would write. It prints, for each screen, the classes that needed cells of their own and the cells that are
mirrored on one set and not on the other (a one-cell piece is laid mirrored with the board's cell). The output
holds only tile codes and cell places, which art.txt already holds for tapper; no picture of the ROM.
"""
import argparse
import os
import re
import sys

from PIL import Image, ImageChops

BEGIN = '# rootbeer rooms begin: written by last-call-src/scripts/rootbeer-rooms/rootbeer_rooms.py, do not edit by hand'
END = '# rootbeer rooms end'
CLASS_RULES = ('room_fill', 'room_run', 'room_box', 'room_at', 'room_mask', 'room_react')
REACT_TAIL = ('room_react_when', 'room_react_drift', 'room_react_stagger')


def load_screen(path):
    rows = []
    for line in open(path):
        line = line.split('#')[0].strip()
        if line.startswith('[0x'):
            rows.append([int(x, 16) for x in re.findall(r'0x[0-9A-Fa-f]+', line)])
    if len(rows) != 30 or any(len(r) != 32 for r in rows):
        sys.exit(f'{path}: not 30 rows of 32 cells')
    return rows


def symmetric(path):
    """Whether a piece is the same turned left to right (no pixel off by more than 40 in any channel)."""
    try:
        im = Image.open(path).convert('RGBA')
    except OSError:
        return False
    d = ImageChops.difference(im, im.transpose(Image.FLIP_LEFT_RIGHT))
    return max(hi for lo, hi in d.getextrema()) <= 40


def num(s):
    return int(s, 0)


def tile_set(tests):
    codes = set()
    for t in tests:
        v = t[len('tile='):]
        lo, _, hi = v.partition('-')
        codes.update(range(num(lo), num(hi or lo) + 1))
    return codes


def ranges(codes, present):
    """codes as tile= tests, a run of codes being consecutive among the codes the screen draws."""
    order = sorted(present)
    out, run = [], []
    for c in order:
        if c in codes:
            run.append(c)
        elif run:
            out.append(run)
            run = []
    if run:
        out.append(run)
    if len(out) == 1 and len(out[0]) == len(order):
        return ['tile=0-1023']
    return [f'tile={r[0]}' if len(r) == 1 else f'tile={r[0]}-{r[-1]}' for r in out]


def translate_block(lines, screen, a, b, set_name, report, ctx):
    cells = [(r, c) for r in range(30) for c in range(32)]
    acode = {rc: a[rc[0]][rc[1]] & 0x3ff for rc in cells}
    bcode = {rc: b[rc[0]][rc[1]] & 0x3ff for rc in cells}
    present = set(bcode.values())
    helpers = {}  # class -> [helper names]
    out = []
    for line in lines:
        f = line.split()
        if f[:2] == ['#+', 'room']:
            rest = [x for x in f[2:] if not x.startswith('sets=')]
            out.append(' '.join(['#+', 'room'] + rest + [f'sets={set_name}']))
            continue
        if f[:2] != ['#+', 'room_cells']:
            out.append(line)
            continue
        name, tests = f[2], f[3:]
        tiles = [t for t in tests if t.startswith('tile=')]
        others = []
        for t in tests:
            if t.startswith('tile='):
                continue
            others.append(t)
            if t.startswith('!') and t[1:] in helpers:
                others.extend('!' + h for h in helpers[t[1:]])
        if not tiles:
            out.append(' '.join(['#+', 'room_cells', name] + others))
            continue
        want = tile_set(tiles)
        held = {rc for rc in cells if acode[rc] in want}
        # a SET code is the class's when most of its cells are; its other cells are left out by name
        codes = set()
        for y in present:
            on = [rc for rc in cells if bcode[rc] == y]
            inside = sum(1 for rc in on if rc in held)
            if inside and inside * 2 >= len(on):
                codes.add(y)
        lost = sorted(rc for rc in held if bcode[rc] not in codes)
        extra = sorted(rc for rc in cells if bcode[rc] in codes and rc not in held)
        for k, (r, c) in enumerate(extra, 1):
            x = f'{name}__x{k}'
            out.append(' '.join(['#+', 'room_cells', x, f'tile={bcode[(r, c)]}', f'col={c}', f'row={r}']))
            others.append('!' + x)
        if extra:
            report.append(f'  {name}: {len(extra)} cell(s) left out ' + ' '.join(f'({c},{r})' for r, c in extra))
        own = []
        if codes:
            out.append(' '.join(['#+', 'room_cells', name] + ranges(codes, present) + others))
        elif held:
            # no code of SET is the class's alone: its first lost cell is the class itself
            r, c = lost.pop(0)
            out.append(' '.join(['#+', 'room_cells', name, f'tile={bcode[(r, c)]}', f'col={c}', f'row={r}'] + others))
        else:
            # the class holds no cell on tapper's screen either: keep its tests, which hold none on SET's
            out.append(' '.join(['#+', 'room_cells', name] + tiles + others))
        for i, (r, c) in enumerate(lost, 1):
            h = f'{name}__{i}'
            own.append(h)
            out.append(' '.join(['#+', 'room_cells', h, f'tile={bcode[(r, c)]}', f'col={c}', f'row={r}'] + others))
        if own:
            helpers[name] = own
            report.append(f'  {name}: {len(own)} cell(s) of their own ' + ' '.join(f'({c},{r})' for r, c in lost))
    # rules on a class, written again on its own cells' classes
    final = []
    i = 0
    while i < len(out):
        line = out[i]
        f = line.split()
        final.append(line)
        if len(f) > 2 and f[0] == '#+' and f[1] in CLASS_RULES and f[2] in helpers:
            tail = []
            if f[1] == 'room_react':
                j = i + 1
                while j < len(out) and out[j].split()[:2] and out[j].split()[1:2] and out[j].split()[1] in REACT_TAIL:
                    tail.append(out[j])
                    j += 1
                final.extend(tail)
                i = j - 1
            for h in helpers[f[2]]:
                final.append(' '.join(f[:2] + [h] + f[3:]))
                final.extend(tail)
        i += 1
    final = fix_mirrors(final, a, b, ctx, report)
    # cells mirrored on one set and not on the other
    flips = {}
    for rc in cells:
        fa, fb = (a[rc[0]][rc[1]] >> 10) & 3, (b[rc[0]][rc[1]] >> 10) & 3
        if fa != fb:
            k = (acode[rc], bcode[rc])
            flips[k] = flips.get(k, 0) + 1
    return final


def members(lines, grid):
    """Each class's cells on a screen, by its tile=, col=, row=, bank=, prio= and !CLASS tests (colour tests left out)."""
    def rng(v):
        lo, _, hi = v.partition('-')
        return range(num(lo), num(hi or lo) + 1)
    cls = {}
    for line in lines:
        f = line.split()
        if f[:2] != ['#+', 'room_cells']:
            continue
        tests, neg = {}, []
        for t in f[3:]:
            if t.startswith('!'):
                neg.append(t[1:])
                continue
            k, eq, v = t.partition('=')
            if eq and k in ('tile', 'col', 'row', 'bank', 'prio'):
                tests.setdefault(k, []).append(v)
        got = set()
        for r in range(30):
            for c in range(32):
                w = grid[r][c]
                vals = {'tile': w & 0x3ff, 'col': c, 'row': r, 'bank': (w >> 12) & 3, 'prio': (w >> 14) & 3}
                if all(any(vals[k] in rng(v) for v in vs) for k, vs in tests.items()) and \
                        not any((r, c) in cls.get(n, ()) for n in neg):
                    got.add((r, c))
        cls[f[2]] = got
    return cls


def fix_mirrors(lines, a, b, ctx, report):
    """Where SET's board mirrors a cell and tapper's doesn't, or the other way round: a room_at or room_react on a
    class of one to four cells is placed from a nearby cell mirrored as tapper's is, its offset moved to match; a
    one-cell piece filled cell by cell is laid as a mirrored copy of itself on those cells."""
    side, scale, pieces = 16 * ctx['scale'], ctx['scale'], ctx['pieces']
    cls = members(lines, b)
    flip = lambda g, rc: (g[rc[0]][rc[1]] >> 10) & 1
    differs = lambda rc: flip(a, rc) != flip(b, rc)
    out, split, i = [], set(), 0
    while i < len(lines):
        line = lines[i]
        f = line.split()
        tail = []
        if len(f) > 2 and f[1] == 'room_react':
            j = i + 1
            while j < len(lines) and lines[j].split()[1:2] and lines[j].split()[1] in REACT_TAIL:
                tail.append(lines[j])
                j += 1
        if len(f) > 2 and f[1] in ('room_at', 'room_react') and f[2] in cls:
            m = sorted(cls[f[2]])
            d = [rc for rc in m if differs(rc)]
            if d and len(m) <= 4:
                for k, (r, c) in enumerate(m, 1):
                    want = flip(a, (r, c))
                    near = min(((rr, cc) for rr in range(30) for cc in range(32) if flip(b, (rr, cc)) == want),
                               key=lambda q: (abs(q[0] - r) * 4 + abs(q[1] - c)))
                    name = f'{f[2]}__at{k}_{f[3].split("|")[0].split(":")[0]}' if f[1] == 'room_at' else f'{f[2]}__at{k}'
                    name = re.sub(r'[^a-z0-9_-]', '_', name)
                    rr, cc = near
                    dx, dy = int(f[4 if f[1] == 'room_at' else 3]), int(f[5 if f[1] == 'room_at' else 4])
                    ndx = dx + 16 * (cc - c) if want else dx - 16 * (cc - c)
                    ndy = dy - 16 * (rr - r)
                    if name not in split:
                        out.append(f'#+ room_cells {name} tile={b[rr][cc] & 0x3ff} col={cc} row={rr}')
                        split.add(name)
                    g = list(f)
                    g[2] = name
                    g[4 if f[1] == 'room_at' else 3] = str(ndx)
                    g[5 if f[1] == 'room_at' else 4] = str(ndy)
                    out.append(' '.join(g))
                    out.extend(tail)
                    report.append(f'  {f[2]} at ({c},{r}) mirrored otherwise: {f[1]} {f[3 if f[1] == "room_at" else 5][:30]} '
                                  f'placed from ({cc},{rr}), {ndx} {ndy}')
                i += 1 + len(tail)
                continue
            if d:
                report.append(f'  {f[2]}: {len(d)} of {len(m)} cells mirrored otherwise under {f[1]}, left as it is')
        if len(f) == 4 and f[1] == 'room_fill' and f[2] in cls and f[3] in pieces and pieces[f[3]][1:3] == (side, side):
            d = [rc for rc in sorted(cls[f[2]]) if differs(rc)]
            if d and not pieces[f[3]][3]:
                c0 = f[2]
                if c0 + '__s' not in split:
                    split.add(c0 + '__s')
                    out.append(f'#+ room_cells {c0}__n !{c0}')
                    names = []
                    # the cells mirrored otherwise, a run of a row's cells of one code at a time
                    runs = []
                    for r, c in d:
                        y = b[r][c] & 0x3ff
                        if runs and runs[-1][0] == y and runs[-1][1] == r and runs[-1][3] == c - 1 and \
                                all((r, x) in d or (b[r][x] & 0x3ff) != y for x in range(runs[-1][3] + 1, c)):
                            runs[-1][3] = c
                        else:
                            runs.append([y, r, c, c])
                    for k, (y, r, lo, hi) in enumerate(runs, 1):
                        # a run only where every cell of that code in it is one of them
                        if any((b[r][x] & 0x3ff) == y and (r, x) not in d for x in range(lo, hi + 1)):
                            raise SystemExit(f'{c0}: run {lo}-{hi} row {r} not exact')
                        names.append(f'{c0}__m{k}')
                        col = f'col={lo}' if lo == hi else f'col={lo}-{hi}'
                        out.append(f'#+ room_cells {c0}__m{k} tile={y} {col} row={r}')
                    out.append(f'#+ room_cells {c0}__s !{c0}__n ' + ' '.join('!' + n for n in names))
                    out.append(f'#+ room_cells {c0}__d !{c0}__n !{c0}__s')
                ctx['mirrored'].add(f[3])
                out.append(f'#+ room_fill {c0}__s {f[3]}')
                out.append(f'#+ room_fill {c0}__d {f[3]}__mx')
                report.append(f'  {c0}: {len(d)} of {len(cls[c0])} cells mirrored otherwise, laid with {f[3]}__mx there')
                i += 1
                continue
        out.append(line)
        out.extend(tail)
        i += 1 + len(tail)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('theme')
    ap.add_argument('--set', default='rbtapper')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--assets', default=os.path.join(os.environ.get('GP_HOME', os.path.expanduser('~/.gameprinter')), 'work', 'assets'))
    o = ap.parse_args()
    art = os.path.join(o.theme, 'theme', 'art.txt')
    text = open(art).read().split('\n')
    if BEGIN in text:
        s, e = text.index(BEGIN), text.index(END)
        text = text[:s] + text[e + 1:]
    starts = [i for i, l in enumerate(text) if l.split()[:2] == ['#+', 'room']]
    budweiser = [i for i in starts if 'sets=tapper,tapperg,tappera' in text[i].split()]
    if not budweiser:
        sys.exit('no Budweiser room blocks')
    blocks = []
    for i in budweiser:
        j = i + 1
        while j < len(text) and not (text[j].split()[:2] == ['#+', 'room']):
            j += 1
        # the block's own lines: its rules and the comments among them, up to its last rule
        body = text[i:j]
        last = max(k for k, l in enumerate(body) if l.startswith('#+ room'))
        blocks.append((i, body[:last + 1]))
    end_of_rooms = budweiser[-1] + len(blocks[-1][1])
    ctx = {'scale': None, 'pieces': {}, 'mirrored': set()}
    for l in text:
        f = l.split()
        if f[:1] == ['stage'] and ctx['scale'] is None:
            ctx['scale'] = int(f[1])
        if f[:1] == ['stage_piece'] and len(f) >= 5:
            path = os.path.join(o.theme, 'theme', f[2])
            ctx['pieces'][f[1]] = (f[2], int(f[3]), int(f[4]), symmetric(path))
    gen = [BEGIN, f'# The rooms on {o.set}, its own background tile codes for the same cells as tapper\'s.']
    for i, body in blocks:
        screen = body[0].split()[2]
        pa = os.path.join(o.assets, 'tapper', screen + '.toml')
        pb = os.path.join(o.assets, 'tapper@' + o.set, screen + '.toml')
        if not os.path.exists(pb):
            sys.exit(f'{pb}: no lift of {o.set}; play the theme on it once (gp theme look play ... --run {o.set}-start)')
        report = []
        rules = [l for l in body if l.startswith('#+ ')]
        gen.extend(translate_block(rules, screen, load_screen(pa), load_screen(pb), o.set, report, ctx))
        print(screen + (':' if report else ': every class by its codes alone'))
        for r in report:
            print(r)
    # the mirrored copies of one-cell pieces, written beside the theme's pieces
    pieces_out = []
    for name in sorted(ctx['mirrored']):
        rel, w, h, _ = ctx['pieces'][name]
        to = os.path.join('pieces', 'rootbeer', os.path.basename(rel)[:-4] + '-mx.png')
        pieces_out.append(f'stage_piece {name}__mx {to} {w} {h}')
        if not o.check:
            os.makedirs(os.path.join(o.theme, 'theme', 'pieces', 'rootbeer'), exist_ok=True)
            Image.open(os.path.join(o.theme, 'theme', rel)).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(o.theme, 'theme', to))
    gen[2:2] = ['# One-cell pieces mirrored, for the cells the two sets mirror otherwise.'] + pieces_out
    gen.append(END)
    new = text[:end_of_rooms] + gen + text[end_of_rooms:]
    new_text = '\n'.join(new)
    old_text = open(art).read()
    if o.check:
        sys.exit(0 if new_text == old_text else 1)
    if new_text != old_text:
        open(art, 'w').write(new_text)
        print(f'wrote {art}')
    else:
        print('art.txt unchanged')


main()
