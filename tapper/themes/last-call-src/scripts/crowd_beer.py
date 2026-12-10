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

The glass goes with the beer. The board draws the glass's outline (sprite-customer-24) after the drinker,
over a guest who stands over his glass, and the theme drew its whole glass there (glass-24.png, one for
every drinker): with the beer on the bands and the glass in front, the owner saw an empty glass in front
of the guest, her hair and the doorway through it (2026-12-09, tapper.beer-drinks.008 frames 150 to 260:
'no beer in his mug that's just her hair and the door'). So each drinking body's glass is cut in two by his
own picture and the glass sprite's own picture beside him (the arm piece every guest of a bank shares):
glass-front-CODE-bankB.png, the glass where either has a pixel (the loop round his fist, the rim over his arm), stays on sprite-customer-24 in front of everything; glass-back-CODE-bankB.png, the
rest, is drawn by his lowest band after his beer (and its turned copy, -left), behind the guest. The board
lists his bands from the lowest up, so the upper ones are drawn after it, each its own picture (band.png)
over the back, where the whole glass on sprite-customer-24 lay over them: each upper band draws the piece
of the back under its own picture again (glass-patch-CODE-bankB-K.png, 6 by 2 game pixels where its picture
is, so the band's figure stands no lower than its picture for gp theme look check). The board draws his glass with no band left too (at
the start and end of a drink, 908 frames of the twelve beer-drinks clips): then the back is drawn with his
body (a plain `also`), and while he has a band a `#+ with` line of his bands draws a blank picture on his
body in its place. Neither picture has a pixel under the back, so an uncrowded drink draws the same pixels as
before: the back and the beer under his picture, the front over it.

With --write it writes the turned pictures and replaces each body line in art.txt, where it stood, with its
band line, then cuts the glasses as above. A run after it finds no body lines and no shared glass lines of
those bodies and does nothing; run it again after runway/new_guest_beer.py or runway/other_banks.py writes
body lines.
"""
import os
import re
import sys

import numpy as np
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


BAND = re.compile(r'^#\+ with (.*) also sprite-bonus_object-15 art/drink/beer-([a-z0-9-]+?)-(\d)(-left)?\.png 48 32 (-?\d+) 0$')
GLASS_LINE = re.compile(r'^#\+ with ((?:sprite-customer-[0-9a-f]+@\d ?)+) also (sprite-customer-24(?:@\d)?) art/drink/glass-24\.png 48 32 -32 0$')


# The band's own picture, in its cell, in game pixels: band.png at x 24 to 29, band-left.png at 11 to 16, both
# rows 15 and 16.
PATCH_X, PATCH_X_LEFT, PATCH_Y, PATCH_W, PATCH_H = 24, 11, 15, 6, 2


def stem(body):
    code, bank = body[len('sprite-customer-'):].split('@')
    return f'{code}-bank{bank}'


def picture_24(lines, body):
    """The picture the glass's sprite (sprite-customer-24, of his bank) draws beside him: a `#+ with` line of
    his alone, else one naming him among others, else the plain line."""
    name = 'sprite-customer-24@' + body.split('@')[1]
    alone = among = plain = None
    for ln in lines:
        m = re.match(r'^#\+ with ((?:sprite-customer-[0-9a-f]+@\d ?)+) pic ' + re.escape(name) + r' (\S+) 32 32 0 0$', ln)
        if m and body in m.group(1).split():
            if len(m.group(1).split()) == 1:
                alone = alone or m.group(2)
            else:
                among = among or m.group(2)
        m = re.match(r'^pic ' + re.escape(name) + r' (\S+) 32 32 0 0$', ln)
        if m:
            plain = m.group(1)
    return alone or among or plain


def glass(theme, lines, write):
    """Cut each drinking body's glass in two and draw the back with the beer (the docstring's last part)."""
    bodies, words, ways = [], {}, {}
    for ln in lines:
        m = BAND.match(ln)
        if not m:
            continue
        b = re.search(r'&(sprite-customer-[0-9a-f]+@\d)\*1([-+]\d+)\+0&', m.group(1))
        body, right = b.group(1), b.group(2) == '-12'
        if body not in bodies:
            bodies.append(body)
        for g in sorted(set(re.findall(r'&(sprite-customer-24(?:@\d)?)\*1', m.group(1)))):
            words.setdefault(body, set()).add(
                f'sprite-bonus_object-15*1+12&{g}*1+32' if right else f'sprite-bonus_object-15*1-22&{g}*1-32')
            ways.setdefault((body, right), set()).add(g)
    done = {re.search(r'glass-back-([0-9a-f]+-bank\d)', ln).group(1) for ln in lines if 'art/drink/glass-back-' in ln}
    todo = [b for b in bodies if stem(b) not in done]
    print(f'{len(todo)} drinking bodies get their glass cut in two')
    if not write or not todo:
        return lines
    pics = {}
    for ln in lines:
        m = re.match(r'^pic (sprite-customer-[0-9a-f]+@\d) (\S+) 32 32 0 0$', ln)
        if m and m.group(1) in todo:
            pics[m.group(1)] = m.group(2)
    g24 = np.asarray(Image.open(os.path.join(theme, 'art/drink/glass-24.png')).convert('RGBA'))
    h, w = g24.shape[:2]
    unit = h // 32                   # art pixels a game pixel
    for body in todo:
        on = np.zeros((h, w), bool)
        fig = np.asarray(Image.open(os.path.join(theme, pics[body])).convert('RGBA'))[..., 3] > 0
        on[:, :32 * unit] |= fig[:h, :32 * unit]
        p24 = picture_24(lines, body)
        if p24:
            arm = np.asarray(Image.open(os.path.join(theme, p24)).convert('RGBA'))[..., 3] > 0
            on[:, 32 * unit:] |= arm[:h, :w - 32 * unit]
        front, back = g24.copy(), g24.copy()
        front[~on] = 0
        back[on] = 0
        Image.fromarray(front, 'RGBA').save(os.path.join(theme, f'art/drink/glass-front-{stem(body)}.png'))
        Image.fromarray(back, 'RGBA').save(os.path.join(theme, f'art/drink/glass-back-{stem(body)}.png'))
        left = back[:, ::-1]
        Image.fromarray(left, 'RGBA').save(os.path.join(theme, f'art/drink/glass-back-{stem(body)}-left.png'))
        # The piece of the back under each upper band's own picture (band.png, band-left.png), in the band's
        # cell: the back lies at the band's -12 (facing right) or +6 (left), the band k-th above his lowest
        # 2k higher.
        for k in range(1, 6):
            for img, x0, way in ((back, PATCH_X + 12, ''), (left, PATCH_X_LEFT - 6, '-left')):
                y0 = PATCH_Y - 2 * k
                piece = img[y0 * unit:(y0 + PATCH_H) * unit, x0 * unit:(x0 + PATCH_W) * unit]
                name = os.path.join(theme, f'art/drink/glass-patch-{stem(body)}-{k}{way}.png')
                if piece[..., 3].any():
                    Image.fromarray(np.ascontiguousarray(piece), 'RGBA').save(name)
    # Where each body's band lines end, one way and the other: the back goes after the beer, over it.
    last = {}
    for i, ln in enumerate(lines):
        m = BAND.match(ln)
        if m:
            b = re.search(r'&(sprite-customer-[0-9a-f]+@\d)\*1([-+]\d+)\+0&', m.group(1))
            last[(b.group(1), b.group(2) == '-12')] = i
    first = {}
    for i, ln in enumerate(lines):
        m = BAND.match(ln)
        if m:
            first.setdefault(re.search(r'&(sprite-customer-[0-9a-f]+@\d)\*1', m.group(1)).group(1), i)
    out = []
    for i, ln in enumerate(lines):
        m = GLASS_LINE.match(ln)
        if m:
            names = m.group(1).split()
            rest = [b for b in names if b not in todo]
            if rest:
                out.append(f'#+ with {" ".join(rest)} also {m.group(2)} art/drink/glass-24.png 48 32 -32 0')
            for b in names:
                if b in todo:
                    out.append(f'#+ with {b} also {m.group(2)} art/drink/glass-front-{stem(b)}.png 48 32 -32 0')
            continue
        for body in todo:
            if first.get(body) == i:
                out.append(f'also {body} art/drink/glass-back-{stem(body)}.png 48 32 0 0')
                out.append(f'#+ with {" ".join(sorted(words[body]))} also {body} art/obj/blank.png 32 32 0 0')
        out.append(ln)
        for body in todo:
            for right in (True, False):
                if last.get((body, right)) == i:
                    art, at = (f'glass-back-{stem(body)}.png', -12) if right else (f'glass-back-{stem(body)}-left.png', 6)
                    me, gx = (f'{body}*1-12', '+20') if right else (f'{body}*1+22', '-10')
                    words_0 = ' '.join(f'sprite-bonus_object-15*1+0&{me}+0&{g}*1{gx}' for g in sorted(ways[(body, right)]))
                    out.append(f'#+ with {words_0} also sprite-bonus_object-15 art/drink/{art} 48 32 {at} 0')
                    # The bands above his lowest are drawn after it (the board lists them from the lowest up), each
                    # its own picture over the back: each draws the piece of the back under its own picture again.
                    for k in range(1, 6):
                        patch = f'glass-patch-{stem(body)}-{k}{"" if right else "-left"}.png'
                        if not os.path.exists(os.path.join(theme, 'art/drink', patch)):
                            continue
                        words_k = ' '.join(f'sprite-bonus_object-15*1+0&{me}+{2 * k}&{g}*1{gx}'
                                           for g in sorted(ways[(body, right)]))
                        bx = PATCH_X if right else PATCH_X_LEFT
                        out.append(f'#+ with {words_k} also sprite-bonus_object-15 art/drink/{patch} '
                                   f'{PATCH_W} {PATCH_H} {bx} {PATCH_Y}')
    return out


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
    if write:
        for art in sorted(turned):
            src = os.path.join(theme, art.replace('-left.png', '.png'))
            Image.open(src).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(theme, art))
    out = glass(theme, out, write)
    if write and out != lines:
        open(art_txt, 'w').write('\n'.join(out))


if __name__ == '__main__':
    main()
