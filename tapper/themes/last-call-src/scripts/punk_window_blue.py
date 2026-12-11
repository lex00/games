#!/usr/bin/env python3
"""The punk bar's first screen (screen_7121, level 6 and 8) without the two blue pixels right of the window's top.

The owner, 2026-12-11: "the window in the punk bar has some blue pixels sticking out on the upper right".

The board itself draws them: on screen_7121 the cell at column 4, row 2 (board pixels 64 to 79 across, 32 to 47
down) holds tile 0x273, a corner of the loudspeaker box the right wall has, and two of its pixels are the light blue
0x2492ff (board pixels 64 to 67 across, row 46 to 47 down, as two game pixels). screen_78a1 has plain wall (0x200)
there. The room puts tile 0x273 in class `pra`, whose masks paint each of the board's colours with a piece of its own,
and 0x2492ff with the flat swatch pw2492ff, so the blue came through as two bright squares beside the poster frame.

The fix: that one cell is wall steel, laid over it after the `pra` masks (a class of the cell by its tile and place,
filled with the same steel piece the wall has, so the stripes run on). Idempotent: run it again and nothing changes.

    python3 punk_window_blue.py THEME_DIR      (the theme's folder, holding theme/art.txt)
"""
import sys
from pathlib import Path

ART = Path(sys.argv[1]) / "theme" / "art.txt" if len(sys.argv) > 1 else None
if ART is None or not ART.exists():
    sys.exit("usage: punk_window_blue.py THEME_DIR (holding theme/art.txt)")

ROOM = "#+ room screen_7121 sets=tapper,tapperg,tappera"
AFTER = "# The bars: glossy red plastic."
LINES = [
    "# The board draws a corner of the loudspeaker box (tile 0x273) in this one cell right of the window's top, two of",
    "# its pixels the light blue the room paints flat: wall steel over it (scripts/punk_window_blue.py, owner 2026-12-11).",
    "#+ room_cells pstray tile=0x273 col=4 row=2",
    "#+ room_fill pstray steel",
]

text = ART.read_text()
lines = text.split("\n")
if LINES[2] in lines:
    print("already there:", ART)
    sys.exit(0)
start = lines.index(ROOM)
end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("#+ room screen"))
at = next(i for i in range(start, end) if lines[i].startswith(AFTER))
lines[at:at] = LINES
ART.write_text("\n".join(lines))
print("wrote", ART, "at line", at + 1)
