"""Each drinking guest's glass, beer and bands as one nested sprite of his (gameprinter issue 169, step 2).

    python3 scripts/nested_beer.py THEME [--write]

THEME is a theme folder holding theme/ (the games checkout's tapper/themes/last-call, or the page's copy).

Why: the board draws a drink's bands (sprite-bonus_object-15) first of all its sprites, then the other
guests, then the drinker and his glass's outline (sprite-customer-24). Until 2026-12-16 the theme hung each
drinker's beer and the back of his glass on his lowest band and drew the front of his glass on the glass
sprite, so a guest standing beside him hid his beer wherever the guest's picture reached, which is further
than the original's sprite reaches: the red-hat guest's mug read empty as he picked it up at
tapper.beer-drinks.008 frame 568, the orange hat beside him over it. Shown the mug drawn whole in his hand,
in front of the guests drawn before him, the owner said '568 approved' (2026-12-16).

What it writes, for each drinking body (BODY, `sprite-customer-CODE@BANK`, his drinking picture), where his
lines stood:

    #+ sprite guest-drink-CODE-bankB depth 1
    #+ sprite_anchor guest-drink-CODE-bankB BODY
    #+ sprite_input guest-drink-CODE-bankB glass claim sprite-customer-24 at 32 0..0 left -32
    #+ sprite_input guest-drink-CODE-bankB bands count sprite-bonus_object-15 at 12 -16..0 left -22
    #+ sprite_slot guest-drink-CODE-bankB mug guest-glass at 32 0 on glass
    #+ sprite_slot guest-drink-CODE-bankB/mug beer beer-NAME under at -32 0 frame bands
    #+ sprite_slot guest-drink-CODE-bankB/mug arm ARM under at 0 0

His glass (the board's sprite 32 right of him, 32 left facing left) and his bands (12 right of him, 22 left,
from his own height up to 16 above) are claimed: neither the theme's own lines nor the board draw them.
While the board draws his glass, the mug in his hand is drawn after his own picture: under it his beer, in
the frame his count of bands names (beer-NAME-N.png, cut round his drinking picture, across the whole
glass: runway/guest_beer.py), and the arm piece the glass sprite drew beside him; over them the whole glass
(glass-24.png), as the shipped theme drew it where no one stood over it. A guest the board draws after him
still stands in front of his mug, as in the original (tapper.beer-drinks.012 frames 614-651). With no band left (the start and
the end of a drink) frame 0 draws no beer and the glass is drawn empty. Every part turns with him facing left.
The shared sprites (the glass, each arm piece, each NAME's beer, which other_banks.py's guests of other banks
share) are written once, before the first guest's block.

What it takes out: the lines that drew his drink before, of either form it was written in.
- The band-hung form (scripts/crowd_beer.py, 2026-12-08 to 2026-12-16): the beer, glass-back and
  glass-patch lines on sprite-bonus_object-15 that name him, his plain `also BODY art/drink/glass-back-...`
  line, his blank `#+ with ... also BODY art/obj/blank.png` line and the glass-front lines
  `#+ with BODY also sprite-customer-24... art/drink/glass-front-...`.
- The body form runway/new_guest_beer.py and runway/other_banks.py write for a new guest: twelve lines
  `#+ with sprite-bonus_object-15*N(+12|-22)&sprite-customer-24...*1(+32|-32) ... also BODY
  art/drink/beer-NAME-N.png 48 32 0 0`.
- His name in a `#+ with ... also sprite-customer-24... art/drink/glass-24.png` line, and the line if no
  name is left.
A piece of him the glass's sprite drew in front of the glass (`#+ with BODY also sprite-customer-24 ART`, the
round-eyed alien's raised arm and legs) is a slot of the mug drawn after it, and its lines go.
The arm piece is read from the glass sprite's `pic` lines as crowd_beer.py read it (a line of his alone,
else one naming him among others, else the plain line); those lines stay, for the other guests and the
moments his glass is not claimed.

It prints the pictures under art/drink no line of art.txt names any more (the -left beer copies and the
glass-back, glass-front and glass-patch pictures of the band-hung form): take them out of the theme with
`git rm`. A run after it finds no lines of either form and changes nothing. Run it again after
runway/new_guest_beer.py or runway/other_banks.py writes body lines. The attract mode's set
(`sprite-scene_customer-24`) and the bartender's drink are not a guest's in play and are left as they are.
"""
import os
import re
import sys

GLASS_ART = 'art/drink/glass-24.png'
SHARED_GLASS = 'guest-glass'
OLD_HEAD = "# Each guest's beer from the face to the bands, a picture for each count of bands"
NEW_HEAD = ("# Each guest's beer across his whole glass, a picture for each count of bands on the frames the game shows it "
            "(runway/guest_beer.py; records drink-guest-beer-*). In play, frame N of the beer in the mug of his nested "
            "sprite (scripts/nested_beer.py, below); in the attract mode one shared set on the attract mode's glass, "
            "left of the bands.")
