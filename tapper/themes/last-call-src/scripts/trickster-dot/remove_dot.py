"""Take the blue dot off the trickster's arm in his head-and-shoulders picture (pose A01).

    python3 scripts/trickster-dot/remove_dot.py THEME [--check]
    (THEME is the theme folder, ../last-call/theme from the source folder)

The original sprite has one blue pixel at the right end of his dark body, and the image model draws it as
a blue dot on his sleeve. In the thumb-up frame a hand follows it and it reads as a cuff stud; in this frame
no hand shows and it floats on the arm (the owner, 2026-12-09: "a weird blue dot on his arm", and "remove
the dot from A01"). The script finds the small blue patches in the lower half of
art/sprite-bonus_object-6a.png (the hat band, in the upper half, is left alone) and paints each with the
dark colour around it. It changes nothing when no such patch is there, so it can be run again after any
new fit of A01. --check writes nothing and exits 1 when a patch is found.
"""
import sys
from collections import deque
from PIL import Image

theme = sys.argv[1]; check = '--check' in sys.argv
path = f'{theme}/art/sprite-bonus_object-6a.png'
im = Image.open(path).convert('RGBA'); w, h = im.size; px = im.load()
blue = lambda p: p[3] > 0 and p[2] > 90 and p[2] > p[0] + 40 and p[2] > p[1] + 15
seen = set(); found = 0
for y in range(h // 2, h):
    for x in range(w):
        if (x, y) in seen or not blue(px[x, y]): continue
        comp = []; q = deque([(x, y)]); seen.add((x, y))
        while q:
            cx, cy = q.popleft(); comp.append((cx, cy))
            for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
                if 0 <= nx < w and h // 2 <= ny < h and (nx, ny) not in seen and blue(px[nx, ny]):
                    seen.add((nx, ny)); q.append((nx, ny))
        if len(comp) > 400: continue  # a large blue area is no dot
        found += 1
        xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
        box = (max(0, min(xs) - 4), max(0, min(ys) - 4), min(w, max(xs) + 5), min(h, max(ys) + 5))
        ring = [px[i, j] for j in range(box[1], box[3]) for i in range(box[0], box[2])
                if px[i, j][3] == 255 and not blue(px[i, j])]
        ring.sort(key=lambda p: p[0] + p[1] + p[2]); fill = ring[len(ring) // 2] if ring else (20, 20, 28, 255)
        grown = set(comp)
        for cx, cy in comp:  # the dot's soft rim too
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0 and px[nx, ny][2] > px[nx, ny][0] + 12:
                        grown.add((nx, ny))
        if not check:
            for cx, cy in grown: px[cx, cy] = fill[:3] + (px[cx, cy][3],)
print(f'{found} blue patch(es) in the lower half of {path}' + ('' if check or not found else ', painted over'))
if check: sys.exit(1 if found else 0)
if found: im.save(path)
