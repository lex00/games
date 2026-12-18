"""The punk and space guests and the space dancer in their other colour banks, as recolours of their approved poses.

    python3 runway/other_banks.py COPY [RUN]

COPY is the page's copy of the theme (the folder holding theme/). For each character of bank_recolor.CHARS
and each of his other two banks: every rule of theme/art.txt whose subject is one of his own pictures in his
own bank (pic, also, and `#+ with ... pic|also`) is written again for the other bank, and each of his own
figure pictures the rule draws (art/...-bankK...png) is recoloured by bank_recolor.recolor into
art/...-bankK2...png. RUN is the theme's run folder in gp's home (the default is Last Call's): each cell's original there says which
pen the board draws where, and the recolour goes by it; the originals are read, never copied.
Pictures that are not his figure (a mug, the beer, the glass) are drawn as they are.
Each new game picture is named in theme/made-from.txt as `placed`.
The rules go in one block at the end of art.txt between two marker lines; a second run replaces the block.
No call is made. (The owner, 2026-12-05: 'it looks like the rest of the guests are recolors for punk and
space bar', 'i want them done'.)
"""
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_recolor import CHARS, recolor  # noqa: E402

CODES = {
    'flattop': ('customer', '80 81 82 83 84 85 86'),
    'safetypin': ('customer', '88 89 8a 8b 8c 8d 8e'),
    'spikes': ('customer', '90 91 92 93 94 95 96'),
    'mop': ('customer', '98 99 9a 9b 9c 9d 9e'),
    'stalkeye': ('customer', 'd4 d5 d6 d7 d8 d9 da db dc dd'),
    'redfin': ('customer', 'de df e0 e1 e2 e3 e4 e5 e6 e7'),
    'bigmouth': ('customer', 'e8 e9 ea eb ec ed ee f0 f1'),
    'crested': ('customer', 'f2 f3 f4 f5 f6 f7 f8 fa fb'),
    'dancer': ('dancer', 'fc fd fe ff'),
}
BEGIN = '# other-banks: begin (runway/other_banks.py writes this block; do not edit by hand)'
END = '# other-banks: end'
SUBJECT = re.compile(r'(?:^|\s)(pic|also) (sprite-[a-z_]+-[0-9a-f]{2})@([0-3]) (art/\S+)')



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

def guides(run):
    """(picture name, bank) -> (cell, the original's 32x32 pens there), from the run's sheets and each cell's original."""
    import json
    sheets = load_sheets(run)
    where = {}
    for sheet in sheets['sheets']:
        for c in sheet['cells']:
            if c.get('parts'):
                parts = [(p['picture'], p['at']) for p in c['parts']]
            else:
                parts = [(n, [32 * i, 32 * j]) for j, row in enumerate(c.get('pictures', [])) for i, n in enumerate(row)]
            for n, at in parts:
                where.setdefault(n, []).append((c['cell'], at, [m for m, _ in parts]))
    cache = {}

    def guide(name, cell_has=None, cell=None):
        for c, at, others in where.get(name, []):
            if OTHER.match(c) or (cell and c != cell) or (cell_has and cell_has not in others):
                continue
            key = (c, tuple(at))
            if key not in cache:
                path = os.path.join(run, 'poses', c, 'original.png')
                if not os.path.exists(path):
                    return None
                o = Image.open(path).convert('RGBA')
                k = 4
                if o.width < (at[0] + 32) * k or o.height < (at[1] + 32) * k:
                    return None
                px = o.load()
                rows = []
                for y in range(32):
                    row = []
                    for x in range(32):
                        r, g, b, a = px[(at[0] + x) * k + k // 2, (at[1] + y) * k + k // 2]
                        row.append(None if a == 0 or (r, g, b) == (255, 0, 255) else (r / 255, g / 255, b / 255))
                    rows.append(row)
                cache[key] = rows
            return cache[key]
        return None
    return guide


OTHER = re.compile(r'^(D[R-Z]|E[A-G]|E[W-Z]|F[A-L]|FN|FO)\d\d$')
PART = re.compile(r'(sprite-[a-z_]+-[0-9a-f]{2})(?:-with-([0-9a-f]{2}))?-bank[0-3](?:-(q\d\d))?\.png$')


def main():
    copy = sys.argv[1]
    run = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.gameprinter/work/theme-runs/tapper/last-call')
    guide = guides(run)
    unguided = 0
    theme = os.path.join(copy, 'theme')
    path = os.path.join(theme, 'art.txt')
    text = open(path).read()
    if BEGIN in text:
        # What a later fit or approval wrote after the block stays, moved before it, so the block is last.
        after = text[text.index(END) + len(END):].strip('\n') if END in text else ''
        text = text[:text.index(BEGIN)].rstrip('\n') + '\n' + (after + '\n' if after else '')
    lines = text.split('\n')
    out, made = [BEGIN], 0
    for char, (kind, codes) in CODES.items():
        own = CHARS[char]['own']
        names = {f'sprite-{kind}-{c}' for c in codes.split()}
        for bank in (0, 1, 3):
            if bank == own:
                continue
            block = []
            for line in lines:
                m = SUBJECT.search(line)
                if not m or m.group(2) not in names or int(m.group(3)) != own or line.startswith('# '):
                    continue
                new = line
                for n in names | {'sprite-customer-24', 'sprite-customer-23'}:
                    new = new.replace(f'{n}@{own}', f'{n}@{bank}')
                art = m.group(4)
                if f'-bank{own}' in art and '/obj/' not in art and '/drink/' not in art:
                    art2 = art.replace(f'-bank{own}', f'-bank{bank}')
                    pm = PART.search(art)
                    g = None
                    if pm:
                        kindname = pm.group(1).rsplit('-', 1)[0]
                        g = guide(f'{pm.group(1)}@{own}',
                                  cell_has=f'{kindname}-{pm.group(2)}@{own}' if pm.group(2) else None,
                                  cell=pm.group(3).upper() if pm.group(3) else None)
                    unguided += g is None
                    recolor(Image.open(os.path.join(theme, art)), char, bank, g).save(os.path.join(theme, art2))
                    new = new.replace(art, art2)
                    made += 1
                block.append(new)
            out.append(f'# {char} in bank {bank}, recoloured from his bank {own} pictures.')
            out += block
    out.append(END)
    open(path, 'w').write('\n'.join(lines).rstrip('\n') + '\n' + '\n'.join(out) + '\n')
    # made-from.txt: each new game picture is `placed`, made for it another way than a sheet's cell.
    mf = os.path.join(theme, 'made-from.txt')
    rec = open(mf).read()
    known = set(rec.split())
    new = [n for n in dict.fromkeys(re.findall(r'^pic (\S+@[0-3]) ', '\n'.join(out), re.M)) if n not in known]
    if new:
        rec = rec.rstrip('\n') + '\n' + ''.join('placed ' + ' '.join(new[i:i + 8]) + '\n' for i in range(0, len(new), 8))
        open(mf, 'w').write(rec)
    print(f'{len(new)} names added to made-from.txt')
    print(f'{unguided} pictures recoloured with no original to go by')
    print(f'{made} pictures recoloured, {len(out) - 2 - 18} rules written')


if __name__ == '__main__':
    main()
