"""A guest's picture in another colour bank: the game's own colour swap, done to our picture.

The board draws one set of sprite codes as several guests by colour bank, and between banks only the
colours of some pens change (the owner, 2026-12-05: 'all of these sprites have 2 versions in the game
only diff is colors', 'i want them done'). CHARS gives, for each character, the colours of his own bank
(`keep`: colours no bank changes) and for each other bank the pairs FROM -> TO the board's palette swaps.
A pixel of our picture goes to the nearest of his own bank's colours (by hue when it has colour, by
lightness when it is grey), and where that colour is swapped it takes the new hue, with its saturation and
lightness scaled by the swap, so our shading stays. Dark outline pixels and clear pixels are left.
"""
import colorsys

from PIL import Image

def hx(s): return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
def hls(c): return colorsys.rgb_to_hls(*c)

SKIN, DARK = 'ff9249', '6d2400'
# The mop-haired punk's rouge and lips (db0000) go to a light red on her fair-skinned banks: our picture
# shades them dark on her brown skin, and kept as they are they read as dark blotches on fair skin.
CHARS = {
    'flattop':   {'own': 0, 'keep': ['ffffff', SKIN, 'ff0049', 'ff9200'], 1: [(SKIN, DARK), ('db0000', '00b600'), ('b6006d', '0000b6')], 3: [('db0000', 'b60092'), ('b6006d', 'ff0000')]},
    'safetypin': {'own': 3, 'keep': ['ffffff', SKIN, '0092ff'], 0: [('922400', 'ff9200'), ('6d6d6d', 'db4924')], 1: [(SKIN, DARK), ('922400', '000000'), ('6d6d6d', 'ff4900')]},
    'spikes':    {'own': 0, 'keep': ['ffffff', SKIN, 'db0000'], 1: [(SKIN, DARK), ('009200', '6d6d6d'), ('db4924', 'ff4900'), ('db0000', '00b600')], 3: [('009200', '004992'), ('db4924', '6d6d6d'), ('db0000', 'b60092')]},
    'mop':       {'own': 1, 'keep': ['ffffff', DARK, '2492ff'], 0: [('0000b6', 'b6006d'), (DARK, SKIN), ('00b600', 'db0000'), ('6d6d6d', '009200'), ('db0000', 'ff7373')], 3: [('0000b6', 'ff0000'), (DARK, SKIN), ('00b600', 'b60092'), ('6d6d6d', '004992'), ('db0000', 'ff7373')]},
    'stalkeye':  {'own': 3, 'dark': True, 'keep': ['ffffff', 'ff0049'], 0: [('b60092', 'db0000')], 1: [('b60092', '00b600')]},
    'redfin':    {'own': 3, 'keep': ['ffffff', '0092ff'], 0: [('ff0000', 'b6006d')], 1: [('ff0000', '0000b6')]},
    'bigmouth':  {'own': 3, 'keep': ['ffffff', 'ff0049'], 0: [('004992', '009200'), ('6d6d6d', 'db4924')], 1: [('ff0049', 'db0000', 'strong'), ('004992', '6d6d6d'), ('6d6d6d', 'ff4900')]},
    'crested':   {'own': 1, 'keep': ['ffffff', 'ff0000'], 0: [('6d6d6d', '009200'), ('ff4900', 'db4924')], 3: [('6d6d6d', '004992'), ('ff4900', '6d6d6d')]},
    'dancer':    {'own': 3, 'keep': ['ffffff', '004992', 'ff0049', 'ff9200'], 0: [('b60092', 'db0000'), ('6d6d6d', 'db4924')], 1: [('b60092', '00b600'), ('6d6d6d', 'ff4900')]},
}
GREY_S = 0.18


def grey(c):
    h, l, s = hls(c)
    return s < GREY_S or l < 0.06 or l > 0.97


def sv(c):
    """HSV saturation: how far a colour is from white. Skin in shadow has the hair's red hue and is paler."""
    return (max(c) - min(c)) / max(max(c), 1e-6)


def hue_d(a, b):
    d = abs(a - b) % 1.0
    return min(d, 1 - d)


def near(guide, gx, gy, r):
    """The original's pens within r game pixels of (gx, gy): None is clear."""
    return [guide[y][x] for y in range(max(0, gy - r), min(len(guide), gy + r + 1))
            for x in range(max(0, gx - r), min(len(guide[0]), gx + r + 1))]


