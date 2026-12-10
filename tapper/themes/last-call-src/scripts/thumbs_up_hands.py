"""The thumbs-up hand of guests other than the old man.

    python3 scripts/thumbs_up_hands.py THEME [--check]

THEME is a theme folder holding theme/ (the games checkout's tapper/themes/last-call, or the page's copy).

The board draws a satisfied guest's thumbs-up hand as a sprite of its own, customer 22, beside his body (32 to
his right, or 32 to his left when he faces left), in his colour bank. The theme drew a picture for it only
beside the pushed-back old man (customer 1e, `#+ with sprite-customer-1e@... pic sprite-customer-22@B`, one
picture a bank: rusthat's light hand in bank 0, orangehat's dark hand in bank 1, the cowboy's light hand in
bank 3). Beside any other guest the board's own small hand was left, under the theme's figures, so the
guest's sleeve ended in nothing, and `gp theme look coverage` boxed it in red as a body the theme draws in
part (quest-log rows lastcall-red-rectangle-in-a-crowd and lastcall-thumbs-up-hands).

SAME: guests whose skin one of the three hands already has draw that hand as it is: customer 3c is the
red-hatted guest in bank 0 (light skin), the green-hatted guest in bank 1 (dark skin) and the purple-hatted
guest in bank 3 (light skin).

RECOLOURED: every other guest the clips show with the hand gets a hand of his own, art/hands/
sprite-customer-22-with-CODE-bankB.png, made here from the nearest of the three hands by his skin: each
pixel's colour times his skin over that hand's skin, channel by channel, so the outline (the hand's own skin,
darker) and the shading keep their steps. His skin is read from his own approved drinking picture (the same
character and bank: DRINK below), the median of the skin-coloured pixels of its fist, where the glass's handle
closes (the guest's own pixels x 25 to 31, y 12 to 18). The hands have no cuff, so a sleeve or a bare arm meets
them the same way.

The lines go between two marker lines, written again on each run with the pictures; --check says whether
art.txt and the pictures are up to date.
"""
import colorsys
import os
import sys

import numpy as np
from PIL import Image

# Guest code: the banks whose hand picture (art/sprite-customer-22-bankB.png) has his skin.
SAME = {'3c': ('0', '1', '3')}

# Guest code: (the banks the clips show him with the hand, his drinking body's code, which has his skin).
RECOLOURED = {
    '30': ('013', '31'),
    '7a': ('013', '7e'),
    '84': ('013', '85'),
    '8c': ('013', '8d'),
    '94': ('013', '95'),
    '9c': ('013', '9d'),
    # The sports room's guests (the batter b0, the helmeted player b8, the thin player c0 and the racket
    # player c8): their drinking bodies are b1, b9, c1 and c9.
    'b0': ('13', 'b1'),
    'b8': ('013', 'b9'),
    'c0': ('13', 'c1'),
    'c8': ('13', 'c9'),
}

# A hand drawn beside two guests: it joins the figure of the nearest guest it touches, who is not always the
# one giving it. Where the giver stands exactly DX right of the hand (the board's own offset, 32 or -32), this
# line names him by that place (`sprite-customer-CODE@B*1+DX`), and the block puts these lines first so they
# hold before the figure's. (code, bank, DX): in tapper.beer-drinks.009 the green guest 30 gives it facing
# right while the hatted guest 3c walks past nearer (frames 288 to 293); in tapper.beer-drinks.012 the old man
# 1e gives it facing left while guest 7a stands on the hand (frames 602 to 609).
GIVER_AT = [('30', '1', -32), ('1e', '1', 32),
            # The old man with a full glass sliding to him: the glass comes nearer the hand than he is, and
            # for those frames the hand was the board's own (the owner, 2026-12-10, on the attract mode's
            # instruction screen: "grey cowboys old 8bit hand shows while beer is sliding toward him").
            ('1e', '0', -32), ('1e', '1', -32), ('1e', '3', -32), ('1e', '0', 32), ('1e', '3', 32)]

BEGIN = '# thumbs-up hands: begin (scripts/thumbs_up_hands.py writes this block; do not edit by hand)'
END = '# thumbs-up hands: end'
FIST = (25, 12, 32, 19)      # game pixels of the drinking picture: his fist round the glass's handle


def skin_of(img):
    """The median colour of the skin-coloured pixels of an RGBA picture's pixels, or None."""
    px = img.reshape(-1, 4)
    px = px[px[:, 3] > 200][:, :3].astype(float) / 255
    keep = []
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if 0.015 <= h <= 0.12 and 0.15 <= s <= 0.85 and v >= 0.18 and r > g > b:
            keep.append((r, g, b))
    return np.median(np.array(keep), axis=0) * 255 if len(keep) >= 20 else None


