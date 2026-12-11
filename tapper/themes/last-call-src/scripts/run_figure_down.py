#!/usr/bin/env python3
"""The bartender's running figure is drawn 4 board rows lower, so his running feet land on the floor.

The owner, 2026-12-11, of the saloon and the sports bar's feet sheets: "saloon standing is good, saloon running he is
floating; sports bar both look good".

How he runs: the board draws him as three sprites, his upper body (sprite-player-44) and his legs as two sprites side
by side (sprite-bartender_part-45 and 46, 47 and 48, 49 and 4a, 4b and 4c), three frames each, the figure 0, 2, 4
and 2 rows above his standing row in turn (tapper.lp01.001 frames 520 to 560). The theme's legs pictures put his
soles, on the two steps whose foot is down (45 and 46, 47 and 48), 4 and 5 board rows above his standing soles; on the
other two steps both feet are off the ground, as in the original. The saloon's bar front ends 2 rows above his
standing soles (and the punk bar's since d537ff75), so his running shoes hung 2 or 3 rows in front of its bottom
strip: floating. The sports bar's ends 4 to 6 rows above, and there he reads as running on the turf.

The fix: every picture of the running figure is drawn 4 board rows lower (each `pic` line's DY, and the three
`#+ with` lines that give the upper body's picture beside each pair of legs), so it moves as one. His soles on the two
steps whose foot is down are then at his standing row and 1 row above it: the run ends where the standing pose
(sprite-player-34 and 35 over bartender_part-36 and 37, mid-bar; 0f at a tap) stands, with no jump down or up.
Nothing else is drawn differently: his standing poses, the rooms, and the space bar's hover craft, which the page
places by the board's body (`under player`, gp_present::art::Art::under_draws: the sprite's place and the board's
picture size, not the theme's DY), so on the space screens his running feet come 4 rows down onto its deck.

Sets each DY to the value it had plus 4, so running it again changes nothing.

    python3 run_figure_down.py THEME_DIR      (the theme's folder, holding theme/art.txt)
"""
import re
import sys
from pathlib import Path

if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "theme/art.txt").exists():
    sys.exit("usage: run_figure_down.py THEME_DIR (holding theme/art.txt)")
ART = Path(sys.argv[1]) / "theme/art.txt"
DOWN = 4
# Each running picture's DY before this script (the pictures as fitted on 2026-12-09).
BEFORE = {
    "pic sprite-bartender_part-45 art/sprite-bartender_part-45.png 32 33 0": -1,
    "pic sprite-bartender_part-46 art/sprite-bartender_part-46.png 32 32 0": 0,
    "pic sprite-player-44 art/sprite-player-44.png 32 32 0": 0,
    "pic sprite-bartender_part-47 art/sprite-bartender_part-47.png 32 33 0": -1,
    "pic sprite-bartender_part-48 art/sprite-bartender_part-48.png 32 32 0": 0,
    "pic sprite-bartender_part-49 art/sprite-bartender_part-49.png 32 36 0": -4,
    "pic sprite-bartender_part-4a art/sprite-bartender_part-4a.png 32 32 0": 0,
    "pic sprite-bartender_part-4b art/sprite-bartender_part-4b.png 32 33 0": -1,
    "pic sprite-bartender_part-4c art/sprite-bartender_part-4c.png 32 32 0": 0,
    "#+ with sprite-bartender_part-47 sprite-bartender_part-48 pic sprite-player-44 art/sprite-player-44-with-bartender_part-47.png 32 32 0": 0,
    "#+ with sprite-bartender_part-49 sprite-bartender_part-4a pic sprite-player-44 art/sprite-player-44-with-bartender_part-49.png 32 32 0": 0,
    "#+ with sprite-bartender_part-4b sprite-bartender_part-4c pic sprite-player-44 art/sprite-player-44-with-bartender_part-4b.png 32 32 0": 0,
}
NOTE = ("# The running figure (sprite-player-44 and the legs 45 to 4c, and the three `#+ with` lines of 44 below) is drawn "
        "4 rows below the board's, so his feet land on the floor under the bar front (scripts/run_figure_down.py, owner 2026-12-11).")

lines = ART.read_text().split("\n")
seen, changed = set(), 0
for i, line in enumerate(lines):
    m = re.match(r"^(.*) (-?\d+)$", line)
    if not m or m.group(1) not in BEFORE:
        continue
    head, dy = m.group(1), int(m.group(2))
    if head in seen:
        sys.exit("twice in art.txt: " + head)
    seen.add(head)
    want = BEFORE[head] + DOWN
    if dy not in (BEFORE[head], want):
        sys.exit("unexpected DY %d (expected %d or %d): %s" % (dy, BEFORE[head], want, line))
    if dy != want:
        lines[i] = "%s %d" % (head, want)
        changed += 1
missing = set(BEFORE) - seen
if missing:
    sys.exit("not in art.txt: " + "; ".join(sorted(missing)))
if NOTE not in lines:
    at = next(i for i, l in enumerate(lines) if l.startswith("pic sprite-bartender_part-45 "))
    lines[at:at] = [NOTE]
    changed += 1
ART.write_text("\n".join(lines))
print("changed %d lines of %s" % (changed, ART) if changed else "already done: %s" % ART)
