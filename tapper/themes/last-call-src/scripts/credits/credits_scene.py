"""Writes THEME_DIR/scenes/credits.txt, as approved (trial 3e, 2026-12-08): the bartender drives, the space dancer beside him.

Usage: python3 credits_scene.py THEME_DIR [--old-roll] [--dancer 4.0] [--tail 4] [--roll 'roll ...']
--old-roll writes the roll in the form the published gp reads (no small, back, pad or hold).
"""
import sys
theme = sys.argv[1]
old = "--old-roll" in sys.argv
k = float(sys.argv[sys.argv.index("--dancer") + 1]) if "--dancer" in sys.argv else 4.0
roll = sys.argv[sys.argv.index("--roll") + 1] if "--roll" in sys.argv else "roll 16 496 14 scale=2 small=1 gap=6 back=22,14,64,128 pad=5"
CARX, CARY, CARW, CARH = 6, 214, 500, 281
FOOT = 303                 # the dashboard's top line at the seats
TX, TY = 270, FOOT + 12 - 128      # the bartender's 128 by 128 box, in his canvas of 200
SEAT = 177                 # the middle of the passenger seat
sw, sh = round(32 * k), round(44 * k)
PADL, PADR, PADT = 8, 4, 4   # game pixels of clear canvas around her in her files (credits_dancer.py)
sx, sy = SEAT - sw // 2 - round(PADL * k), FOOT - round((37 + PADT) * k)
sw, sh = sw + round((PADL + PADR) * k), sh + round(PADT * k)
L = ["gp-scene 1",
"# Last Call's ending credits: the bartender drives home at dusk, the space dancer beside him.",
"# Places are game pixels of the 512 by 480 screen. 60 frames are a second.",
"clear 20 12 48",
"before 300",
"still 0 0 512 480 scenes/road.png",
"# The cabin: seats, folded top, the inside of the doors.",
f"still {CARX} {CARY} {CARW} {CARH} scenes/car-back.png",
f"# The space dancer's upper half in the passenger seat, {k} times her size in the game.",
f"cycle {sx} {sy} {sw} {sh} scenes/space-1.png:100 scenes/space-2.png:60",
"# The bartender at the wheel: waves, both hands on the wheel, a glance at her. No can-opening pose.",
f"cycle {TX - 36} {TY} 200 128 scenes/tender-wave.png:110 scenes/tender-drive-1.png:70 scenes/tender-drive-2.png:60",
"# The steering wheel over him, then his hands over the wheel's rim (the same box and timing as",
"# his cycle, so each step's hands are on its own picture), then the rest of the car's front.",
f"still {CARX} {CARY} {CARW} {CARH} scenes/car-wheel.png",
f"cycle {TX - 36} {TY} 200 128 scenes/tender-hands-wave.png:110 scenes/tender-hands-drive-1.png:70 scenes/tender-hands-drive-2.png:60",
"# The bonnet, the low windscreen, over the figures' lower edges and his hands.",
f"still {CARX} {CARY} {CARW} {CARH} scenes/car-front.png",
]
blocks = [
 [("text", "TAPPER")],
 [("small", "PROGRAMMING"), ("text", "STEVE"), ("text", "MEYER")],
 [("small", "GRAPHICS"), ("text", "SCOTT"), ("text", "MORRISON")],
 [("small", "SOUNDS"), ("text", "RICK"), ("text", "HICARO")],
 [("small", "SUPPORT"), ("text", "ELAINE"), ("text", "DITTON")],
 [("text", "MARVIN"), ("text", "GLASS AND"), ("text", "ASSOCIATES")],
 [("text", "BALLY"), ("text", "MIDWAY"), ("text", "1983")],
 [("text", "LAST CALL"), ("small", "A THEME FOR"), ("small", "GAME PRINTER")],
]
TAIL = int(sys.argv[sys.argv.index("--tail") + 1]) if "--tail" in sys.argv else 4   # empty lines after the last block
if old:
    L.append("roll 0 512 16 scale=2 gap=14")
    for i, bl in enumerate(blocks):
        if i:
            L += ["text", "text"]
        for kind, words in bl:
            for part in ([words] if len(words) <= 16 else ["A THEME FOR", "GAME PRINTER"]):
                L.append("text " + part)
else:
    L.append("# The roll: role words small over names, each block on a box of the sky's own dark blue at half,")
    L.append("# a name on two lines so no box is wider than two thirds of the screen. No hold: a hold stops the")
    L.append("# last block at the middle of the screen, over the two faces, so the last credit rolls off the top")
    L.append("# and the empty lines after it leave the car alone on the road for a moment before the end.")
    L.append(roll)
    for i, bl in enumerate(blocks):
        if i:
            L += ["text", "text"]
        for kind, words in bl:
            L.append(f"{kind} {words}")
    L += ["text"] * TAIL
open(f"{theme}/scenes/credits.txt", "w").write("\n".join(L) + "\n")
