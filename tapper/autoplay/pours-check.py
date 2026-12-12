#!/usr/bin/env python3
"""Counts a play's pours at a bar with no guest to serve.

    gp-autoplay-tapper --rom ROM --out x --trace PLAY.input FROM TO | python3 pours-check.py

Reads the auto-player's `--trace` lines. A full pour is the tap held for 7
frames or more in play. It has no guest to serve when, on the frame the
hold starts, his bar has no more guests standing than full mugs sliding out:
the mug is thrown at a guest who has not come in yet (the owner, 2026-12-11:
"it throws beers at customers who have yet to render onscreen like he is
psychic"). Prints the count and the frames; exits 1 when there is one.
"""
import ast
import re
import sys

SEEN = re.compile(r"bSome\(\((\d), \d+\)\) c(\[\[.*?\]\]) d(\[\[.*?\]\]) m(\[\[.*?\]\])")


def pours(lines):
    """Each hold of the tap in play as [first frame, frames held, no guest to serve]."""
    runs, cur = [], None
    for line in lines:
        frame, controls, _ = line.split(" ", 2)
        if controls[0] == "1" and " Play " in line:
            if cur is None:
                m = SEEN.search(line)
                if m:
                    bar = int(m[1])
                    guests = ast.literal_eval(m[2])
                    mugs = re.findall(r"\[([^\[\]]*)\]", m[4][1:-1])
                    cur = [int(frame), 1, len(guests[bar]) <= mugs[bar].count("(")]
            else:
                cur[1] += 1
        else:
            if cur:
                runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    return runs


if __name__ == "__main__":
    lines = sys.stdin.readlines()
    if not lines:
        sys.exit("pours-check: no trace lines on stdin (did the auto-player run? it needs GP_GAMES_DIR)")
    full = [r for r in pours(lines) if r[1] >= 7]
    bad = [r[0] for r in full if r[2]]
    print(f"full pours {len(full)}, with no guest to serve {len(bad)}", bad[:25])
    sys.exit(1 if bad else 0)
