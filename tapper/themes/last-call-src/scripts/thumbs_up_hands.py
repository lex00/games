"""The thumbs-up hand of guests other than the old man, drawn with a hand picture the theme already has.

    python3 scripts/thumbs_up_hands.py THEME [--check]

THEME is a theme folder holding theme/ (the games checkout's tapper/themes/last-call, or the page's copy).

The board draws a satisfied guest's thumbs-up hand as a sprite of its own, customer 22, 32 right of his
body, in his colour bank. The theme drew a picture for it only beside the pushed-back old man (customer 1e,
`#+ with sprite-customer-1e@... pic sprite-customer-22@B`, one picture a bank: rusthat's light hand in bank 0,
orangehat's dark hand in bank 1, the cowboy's light hand in bank 3). Beside any other guest the board's own
small hand was left, under the theme's figures, so the guest's sleeve ended in nothing, and
`gp theme look coverage` boxed it in red as a body the theme draws in part (quest-log row
lastcall-red-rectangle-in-a-crowd, tapper.beer-drinks.011 frames 406 to 420: the red-hatted guest, customer
3c in bank 0, beside the drinker in the blue hat).

This writes a `#+ with` line for each guest below and each bank, drawing the hand picture of that bank, where
that bank's hand has his skin: customer 3c is the red-hatted guest in bank 0 (light skin), the green-hatted
guest in bank 1 (dark skin) and the purple-hatted guest in bank 3 (light skin), the same skins as the old
man's three hands. Guests whose skin no bank's hand has (customer 30, 7a and the punk guests 84, 8c, 94, 9c)
are not written: they need a hand of their own.

The lines go between two marker lines, written again on each run; --check says whether art.txt is up to date.
"""
import os
import sys

# Guest code: the banks whose hand picture (art/sprite-customer-22-bankB.png) has his skin.
GUESTS = {'3c': ('0', '1', '3')}

BEGIN = '# thumbs-up hands: begin (scripts/thumbs_up_hands.py writes this block; do not edit by hand)'
END = '# thumbs-up hands: end'


def block():
    out = [BEGIN]
    for code, banks in GUESTS.items():
        for b in banks:
            out.append(f'#+ with sprite-customer-{code}@{b} pic sprite-customer-22@{b} '
                       f'art/sprite-customer-22-bank{b}.png 32 32 0 0')
    out.append(END)
    return out


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    art_txt = os.path.join(argv[0], 'theme', 'art.txt')
    lines = open(art_txt).read().split('\n')
    if BEGIN in lines:
        a, b = lines.index(BEGIN), lines.index(END)
        new = lines[:a] + block() + lines[b + 1:]
    else:
        # After the old man's own hand lines, the last line that draws customer 22.
        at = max(i for i, ln in enumerate(lines) if ' pic sprite-customer-22@' in ln) + 1
        new = lines[:at] + block() + lines[at:]
    if '--check' in argv:
        print('art.txt is up to date' if new == lines else 'art.txt is stale: run without --check')
        sys.exit(0 if new == lines else 1)
    if new != lines:
        open(art_txt, 'w').write('\n'.join(new))
    print(f'{len(block()) - 2} lines between the markers')


if __name__ == '__main__':
    main()
