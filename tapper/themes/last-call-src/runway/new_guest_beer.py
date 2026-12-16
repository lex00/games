"""A new guest's beer, all of it: the six pictures, their lines in art.txt, the wrapper and the element record.

    python3 runway/new_guest_beer.py COPY NAME BODY CELL WHO [--her]

Run from the theme's source folder (last-call-src). COPY is the page's copy of the theme (the folder holding
theme/, $GP_HOME/work/themes/last-call); NAME the guest's character name (navyhat); BODY his drinking
picture, the sprite of his drink pose's cell (sprite-customer-7e@1); CELL that cell (DF01); WHO a few words
saying who he is ('the curly-haired woman with the navy hat, bank 1'); --her for a woman.

It writes COPY/theme/art/drink/beer-NAME-1.png to -6.png (guest_beer.py, cut round his approved drinking
picture COPY/theme/art/ART, across the whole glass), puts guest_beer.art_lines(BODY, NAME) under a line saying
who he is after the last guest's drink above the other-banks block in COPY/theme/art.txt (once: a second run
changes nothing there), for scripts/nested_beer.py to turn into his nested sprite, and writes
scripts/leftovers/guest-beer-NAME.py and elements/drink-guest-beer-NAME.toml with every hash set. The six
pictures often have the same bytes as another guest's for the counts where his figure covers none of the
glass: that is right. Then run scripts/nested_beer.py COPY --write, copy the pictures and art.txt into the
theme with the rest of his (skill step 9) and run runway/beer_check.py.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def theme_scale(copy):
    """The `scale` line of COPY/theme/art.txt: the pixels a game pixel the theme is drawn at."""
    for line in open(os.path.join(copy, 'theme', 'art.txt')):
        if line.startswith('scale '):
            return int(line.split()[1])
    return 2


# guest_beer.py takes the scale from THEME_SCALE as it is imported: the theme's own, unless one is set.
if len(sys.argv) > 1 and 'THEME_SCALE' not in os.environ and os.path.isfile(os.path.join(sys.argv[1], 'theme', 'art.txt')):
    os.environ['THEME_SCALE'] = str(theme_scale(sys.argv[1]))
SCALE = int(os.environ.get('THEME_SCALE', '2'))
from guest_beer import BANDS, art_lines, write  # noqa: E402

SRC = os.path.dirname(HERE)
GLASS_SHA_FROM = 'element:drink-glass-guest#art/drink/glass-24.png'


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def art_file(body):
    """sprite-customer-7e@1 -> sprite-customer-7e-bank1.png"""
    if '@' in body:
        name, bank = body.rsplit('@', 1)
        return f'{name}-bank{bank}.png'
    return f'{body}.png'


def put_lines(art_txt, body, name, who):
    s = open(art_txt).read().split('\n')
    if any(f'beer-{name}-1.png' in l for l in s):
        print(f'{art_txt}: {name}\'s lines are there already')
        return
    # Above the block runway/other_banks.py writes: that script writes its block again from nothing, so a line
    # put inside it would be lost at its next run (2026-12-07, when the block had come to hold the last guest's lines).
    end = next((i for i, l in enumerate(s) if l.startswith('# other-banks: begin')), len(s))
    # After the last guest's drink: his nested sprite's last line (scripts/nested_beer.py), or a body line of
    # the older form that script has not turned yet.
    last = max(i for i, l in enumerate(s[:end]) if l.startswith('#+ sprite_slot guest-drink-')
               or (l.startswith('#+ with sprite-bonus_object-15*') and '-22&' in l and 'also sprite-customer-' in l))
    new = [f'# {who[0].upper()}{who[1:]}, drinking as {body.removeprefix("sprite-")}: guest_beer.py {name}.'] \
        + art_lines(body, name).rstrip('\n').split('\n')
    s[last + 1:last + 1] = new
    open(art_txt, 'w').write('\n'.join(s))
    print(f'{art_txt}: {len(new) - 1} lines for {name} after line {last + 1}')


def main():
    args = [a for a in sys.argv[1:] if a != '--her']
    if len(args) != 5:
        sys.exit(__doc__)
    copy, name, body, cell, who = args
    his, him = ('her', 'her') if '--her' in sys.argv else ('his', 'him')
    theme = os.path.join(copy, 'theme')
    art = art_file(body)
    glass = os.path.join(theme, 'art/drink/glass-24.png')
    figure = os.path.join(theme, 'art', art)
    write(theme, glass, figure, name)
    put_lines(os.path.join(theme, 'art.txt'), body, name, who)

    wrapper = os.path.join(SRC, f'scripts/leftovers/guest-beer-{name}.py')
    open(wrapper, 'w').write(f'''"""drink-guest-beer-{name}: runway/guest_beer.py THEME GLASS FIGURE {name}, as kept. Outputs
theme/art/drink/beer-{name}-1.png to -6.png.

guest_beer.py reads the guests' glass (THEME/art/drink/glass-24.png) and {name}'s ({who}) approved
drinking picture (THEME/art/{art}, pose {cell}), and imports three constants of
drinkmug.py (ART_W, BAND_ROWS, BAND_X) and two functions of player_beer.py (beer, inside), which read no
file on import. The wrapper puts the two inputs in theme/art and calls guest_beer.write as its own
__main__ does. Written by runway/new_guest_beer.py.
"""
import os
import sys

from _left import OUT, give, lay

lay('art/drink')
give('glass-24.png', 'theme/art/drink/glass-24.png')
give('{art}', 'theme/art/{art}')
import guest_beer  # noqa: E402

sys.stdout = sys.stderr
t = os.path.join(OUT, 'theme')
guest_beer.write(t, f'{{t}}/art/drink/glass-24.png', f'{{t}}/art/{art}', '{name}')
''')
    steps = ''.join(f'''
[[step.outputs]]
name = "beer-{n}"
file = "theme/art/drink/beer-{name}-{n}.png"
''' for n in range(1, BANDS + 1))
    outputs = ''.join(f'''
[[output]]
file = "art/drink/beer-{name}-{n}.png"
from = "beer-{n}"
size = [{48 * SCALE}, {32 * SCALE}]
sha256 = "{sha(os.path.join(theme, f'art/drink/beer-{name}-{n}.png'))}"
feeds = ["#+ sprite_frame beer-{name} {n}"]
''' for n in range(1, BANDS + 1))
    record = os.path.join(SRC, f'elements/drink-guest-beer-{name}.toml')
    open(record, 'w').write(f'''format = "gp-element 1"
id = "drink-guest-beer-{name}"
note = "runway/guest_beer.py: the beer in {name}'s whole glass ({who}, pose {cell}), a picture for each count of the board's bands, cut round {his} approved drinking picture so {his} face and fist stay in front. Picture N is frame N of the sprite beer-{name}, the beer in the mug of {his} nested sprite (scripts/nested_beer.py), picked by the count of {his} bands."
class = "block"

[source]
kind = "derived"

[[step]]
op = "script"
run = ["python3", "scripts/leftovers/guest-beer-{name}.py"]
script_sha256 = "{sha(wrapper)}"

[step.env]
THEME_SCALE = "{SCALE}"

[[step.inputs]]
name = "glass-24.png"
from = "{GLASS_SHA_FROM}"
sha256 = "{sha(glass)}"

[[step.inputs]]
name = "{art}"
from = "theme:art/{art}"
sha256 = "{sha(figure)}"
{steps}{outputs}''')
    print(f'wrote {wrapper} and {record}')


if __name__ == '__main__':
    main()