SHARED_HEAD = ("# What the guests' drinks share (scripts/nested_beer.py): the glass, drawn whole over the beer in his hand, "
               "each guest's beer by the count of his bands, and each arm piece the glass's sprite draws beside him.")

# The band-hung form: the beer of count N on his lowest band, facing right (-12) or left (6).
BAND = re.compile(r'^#\+ with (.*) also sprite-bonus_object-15 art/drink/beer-([a-z0-9-]+?)-(\d)(-left)?\.png 48 32 (-?\d+) 0$')
# Its glass pieces on the bands: the back on his lowest band, a patch on each band above it.
BAND_GLASS = re.compile(r'^#\+ with (.*) also sprite-bonus_object-15 art/drink/glass-(back|patch)-[0-9a-f]+-bank\d[-0-9a-z]*\.png ')
# The body form new_guest_beer.py and other_banks.py write.
BODY_BEER = re.compile(
    r'^#\+ with sprite-bonus_object-15\*(\d)([+-]\d+)&sprite-customer-24(@\d)?\*1([+-]\d+) .*'
    r'also (sprite-customer-[0-9a-f]+@\d) art/drink/beer-([a-z0-9-]+)-(\d)\.png 48 32 0 0$')
PLAIN_BACK = re.compile(r'^also (sprite-customer-[0-9a-f]+@\d) art/drink/glass-back-[0-9a-f]+-bank\d\.png 48 32 0 0$')
BLANK = re.compile(r'^#\+ with (?:sprite-bonus_object-15\*1[+-]\d+&sprite-customer-24(?:@\d)?\*1[+-]\d+ )+'
                   r'also (sprite-customer-[0-9a-f]+@\d) art/obj/blank\.png 32 32 0 0$')
FRONT = re.compile(r'^#\+ with (sprite-customer-[0-9a-f]+@\d) also sprite-customer-24(@\d)? art/drink/glass-front-[0-9a-f]+-bank\d\.png 48 32 -32 0$')
# A piece of him drawn on his glass's sprite after the glass, in front of it (the round-eyed alien's raised arm
# and legs, drink-front-bankB.png): while the block claims the glass it is drawn after the mug instead.
PIECE = re.compile(r'^#\+ with (sprite-customer-[0-9a-f]+@\d) also sprite-customer-24(@\d)? (art/(?!drink/glass-)\S+\.png) (\d+) (\d+) (-?\d+) (-?\d+)$')
GLASS_LINE = re.compile(r'^#\+ with ((?:sprite-customer-[0-9a-f]+@\d ?)+) also (sprite-customer-24(?:@\d)?) art/drink/glass-24\.png 48 32 -32 0$')
ANCHOR = re.compile(r'^#\+ sprite_anchor guest-drink-[0-9a-f]+-bank\d (sprite-customer-[0-9a-f]+@\d)$')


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


def body_of_band(words):
    b = re.search(r'&(sprite-customer-[0-9a-f]+@\d)\*1[-+]\d+\+\d+&', words)
    return b.group(1) if b else None


def drinkers(lines):
    """Each drinking body with a line of either form, in the order of his first line: {body: beer NAME}."""
    out = {}
    for ln in lines:
        m = BAND.match(ln)
        if m and body_of_band(m.group(1)):
            out.setdefault(body_of_band(m.group(1)), m.group(2))
            continue
        m = BODY_BEER.match(ln)
        if m:
            out.setdefault(m.group(5), m.group(6))
    return out


def pieces(lines, body):
    """The pieces drawn on his glass's sprite in front of it: [(art, w, h, dx, dy)], each once."""
    out = []
    for ln in lines:
        m = PIECE.match(ln)
        if m and m.group(1) == body:
            p = (m.group(3), *m.group(4, 5, 6, 7))
            if p not in out:
                out.append(p)
    return out


def piece_sprite(art):
    return 'front-' + os.path.splitext(os.path.basename(art))[0]


def arm_sprite(art):
    return 'arm-' + os.path.splitext(os.path.basename(art))[0]


def block(body, name, arm, front=()):
    g = f'guest-drink-{stem(body)}'
    return [
        f'#+ sprite {g} depth 1',
        f'#+ sprite_anchor {g} {body}',
        f'#+ sprite_input {g} glass claim sprite-customer-24 at 32 0..0 left -32',
        f'#+ sprite_input {g} bands count sprite-bonus_object-15 at 12 -16..0 left -22',
        f'#+ sprite_slot {g} mug {SHARED_GLASS} at 32 0 on glass',
        f'#+ sprite_slot {g}/mug beer beer-{name} under at -32 0 frame bands',
    ] + ([f'#+ sprite_slot {g}/mug arm {arm_sprite(arm)} under at 0 0'] if arm else []) \
      + [f'#+ sprite_slot {g}/mug front{"" if i == 0 else i + 1} {piece_sprite(p[0])} at 0 0' for i, p in enumerate(front)]


