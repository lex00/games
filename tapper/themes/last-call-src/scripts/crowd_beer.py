"""A drinking guest's beer drawn by his lowest band, so another guest who stands over his glass hides it as
the original hides its bands (quest-log row lastcall-guest-beer-in-a-crowd).

    python3 scripts/crowd_beer.py THEME [--write]

THEME is a theme folder holding theme/ (the games checkout's tapper/themes/last-call, or the page's copy).

Why: the board draws a drink's bands (sprite-bonus_object-15) first of all its sprites, then the other
guests, then the drinker and his glass's outline (sprite-customer-24). A guest standing over the glass covers
the bands, the only beer the original has. The theme drew the beer at the guest's face with his body
(`also sprite-customer-CODE@BANK art/drink/beer-NAME-N.png`, a picture for each count N of bands), so it
stood in front of that guest while the bands went behind him: his beer read fuller than his bands.

What it does: each such body line becomes a line on the band sprite, with the same picture for the same
count, drawn only by the band at the drinker's own height (`BODY*1-12+0`: his body exactly 12 left of the
band and 0 below it; the bands above his lowest one see him 2, 4, ... below). The count of bands is the same
words the body line had, counted from the band (`sprite-bonus_object-15*N+0`, the bands at the band's own
x within 16 up or down, the same bands the body's `*N+12` counted), and so is the glass test (his glass 20
right of the band). The board draws two band sprites at his height on some frames; both draw the same
opaque picture in the same place. So an uncrowded drink draws the same pictures in the same places as
before, now before every other sprite, and his own body and glass are drawn over them as before (the
pictures are cut round his body).

Facing left the board turns neither the bands nor their pictures (the theme's band-left.png is a picture of
its own), so the left lines draw a copy of the picture turned left to right (beer-NAME-N-left.png, made here),
where the body's turned picture stood: 16 left of his body, 6 right of the band (his bands are 22 left of him,
his glass 10 left of the band).

With --write it writes the turned pictures and replaces each body line in art.txt, where it stood, with its
band line. A run after it finds no body lines and does nothing; run it again after runway/new_guest_beer.py
or runway/other_banks.py writes body lines.
"""
import os
import re
import sys

from PIL import Image

BEER = re.compile(
    r'^#\+ with sprite-bonus_object-15\*(\d)([+-]\d+)&sprite-customer-24(@\d)?\*1([+-]\d+) '
    r'sprite-bonus_object-15\*\d[+-]\d+&sprite-customer-24(@\d)?\*1[+-]\d+ '
    r'also (sprite-customer-[0-9a-f]+@\d) art/drink/(beer-[a-z0-9-]+-\d)\.png 48 32 0 0$')


def band_line(m):
    n, dx, g1, g2, body, pic = m.group(1), m.group(2), m.group(3) or '', m.group(5) or '', m.group(6), m.group(7)
    if dx == '+12':
        me, glass, art, at = f'{body}*1-12+0', '+20', f'art/drink/{pic}.png', '-12'
    elif dx == '-22':
        me, glass, art, at = f'{body}*1+22+0', '-10', f'art/drink/{pic}-left.png', '6'
    else:
        return None
    words = ' '.join(f'sprite-bonus_object-15*{n}+0&{me}&sprite-customer-24{g}*1{glass}' for g in (g1, g2))
    return f'#+ with {words} also sprite-bonus_object-15 {art} 48 32 {at} 0', art


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    theme = os.path.join(argv[0], 'theme')
    write = '--write' in argv
    art_txt = os.path.join(theme, 'art.txt')
    lines = open(art_txt).read().split('\n')
    out, turned, changed = [], set(), 0
    for ln in lines:
        m = BEER.match(ln)
        new = band_line(m) if m else None
        if new is None:
            out.append(ln)
            continue
        out.append(new[0])
        changed += 1
        if new[1].endswith('-left.png'):
            turned.add(new[1])
    print(f'{changed} body beer lines become band lines; {len(turned)} turned pictures')
    if not write or not changed:
        return
    for art in sorted(turned):
        src = os.path.join(theme, art.replace('-left.png', '.png'))
        Image.open(src).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(theme, art))
    open(art_txt, 'w').write('\n'.join(out))


if __name__ == '__main__':
    main()