def recolor(im, char, bank, guide=None):
    """guide: the original's own-bank sprite as rows of pens (r, g, b in 0..1, None where clear), one a game
    pixel. With it a pen the original does not have near a pixel's place counts against that pen, so skin beside the
    hair stays skin, and where the original is black all round (the inside of a mouth) a dark pixel is left."""
    spec = CHARS[char]
    swaps = {hx(p[0]): hx(p[1]) for p in spec[bank]}
    strong = {hx(p[0]) for p in spec[bank] if len(p) > 2}
    anchors = set(swaps) | {hx(k) for k in spec['keep']}
    for other in (0, 1, 2, 3):                        # colours another bank swaps and this one keeps are his too
        for p in spec.get(other, []) if other != bank else []:
            anchors.add(hx(p[0]))
    chroma = [a for a in anchors if not grey(a)]
    greys = [a for a in anchors if grey(a)] + [hx('000000')]
    im = im.convert('RGBA')
    px = im.load()
    told = []
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al == 0:
                continue
            c = (r / 255, g / 255, b / 255)
            h, l, s = hls(c)
            if l < 0.13:
                continue
            if guide:
                gx, gy = x * len(guide[0]) // im.width, y * len(guide) // im.height
                # `dark`: a figure the pose draws its own skin on where the original is black lines (closed
                # eyelids, a navel): there a dark pixel of a swapped pen's hue is skin, and is recoloured too
                # (the owner, 2026-12-06: 'recolors too?', the red and green stalk-eyed guests kept purple lids)
                skin_here = spec.get('dark') and s > 0.3 and any(hue_d(hls(a)[0], h) < 0.08 for a in swaps)
                if l < 0.4 and sum(p == (0, 0, 0) for p in near(guide, gx, gy, 1)) >= 7 and not skin_here:
                    continue
                if l > 0.7 and (1.0, 1.0, 1.0) in near(guide, gx, gy, 1):   # the shading of an eye's or a tooth's white
                    continue
                far = {}
                for r, cost in ((1, 0.0), (2, 0.001), (4, 0.03)):
                    for p in near(guide, gx, gy, r):
                        far.setdefault(p, cost)
            else:
                far = None
            away = (lambda a: 0.0) if far is None else (lambda a: far.get(a, 0.08))
            if s < GREY_S:
                src = min(greys, key=lambda a: abs(hls(a)[1] - l) + away(a) * (a != (0, 0, 0)))
                here = [a for a in chroma if far is not None and far.get(a, 1) == 0.0]
                if here and far.get(src, 1) >= 0.03 and l > 0.4:
                    # A pale highlight on a coloured body, with no white or grey pen near: it is the body's.
                    src = min(here, key=lambda a: hue_d(hls(a)[0], h))
                    s = max(s, 0.3)
            else:
                src = min(chroma, key=lambda a: hue_d(hls(a)[0], h) + 0.15 * abs(hls(a)[1] - l) + 0.5 * abs(sv(a) - sv(c)) + away(a))
            if far is not None and s >= GREY_S:
                # Two pens of one hue (his red hair and his red lenses): the original says which is here.
                rivals = [a for a in chroma if hue_d(hls(a)[0], hls(src)[0]) < 0.1 and abs(sv(a) - sv(src)) < 0.15]
                src = min(rivals, key=lambda a: (far.get(a, 0.08), a != src))
            if src in swaps:
                told.append((x, y, src, h, l, s))
    # A picture drawn duller or darker than the pen it stands for (a navy, shaded mop of hair for the board's
    # full blue) is lifted to the pen's own lightness and colour first, so every pose of a character lands
    # on the same colours in another bank.
    lift = {}
    for src in swaps:
        mine = sorted((t[4], t[5]) for t in told if t[2] == src)
        if len(mine) < 30 or grey(src):
            continue
        ml = mine[len(mine) // 2][0]
        ms = sorted(m[1] for m in mine)[len(mine) // 2]
        sl, ss = hls(src)[1], hls(src)[2]
        lift[src] = (min(1.6, sl / ml) if ml < 0.8 * sl else 1.0, min(2.0, 0.7 * ss / ms) if ms < 0.6 * ss else 1.0)
    for x, y, src, h, l, s in told:
        al = px[x, y][3]
        kl, ks = lift.get(src, (1.0, 1.0))
        l, s = min(0.96, l * kl), min(1.0, s * ks)
        dst = swaps[src]
        sh, sl, ss = hls(src)
        dh, dl, ds = hls(dst)
        ratio = (max(dl, 0.08) / max(sl, 0.08)) ** 0.7
        nl = min(0.96, l * ratio)
        if grey(dst):
            nh, ns = h, s * 0.12
            if dl < 0.06:
                nl = l * 0.3
        elif grey(src):
            nh, ns = dh, ds * 0.75
        else:
            nh, ns = (dh + ((h - sh + 0.5) % 1.0 - 0.5) * 0.5) % 1.0, max(0.0, min(1.0, s * ds / max(ss, 0.2)))
        if src in strong:                         # a swap our picture's own colour sits too near: the new hue outright, deep
            if s < 0.4 or l > 0.8:                # the pale shading of his eyes and teeth is not skin
                continue
            nh, ns, nl = dh, max(ns, 0.9), l * 0.78
        r2, g2, b2 = colorsys.hls_to_rgb(nh, nl, ns)
        px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), al)
    return im
