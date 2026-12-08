"""Open the tunnel's port: black everywhere inside the hazard line that outlines the opening.

    python3 runway/port.py THEME_DIR [PREVIEW_PNG]

The opening is the tall shape at the tunnel's end whose outer edge is the hazard-striped
line: it runs down from the top tip, and a second hazard-striped edge closes the shape
below. Row by row, the port is everything from just inside the first hazard edge across
to the opening's other side: the thin upright at the right above the bracket, the piece's
own edge at the bracket's height (where the bar comes out), and the second hazard edge
below it. All of that becomes black; the hazard line itself stays as the port's rim.
Works from the piece kept aside before any port was made (bay-solid.png).

Takes the theme's scale (THEME_SCALE, 2 when it is not set). Every number below is in the pixels of scale 2 and
is multiplied by the scale over 2; the hazard line is found on the larger piece's own pixels, so the port's
edges step by one pixel of it. A pixel of scale 2 is a square K by K: a place counted from the last pixel of a
run (edge + 3) is counted from that square's first pixel. Over scale 2 the piece's width is held to WIDTH times
K, the width the room rules place it at, whichever pixel the hazard line's top is found on.
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdraw import K, S  # noqa: E402

SRC = os.path.expanduser('~/.gameprinter/work/themes/last-call-floor/bay-solid.png')
BLACK = (8, 6, 12, 255)
WIDTH = 540                 # the finished piece's width at scale 2 (the stage_piece line's)


def hazard(p):
    r, g, b, a = p
    return a and r > 170 and g > 115 and b < 110 and r - b > 90


def runs(px, y, w):
    out, x = [], S(150)
    while x < w:
        if hazard(px[x, y]):
            a = x
            while x < w and (hazard(px[x, y]) or any(x + j < w and hazard(px[x + j, y]) for j in range(1, S(2) + 1))):
                x += 1
            out.append((a, x - 1))
        else:
            x += 1
    return out


def main():
    theme = sys.argv[1]
    im = Image.open(SRC).convert('RGBA')
    px = im.load()
    w, h = im.size
    rows = {y: runs(px, y, w) for y in range(h)}
    first = {y: r[0] for y, r in rows.items() if r}
    ys = sorted(first)
    top, foot = ys[0], ys[-1]
    # carry the first hazard edge through rows where its black stripe hides the yellow
    last = None
    edge = {}
    for y in range(top, foot + 1):
        # (a row whose first stripe is black shows the opening's other striped edge first: not a jump to follow)
        if y in first and (last is None or abs(first[y][1] - last[1]) <= S(4)):
            last = first[y]
        edge[y] = last
    if K > 1:
        # On the larger piece the yellow's last pixel wanders from row to row (a black stripe starts slanted, and
        # scale 2 averages that away), and the port's two sides would be torn by it. The line is the outer side
        # of what was found: dips shorter than a stripe are filled (the most over 5 rows of scale 2 each way,
        # then the least over the same), then each row takes the middle value of its near rows.
        ys_, v = list(range(top, foot + 1)), [edge[y][1] for y in range(top, foot + 1)]
        r = S(5)
        v = [max(v[max(0, i - r):i + r + 1]) for i in range(len(v))]
        v = [min(v[max(0, i - r):i + r + 1]) for i in range(len(v))]
        v = [sorted(v[max(0, i - K):i + K + 1])[len(v[max(0, i - K):i + K + 1]) // 2] for i in range(len(v))]
        edge = {y: (edge[y][0], x) for y, x in zip(ys_, v)}
    # The port's other side is one clean line: from the top tip out to the piece's edge at the bar's height
    # (rows 96 to 168, where the bar comes out), then back in to the foot of the hazard line. Everything the picture
    # had right of the hazard line (a bracket, a rod, a second striped edge) is taken away first.
    # The far edge runs parallel to the near one all the way down: the same line, DEEP stage pixels further out, so
    # the opening is one band of even width with the hazard line's own bend in it. The piece is widened to hold it.
    # The opening ends just under the bar that comes out of it (the bar's foot is 160 down the piece); below that the
    # tunnel's end is closed, only the hazard line running on down.
    WIDE0, WIDE1 = S(96), S(162) + K - 1
    PORT_FOOT = foot          # the owner, 2026-11-24: ending it under the bar left its foot out of line with the tunnel's; full height again
    DEEP = S(46)
    PERIOD, FIRST, MORE = S(46), S(8), 5
    grown = Image.new('RGBA', (edge[top][1] + DEEP + 10 if K == 1 else S(WIDTH) - PERIOD * MORE, h), (0, 0, 0, 0))
    grown.paste(im, (0, 0))
    im = grown
    px = im.load()
    w = im.width
    def far(y):
        e = edge[y][1] if y in edge else (edge[top][1] if y < top else edge[foot][1])
        return e + S(3) + DEEP
    def near(y):
        e = edge[y][1] if y in edge else (edge[top][1] if y < top else edge[foot][1])
        return e + S(3) - (K - 1)
    n = 0
    for y in range(h):
        a = near(y)
        for x in range(a, w):
            px[x, y] = (0, 0, 0, 0)
        if top + K <= y <= PORT_FOOT - K:
            for x in range(a, int(far(y)) + 1):
                px[x, y] = BLACK
                n += 1
    # The opening's other two sides carry the same hazard stripes as the two the picture has, so all four of its
    # sides are striped: a band 6 wide along the far line above the bar and below it, yellow and black by turns.
    YEL, YLO, BLK, RIM = (236, 170, 40, 255), (176, 116, 22, 255), (20, 18, 22, 255), (60, 62, 66, 255)
    # its top and its foot are closed by the same stripes, level
    for cap in (range(top + K, top + S(7)), range(PORT_FOOT - S(7) + 1, PORT_FOOT - K + 1)):
        for y in cap:
            a = near(y)
            for x in range(a, int(far(y)) + 1):
                col = YEL if ((x - a) // S(7)) % 2 == 0 else BLK
                px[x, y] = RIM if y - cap[0] < K or cap[-1] - y < K else col
    for y in range(top + K, PORT_FOOT - K + 1):
        if WIDE0 <= y <= WIDE1:
            continue
        fx = int(far(y))
        col = YEL if (y // S(7)) % 2 == 0 else BLK
        for kk in range(S(7)):
            x, k = fx - kk, kk // K
            if x > near(y) and 0 <= x < w:
                px[x, y] = RIM if k in (0, 6) else (YLO if col == YEL and k == 5 else col)
    # The tunnel goes on off the screen: more of its ribs are added on its outer side (the same rib and wall, a rib's
    # spacing apart), so a bay that reaches further across the screen than this one is covered to the screen's edge.
    cell = im.crop((FIRST, 0, FIRST + PERIOD, h))
    wide = Image.new('RGBA', (w + PERIOD * MORE, h), (0, 0, 0, 0))
    wide.paste(im, (PERIOD * MORE, 0))
    for i in range(MORE):
        wide.paste(cell, (FIRST + PERIOD * i, 0))
    wide.paste(im.crop((0, 0, FIRST, h)), (0, 0))
    im = wide
    w = im.width
    print('piece now', im.size, 'added on the outer side:', PERIOD * MORE, 'stage pixels')
    im.save(f'{theme}/pieces/space/bay.png')
    print('port made black:', n, 'pixels, rows', top, 'to', foot, '; first edge at top', edge[top], 'at foot', edge[foot])
    if len(sys.argv) > 2:
        im.resize((w * 3, h * 3), Image.NEAREST).save(sys.argv[2])


if __name__ == '__main__':
    main()