def shared(lines, todo, arms, fronts):
    """The sprites the blocks share, each once: those art.txt has not got yet."""
    have = {ln.split()[2] for ln in lines if ln.startswith('#+ sprite ')}
    out = []
    if SHARED_GLASS not in have:
        out += [f'#+ sprite {SHARED_GLASS}', f'#+ sprite_frame {SHARED_GLASS} 1 {GLASS_ART} 48 32 -32 0']
        have.add(SHARED_GLASS)
    for body, name in todo.items():
        s = f'beer-{name}'
        if s not in have:
            out += [f'#+ sprite {s}'] + [f'#+ sprite_frame {s} {n} art/drink/beer-{name}-{n}.png 48 32 0 0'
                                         for n in range(1, 7)]
            have.add(s)
        a = arms.get(body)
        if a and arm_sprite(a) not in have:
            out += [f'#+ sprite {arm_sprite(a)}', f'#+ sprite_frame {arm_sprite(a)} 1 {a} 32 32 0 0']
            have.add(arm_sprite(a))
        for art, w, h, dx, dy in fronts.get(body, []):
            if piece_sprite(art) not in have:
                out += [f'#+ sprite {piece_sprite(art)}', f'#+ sprite_frame {piece_sprite(art)} 1 {art} {w} {h} {dx} {dy}']
                have.add(piece_sprite(art))
    return out


def rewrite(lines):
    """art.txt's lines with each drinker's old lines taken out and his block in their place."""
    todo = drinkers(lines)
    done = {m.group(1) for m in map(ANCHOR.match, lines) if m}
    todo = {b: n for b, n in todo.items() if b not in done}
    if not todo:
        return lines, todo
    arms = {b: picture_24(lines, b) for b in todo}
    fronts = {b: pieces(lines, b) for b in todo}

    def mine(ln):
        """The drinker of this line of his old drink, or None."""
        for rx, who in ((BAND, lambda m: body_of_band(m.group(1))), (BAND_GLASS, lambda m: body_of_band(m.group(1))),
                        (BODY_BEER, lambda m: m.group(5)), (PLAIN_BACK, lambda m: m.group(1)),
                        (BLANK, lambda m: m.group(1)), (FRONT, lambda m: m.group(1)), (PIECE, lambda m: m.group(1))):
            m = rx.match(ln)
            if m and who(m) in todo:
                return who(m)
        return None

    out, placed, first = [], set(), True
    for ln in lines:
        m = GLASS_LINE.match(ln)
        if m:
            rest = [b for b in m.group(1).split() if b not in todo]
            if rest:
                out.append(f'#+ with {" ".join(rest)} also {m.group(2)} {GLASS_ART} 48 32 -32 0')
            continue
        who = mine(ln)
        if who is None:
            out.append(ln)
            continue
        if who not in placed:
            if first:
                # Above the comment lines that say who the first guest is, the shared sprites under a comment of
                # their own; and the beer pictures' heading says how they are drawn now.
                k = len(out)
                while k and out[k - 1].startswith('# ') and not out[k - 1].startswith(OLD_HEAD):
                    k -= 1
                if k and out[k - 1].startswith(OLD_HEAD):
                    out[k - 1] = NEW_HEAD
                out[k:k] = [SHARED_HEAD] + shared(lines, todo, arms, fronts)
                first = False
            out += block(who, todo[who], arms[who], fronts[who])
            placed.add(who)
    return out, todo


def unnamed(theme, lines):
    """The pictures under art/drink no line names: the band-hung form's leftovers."""
    named = {w for ln in lines for w in ln.split() if w.startswith('art/drink/')}
    folder = os.path.join(theme, 'art', 'drink')
    pat = re.compile(r'^(glass-(back|front|patch)-.*|beer-.*-\d-left)\.png$')
    return sorted(f'art/drink/{f}' for f in os.listdir(folder) if pat.match(f) and f'art/drink/{f}' not in named)


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    theme = os.path.join(argv[0], 'theme')
    write = '--write' in argv
    art_txt = os.path.join(theme, 'art.txt')
    lines = open(art_txt).read().split('\n')
    out, todo = rewrite(lines)
    print(f'{len(todo)} drinking bodies get a nested sprite; art.txt {len(lines)} lines, {len(out)} after')
    if write and out != lines:
        open(art_txt, 'w').write('\n'.join(out))
    dead = unnamed(theme, out)
    if dead:
        print(f'{len(dead)} pictures under art/drink no line names; take them out of the theme:')
        print('\n'.join(f'  {d}' for d in dead))


if __name__ == '__main__':
    main()
