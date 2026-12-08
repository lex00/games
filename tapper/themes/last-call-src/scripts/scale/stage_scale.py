"""stage_scale.py THEME/art.txt N: the rooms' scale in art.txt set to N (the `stage` line), from the scale it has.

Every `stage_piece NAME FILE W H` size is multiplied by N over the old scale, so each piece keeps its place and its
box on the screen (a room rule lays a piece at its own size, in stage pixels), and each `#+ room_scroll PIECE DX
EVERY` keeps its speed in game pixels: DX times the ratio, with DX and EVERY then divided by what divides both, so
a strip that moved one stage pixel every 8 frames at 2 moves one every 2 at 8. No picture is read or written: the
page draws a piece's picture into its box whatever the picture's own size, so a picture can stay smaller than its
box. Run once for a change of scale; a second run with the same N changes nothing.
"""
import math
import sys

path, n = sys.argv[1], int(sys.argv[2])
lines = open(path).read().split('\n')
old = next(int(l.split()[1]) for l in lines if l.startswith('stage '))
if n % old and old % n:
    sys.exit(f'stage {old} to {n}: not a whole ratio')
num, den = n, old
out = []
pieces = scrolls = 0
for l in lines:
    w = l.split()
    if w[:1] == ['stage'] and len(w) == 8:
        l = ' '.join(['stage', str(n)] + w[2:])
    elif w[:1] == ['stage_piece'] and len(w) == 5:
        a, b = int(w[3]) * num, int(w[4]) * num
        if a % den or b % den:
            sys.exit(f'{l}: its size at {n} is not whole')
        l = ' '.join(w[:3] + [str(a // den), str(b // den)])
        pieces += 1
    elif w[:2] == ['#+', 'room_scroll'] and len(w) == 5:
        dx, every = int(w[3]) * num, int(w[4]) * den
        g = math.gcd(abs(dx), every)
        l = ' '.join(w[:3] + [str(dx // g), str(every // g)])
        scrolls += 1
    out.append(l)
open(path, 'w').write('\n'.join(out))
print(f'stage {old} to {n}: {pieces} pieces, {scrolls} scrolls', file=sys.stderr)
