"""Every guest pose that holds a glass: does the theme draw the glass, and the beer, with it?

    python3 scripts/mug_check.py THEME_DIR [THEME_DIR...] [--table FILE]

THEME_DIR is a theme folder (the one holding theme/, or theme/ itself): ../last-call for the theme in the
repo, $GP_HOME/work/themes/last-call for the page's copy. Run from the theme's source folder (last-call-src).
With several folders the table has a result column for each, so a rebuild can be read against the theme
before it. It reads art.txt, the pictures' sizes and pose-run/sheets/sheets.json, makes no call and writes
only FILE. It ends with 1 when a pose of the first folder has a fault.

The poses checked are the cells of the sheets whose figure is a guest's body with the hand that holds a
glass: the catch (hand 23: pushed back by a caught glass, then throwing it back) and the drink (fist 24).
Each is checked as a play guest (sprite-customer-...) and, where art.txt names the body so, as the attract
mode's guest (sprite-scene_customer-...).

The rules are read as the page reads them (gameprinter, crates/gp-present/src/art.rs):

    name    a picture in a colour bank is NAME@K once art.txt names NAME@K in a pic or timed rule, in a
            `#+ with` or `#+ on` rule, or in a `#+ with` list; until then the bank is drawn by the plain
            NAME's rules. An `also` line alone does not make the banked name
    also    a picture's `#+ with` also rules that hold for the figure are drawn in place of its plain
            also rules; with none holding, the plain ones are drawn

For each pose it says:

    glass   the also rule that lays the glass (art/obj/mug-held*.png, art/drink/glass-*.png) over the hand
            or the body: there is one, its file is there, and the file is W by H of its rule times the
            theme's scale. `no glass rule` is the fault the owner saw on 2026-12-07: a banked hand with a
            pic line of its own and no also line for that bank
    beer    for a drink: the body's six beer pictures, one for each count of bands, facing right and
            facing left, each file there and at the scale (the attract mode's guests: one set of six laid
            on their glass, facing one way). A guest with fewer has an empty half glass

A play guest's drink is a nested sprite since 2026-12-16 (scripts/nested_beer.py; gameprinter issue 169): a
`#+ sprite` anchored on his drinking body that claims his glass sprite (sprite-customer-24) and counts his
bands (sprite-bonus_object-15). For him `glass` is the sprite in the slot drawn on the claimed glass and
`beer` the sprite in the slot under it whose frame is the count of bands, frames 1 to 6, each file there and
at the scale. Its parts turn with him, so one set serves both ways. The claimed glass sprite's own rules are
not drawn while it is claimed, so they are not read for him.
"""
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
GLASS = re.compile(r'art/(obj/mug-held[^/]*|drink/glass-[^/]*)\.png$')
BEER = re.compile(r'art/drink/beer-[^/]*\.png$')



def load_sheets(run):
    """The run's sheets plan, each sheet with its cells: from sheets.json, or, where a sheet has none, from the pose
    pictures' [draws] in the order of their ids (the picture record, gameprinter issue 206)."""
    import glob
    import json
    import tomllib
    plan = json.load(open(os.path.join(run, 'sheets', 'sheets.json')))
    if all('cells' in s for s in plan['sheets']):
        return plan
    by_sheet = {}
    for f in sorted(glob.glob(os.path.join(run, 'poses', '*.toml'))):
        t = tomllib.load(open(f, 'rb'))
        d = dict(t.get('draws') or {})
        if d:
            sheet = d.pop('sheet')
            d['cell'] = t['id']
            by_sheet.setdefault(sheet, []).append(d)
    for s in plan['sheets']:
        s.setdefault('cells', sorted(by_sheet.get(s['id'], []), key=lambda c: c['cell']))
    return plan


def picked_of(record):
    """A pose record's picked picture: the approval's in a picture record (gp-pose 2), else its own field."""
    return (record.get('approved') or {}).get('picture') or (record.get('next') or {}).get('picked') or record.get('picked', '')

def plain(name):
    return name.split('@')[0]


