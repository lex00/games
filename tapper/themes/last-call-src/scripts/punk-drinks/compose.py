# compose.py: before and after of the eight punk guests' drinks (head, sprite 24 by the rule that holds, glass, beer of 6 bands),
# the first-room owners C01, D01, B01 (no rule of the diff names their heads), and the eight catches (head, borrowed 23@K, mug).
import os
from PIL import Image, ImageDraw
T = os.path.expanduser('~/Documents/checkouts/lex00/games/tapper/themes/last-call/theme/art/')
HERE = os.path.dirname(os.path.abspath(__file__))
G = [('greenmohawk','DX01','85',1,'flattop','84'),('purplemohawk','DY01','85',3,'flattop','84'),('goldpin','DT01','8d',0,'safetypin','8c'),('redpin','DU01','8d',1,'safetypin','8c'),
     ('greyjacket','DV01','95',1,'spikes','94'),('bluejacket','DW01','95',3,'spikes','94'),('plummop','DR01','9d',0,'mop','9c'),('redmop','DS01','9d',3,'mop','9c')]
def im(p): return Image.open(p).convert('RGBA')
def drink(head, b, beer, fist):
    c = Image.new('RGBA', (512, 256), (30, 30, 36, 255))
    c.alpha_composite(im(T + f'sprite-customer-{head}-bank{b}.png'), (0, 0))
    c.alpha_composite(im(fist), (256, 0))
    c.alpha_composite(im(T + 'drink/glass-24.png'), (0, 0))
    if beer: c.alpha_composite(im(T + f'drink/beer-{beer}-6.png'), (0, 0))
    return c
def zoom(c): return c.crop((150, 30, 400, 190)).resize((500, 320), Image.NEAREST)
rows = []
for n, cell, h, b, beer, slide in G:
    before = drink(h, b, beer, T + f'sprite-customer-24-bank{b}.png')
    after = drink(h, b, beer, f'{HERE}/out/sprite-customer-24-with-{h}-bank{b}.png')
    rows.append((f'{n} {cell} {h}@{b}', [before, zoom(before), after, zoom(after)]))
for cell, h, b in [('C01', '7e', 0), ('D01', '3d', 1), ('B01', '1f', 3)]:
    c = drink(h, b, None, T + f'sprite-customer-24-bank{b}.png')
    rows.append((f'first room {cell} {h}@{b}: unchanged (no new rule names this head)', [c, zoom(c)]))
W = 512 + 500 + 512 + 500 + 50; H = 340
o = Image.new('RGBA', (W, H * len(rows) + 30), (50, 50, 58, 255)); d = ImageDraw.Draw(o)
d.text((6, 6), 'BEFORE (sprite-customer-24-bankK)                                  AFTER (sprite-customer-24-with-HEAD-bankK)', fill='white')
for i, (label, tiles) in enumerate(rows):
    y = 30 + i * H; x = 0
    d.text((6, y), label, fill='white')
    for t in tiles:
        o.alpha_composite(t, (x, y + 14)); x += t.width + 12
o.save(f'{HERE}/before-after.png')
# catches
o = Image.new('RGBA', (8 * 330, 220), (50, 50, 58, 255)); d = ImageDraw.Draw(o)
for i, (n, cell, h, b, beer, s) in enumerate(G):
    c = Image.new('RGBA', (512, 320), (30, 30, 36, 255))
    c.alpha_composite(im(T + f'sprite-customer-{s}-bank{b}.png'), (0, 0))
    c.alpha_composite(im(T + f'sprite-customer-23-bank{b}.png'), (256, 64))
    c.alpha_composite(im(T + 'obj/mug-held.png'), (256, 64))
    o.alpha_composite(c.resize((320, 200)), (i * 330, 18)); d.text((i * 330 + 4, 2), f'{n} {s}@{b} + 23@{b}', fill='white')
o.save(f'{HERE}/catches.png')
