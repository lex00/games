"""The get-ready screen's basketball player (sprite-legend-be in bank 0), recoloured from his bar picture.

    python3 runway/legend_player_bank0.py COPY [RUN]

The how-to-play screen draws the sports bar's tall thin player in colour bank 0, a bank he has in no bar,
so the theme had no picture for it and the board's own art showed (the owner, 2026-12-05: 'on the get ready
screen, the basketball player had old art'). Between his bar's bank 3 and bank 0 the board changes one
thing: the shirt's pen goes from ff0000 to b6006d, and the ball, drawn in another pen of the same red,
stays. So his bank 3 picture is copied with the shirt turned to that magenta: a reddish pixel within one
game pixel of where the bank 0 original (RUN/poses/AR05/original.png, read from gp's home and never copied)
has the shirt's pen takes its hue. Writes COPY/theme/art/sprite-legend-be-bank0.png, the `pic` line in
art.txt after the bank 3 one, and the name in made-from.txt as placed. No call is made.
"""
import colorsys
import os
import sys

from PIL import Image

SHIRT = (0xb6, 0x00, 0x6d)
NAME = 'sprite-legend-be@0'
LINE = f'pic {NAME} art/sprite-legend-be-bank0.png 32 32 0 0'


def main():
    theme = os.path.join(sys.argv[1], 'theme')
    run = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.gameprinter/work/theme-runs/tapper/last-call')
    o = Image.open(os.path.join(run, 'poses', 'AR05', 'original.png')).convert('RGB')
    k = o.width // 32
    shirt = {(x, y) for y in range(32) for x in range(32) if o.getpixel((x * k + k // 2, y * k + k // 2)) == SHIRT}
    im = Image.open(os.path.join(theme, 'art', 'sprite-customer-be-bank3.png')).convert('RGBA')
    px = im.load()
    hue = colorsys.rgb_to_hls(*(c / 255 for c in SHIRT))[0]
    n = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            gx, gy = x * 32 // im.width, y * 32 // im.height
            if not any((gx + dx, gy + dy) in shirt for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if (h < 0.06 or h > 0.94) and s > 0.35 and l > 0.1:
                r2, g2, b2 = colorsys.hls_to_rgb(hue, l * 0.9, s)
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
                n += 1
    im.save(os.path.join(theme, 'art', 'sprite-legend-be-bank0.png'))
    path = os.path.join(theme, 'art.txt')
    text = open(path).read()
    if LINE not in text:
        after = 'pic sprite-legend-be@3 art/sprite-legend-be-bank3.png 32 32 0 0\n'
        assert after in text
        text = text.replace(after, after + '# The get-ready screen draws him in bank 0: his bank 3 picture with the shirt magenta (runway/legend_player_bank0.py).\n' + LINE + '\n')
        open(path, 'w').write(text)
    mf = os.path.join(theme, 'made-from.txt')
    rec = open(mf).read()
    if NAME not in rec.split():
        open(mf, 'w').write(rec.rstrip('\n') + f'\nplaced {NAME}\n')
    print(f'{n} pixels of shirt to magenta')


if __name__ == '__main__':
    main()