class Theme:
    def __init__(self, folder):
        t = os.path.join(folder, 'theme')
        self.dir = t if os.path.isfile(os.path.join(t, 'art.txt')) else folder
        self.scale = 1
        self.named = set()
        self.also = {}       # build -> [(file, w, h, dx, dy)]
        self.with_also = {}  # build -> [(groups, file, w, h, dx, dy)]
        self.sizes = {}
        self.frames = {}   # nested sprite -> {frame: (file, w, h, dx, dy)}
        self.anchors = {}  # body build -> nested sprite
        self.inputs = {}   # nested sprite -> {input: (claim|count|pose, build)}
        self.slots = {}    # path -> [(slot, child, under, on, frame)]
        for line in open(os.path.join(self.dir, 'art.txt')).read().split('\n'):
            t = line.strip()
            if t.startswith('scale '):
                self.scale = int(t.split()[1])
            if t.startswith('#+ sprite'):
                self.nested(t.split()[1:])
                continue
            if t.startswith('#+'):
                t = t[2:].strip()
            elif t.startswith('#'):
                continue
            w = t.split()
            if not w:
                continue
            cond = None
            if w[0] in ('with', 'on'):
                at = next((i for i, x in enumerate(w) if x in ('pic', 'timed', 'also')), None)
                if at is None:
                    continue
                cond, kind, w = (w[0], w[1:at]), w[at], w[at:]
            kind = w[0]
            if kind not in ('pic', 'timed', 'also') or len(w) < 3:
                continue
            build = w[1]
            if kind != 'also' or cond:
                self.named.add(build)
            if cond and cond[0] == 'with':
                for g in cond[1]:
                    for m in g.split('&'):
                        self.named.add(m.split('*')[0])
            if kind != 'also':
                continue
            try:
                rule = (w[2], int(w[3]), int(w[4]), int(w[5]), int(w[6]))
            except (ValueError, IndexError):
                continue
            if cond and cond[0] == 'with':
                self.with_also.setdefault(build, []).append((cond[1], *rule))
            elif not cond:
                self.also.setdefault(build, []).append(rule)

    def nested(self, w):
        kind, rest = w[0], w[1:]
        try:
            if kind == 'sprite_frame':
                self.frames.setdefault(rest[0], {})[int(rest[1])] = (rest[2], *map(int, rest[3:7]))
            elif kind == 'sprite_anchor':
                for b in rest[1:]:
                    self.anchors[b] = rest[0]
            elif kind == 'sprite_input':
                self.inputs.setdefault(rest[0], {})[rest[1]] = (rest[2], rest[3])
            elif kind == 'sprite_slot':
                opt = rest[3:]
                get = (lambda k: opt[opt.index(k) + 1] if k in opt else None)
                self.slots.setdefault(rest[0], []).append((rest[1], rest[2], 'under' in opt, get('on'), get('frame')))
        except (IndexError, ValueError):
            pass

    def nested_drink(self, body):
        """For a body anchoring a nested sprite: (glass rules, {count: beer rule}, shown), else None."""
        top = self.anchors.get(body)
        if top is None:
            return None
        ins = self.inputs.get(top, {})
        glass, counts = [], {}
        for slot, child, under, on, frame in self.slots.get(top, []):
            if on and ins.get(on, ('', ''))[0] == 'claim' and plain(ins[on][1]) == 'sprite-customer-24':
                glass += [r for r in self.frames.get(child, {}).values() if GLASS.search(r[0])]
                for s2, c2, u2, on2, fr2 in self.slots.get(f'{top}/{slot}', []):
                    if fr2 and ins.get(fr2, ('', ''))[0] == 'count' and plain(ins[fr2][1]) == 'sprite-bonus_object-15':
                        counts = {k: r for k, r in self.frames.get(c2, {}).items() if BEER.search(r[0])}
        return glass, counts, top

    def name(self, n):
        return n if n in self.named else plain(n)

    def size(self, f):
        if f not in self.sizes:
            p = os.path.join(self.dir, f)
            self.sizes[f] = Image.open(p).size if os.path.isfile(p) else None
        return self.sizes[f]

    def file_fault(self, rule):
        f, w, h = rule[0], rule[1], rule[2]
        s = self.size(f)
        if s is None:
            return f'{f} is not there'
        if s != (w * self.scale, h * self.scale):
            return f'{f} is {s[0]}x{s[1]}, not {w * self.scale}x{h * self.scale} (scale {self.scale})'
        return None

    def overlays(self, picture, figure):
        """The also rules drawn on `picture` while the figure shows `figure`: (plain or simple-with rules, beer rules)."""
        simple, counted = [], []
        for groups, *rule in self.with_also.get(picture, []):
            for g in groups:
                members = g.split('&')
                if any('*' in m for m in members):
                    counted.append((g, tuple(rule)))
                elif all(m in figure for m in members):
                    simple.append(tuple(rule))
                    break
        return (simple or self.also.get(picture, [])), counted

    def check(self, body, hand, kind):
        b, h = self.name(body), self.name(hand)
        nest = self.nested_drink(body) if kind == 'drink' else None
        if nest is not None:
            glass, counts, top = nest
            shown = ', '.join(sorted({f'{r[0]} {r[1]}x{r[2]} at {r[3]},{r[4]}' for r in glass})) or '-'
            faults = [] if glass else [f'no glass in the mug of the nested sprite {top}']
            faults += [x for x in (self.file_fault(r) for r in glass) if x]
            missing = [n for n in range(1, 7) if n not in counts]
            if missing:
                faults.append(f'no beer frame in {top} for {len(missing)} of 6 counts of bands')
            faults += sorted({x for x in (self.file_fault(r) for r in counts.values()) if x})
            if counts:
                shown += f'; {top}: ' + re.sub(r'-\d\.png$', '-N.png', counts[min(counts)][0])
            return shown, ('ok' if not faults else 'WRONG: ' + '; '.join(faults))
        figure = {b, h}
        on_hand, hand_counted = self.overlays(h, figure)
        on_body, counted = self.overlays(b, figure)
        glass = [r for r in on_hand + on_body if GLASS.search(r[0])]
        shown = ', '.join(sorted({f'{r[0]} {r[1]}x{r[2]} at {r[3]},{r[4]}' for r in glass})) or '-'
        faults = []
        if not glass:
            faults.append(f'no glass rule (hand drawn as {h}, body as {b})')
        faults += [x for x in (self.file_fault(r) for r in glass) if x]
        if kind == 'drink':
            # A play guest's beer lies on his body, facing right and left; the attract mode's guests share
            # one set laid on their glass, which the game shows facing one way.
            scene = 'scene_customer' in b
            ways = {}
            for way, sign in (('right', '+'), ('left', '-')):
                counts = {}
                for g, rule in counted + hand_counted:
                    m = re.search(r'sprite-bonus_object-15\*(\d)([+-])', g)
                    if m and m[2] == sign and BEER.search(rule[0]):
                        counts[int(m[1])] = rule
                ways[way] = counts
            for way, counts in ways.items():
                missing = [n for n in range(1, 7) if n not in counts]
                if missing and not (scene and any(len(c) == 6 for c in ways.values())):
                    faults.append(f'no beer picture facing {way} for {len(missing)} of 6 counts of bands')
                faults += sorted({x for x in (self.file_fault(r) for r in counts.values()) if x})
            some = next((c for c in ways.values() if c), None)
            if some:
                shown += '; ' + re.sub(r'-\d\.png$', '-N.png', some[min(some)][0])
        return shown, ('ok' if not faults else 'WRONG: ' + '; '.join(faults))