def hand_skin(hand):
    """A hand picture's skin: the median of its lighter half, its outline left out."""
    px = hand.reshape(-1, 4)
    px = px[px[:, 3] > 200][:, :3].astype(float)
    lum = px.sum(axis=1)
    return np.median(px[lum >= np.median(lum)], axis=0)


def pictures(theme):
    """{(code, bank): (art path, picture as RGBA array, note)} for every RECOLOURED guest."""
    art = os.path.join(theme, 'art')
    hands = {b: np.asarray(Image.open(os.path.join(art, f'sprite-customer-22-bank{b}.png')).convert('RGBA'))
             for b in '013'}
    skins = {b: hand_skin(h) for b, h in hands.items()}
    out = {}
    for code, (banks, drink) in RECOLOURED.items():
        for b in banks:
            body = np.asarray(Image.open(os.path.join(art, f'sprite-customer-{drink}-bank{b}.png')).convert('RGBA'))
            u = body.shape[0] // 32
            skin = skin_of(body[FIST[1] * u:FIST[3] * u, FIST[0] * u:FIST[2] * u])
            if skin is None:
                skin = skin_of(body)
            src = min(skins, key=lambda k: np.abs(skins[k] - skin).sum())
            h = hands[src].astype(float)
            h[..., :3] = np.clip(h[..., :3] * (skin / skins[src]), 0, 255)
            name = f'art/hands/sprite-customer-22-with-{code}-bank{b}.png'
            note = f'skin {tuple(int(c) for c in skin)} from {drink}@{b}, from the bank {src} hand'
            out[(code, b)] = (name, h.round().astype(np.uint8), note)
    return out


def hand_of(code, b, made):
    """The picture of guest CODE's hand in bank B."""
    if (code, b) in made:
        return made[(code, b)][0]
    return f'art/sprite-customer-22-bank{b}.png'      # the old man's and SAME's


def block(made):
    out = [BEGIN]
    for code, b, dx in GIVER_AT:
        out.append(f'#+ with sprite-customer-{code}@{b}*1{dx:+d} pic sprite-customer-22@{b} '
                   f'{hand_of(code, b, made)} 32 32 0 0')
    # The attract mode's instruction screen draws the old man and his hand as scene_customer sprites.
    for code, b, dx in GIVER_AT:
        if code == '1e' and dx == -32:
            out.append(f'#+ with sprite-scene_customer-1e@{b}*1{dx:+d} pic sprite-scene_customer-22@{b} '
                       f'art/sprite-scene_customer-22-bank{b}.png 32 32 0 0')
    for code, banks in SAME.items():
        for b in banks:
            out.append(f'#+ with sprite-customer-{code}@{b} pic sprite-customer-22@{b} '
                       f'art/sprite-customer-22-bank{b}.png 32 32 0 0')
    for (code, b), (name, _, _) in sorted(made.items()):
        out.append(f'#+ with sprite-customer-{code}@{b} pic sprite-customer-22@{b} {name} 32 32 0 0')
    out.append(END)
    return out


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    theme = os.path.join(argv[0], 'theme')
    art_txt = os.path.join(theme, 'art.txt')
    lines = open(art_txt).read().split('\n')
    made = pictures(theme)
    if BEGIN in lines:
        a, b = lines.index(BEGIN), lines.index(END)
        new = lines[:a] + block(made) + lines[b + 1:]
    else:
        # After the old man's own hand lines, the last line that draws customer 22.
        at = max(i for i, ln in enumerate(lines) if ' pic sprite-customer-22@' in ln) + 1
        new = lines[:at] + block(made) + lines[at:]
    stale = [n for n, a, _ in made.values()
             if not os.path.exists(os.path.join(theme, n))
             or not np.array_equal(np.asarray(Image.open(os.path.join(theme, n)).convert('RGBA')), a)]
    if '--check' in argv:
        ok = new == lines and not stale
        print('art.txt and the hands are up to date' if ok else f'stale: art.txt {new != lines}, {len(stale)} hands')
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.join(theme, 'art/hands'), exist_ok=True)
    for (code, b), (name, a, note) in sorted(made.items()):
        Image.fromarray(a, 'RGBA').save(os.path.join(theme, name))
        print(f'{code}@{b}: {name}, {note}')
    if new != lines:
        open(art_txt, 'w').write('\n'.join(new))
    print(f'{len(block(made)) - 2} lines between the markers')


if __name__ == '__main__':
    main()