def poses():
    """Each glass-holding pose of the sheets: cell, body picture, hand picture, catch or drink."""
    sheets = load_sheets(os.path.join(SRC, 'pose-run'))
    out = []
    for s in sheets['sheets']:
        for c in s['cells']:
            parts = [p['picture'] for p in c.get('parts', [])]
            if len(parts) != 2:
                continue
            m = re.fullmatch(r'sprite-customer-(23|24)(@\d)?', parts[1])
            if m and parts[0].startswith('sprite-customer-'):
                out.append((c['cell'], parts[0], parts[1], 'catch' if m[1] == '23' else 'drink'))
    return out


def main():
    args = sys.argv[1:]
    table = None
    if '--table' in args:
        i = args.index('--table')
        table = args[i + 1]
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    themes = [Theme(a) for a in args]
    rows, wrong = [], [0] * len(themes)
    for cell, body, hand, kind in poses():
        for entity in ('customer', 'scene_customer'):
            b, h = (n.replace('sprite-customer-', f'sprite-{entity}-') for n in (body, hand))
            if entity == 'scene_customer' and not any(b in t.named for t in themes):
                continue
            results = [t.check(b, h, kind) for t in themes]
            for i, r in enumerate(results):
                wrong[i] += r[1] != 'ok'
            bank = body.split('@')[1] if '@' in body else '-'
            rows.append([cell, b, bank, kind, results[0][0]] + [r[1] for r in results])
    head = ['cell', 'guest picture', 'bank', 'pose', 'overlay'] + [f'{a} (scale {t.scale})' for a, t in zip(args, themes)]
    text = '\t'.join(head) + '\n' + ''.join('\t'.join(r) + '\n' for r in rows)
    summary = f'{len(rows)} poses checked; ' + '; '.join(f'{w} wrong in {a}' for a, w in zip(args, wrong))
    if table:
        with open(table, 'w') as f:
            f.write(text + summary + '\n')
    else:
        sys.stdout.write(text)
    print(summary)
    sys.exit(1 if wrong[0] else 0)


if __name__ == '__main__':
    main()
