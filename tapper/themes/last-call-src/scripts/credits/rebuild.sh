#!/bin/sh
# Makes the ending credits scene's files again, from this source folder alone, with no paid call.
#
# Usage: sh scripts/credits/rebuild.sh OUT [THEME]
#
# Writes OUT/scenes/: credits.txt and the twelve pictures it draws. THEME is the theme folder whose
# fitted pictures of the space dancer (art/sprite-dancer-fc..ff-bank3.png) give her place; it is
# ../last-call/theme without it. To prove the theme, give a scratch OUT and compare OUT/scenes with
# the theme's scenes/ byte for byte; with OUT the theme itself it writes over the scene in place.
# Python 3 with PIL and numpy. README.md, "The ending credits", says what each step makes.
set -e
SRC=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$1
THEME=${2:-$SRC/../last-call/theme}
[ -n "$OUT" ] || { echo "usage: sh scripts/credits/rebuild.sh OUT [THEME]"; exit 2; }
D=$SRC/scripts/credits
mkdir -p "$OUT/scenes"
# the road (paid picture credits-road) and the car (paid picture credits-car), as they came back
python3 "$D/credits_backdrop.py" "$SRC/elements/kept/7512f8d29cb0274fc8f31c1828dd09d797d68e525c50f3da3ecf631ac54ba420.png" "$OUT"
python3 "$D/credits_car.py" "$SRC/elements/kept/71f04511acc822820cd9e11cfafabf7adbbda2e328fac5731fb3cf4a5f8f0856.png" "$OUT"
# the bartender's three steps in his bald look of 2026-12-09 (paid pictures credits-wave-bald, -drive-1-bald,
# -drive-2-bald; refs/credits-wave.png, -drive-1.png, -drive-2.png are the old look's, sent for his pose only),
# then his hands alone
python3 "$D/credits_figures.py" "$SRC/refs/credits-wave-bald.png" "$OUT" "$SRC/refs/credits-drive-1-bald.png" "$SRC/refs/credits-drive-2-bald.png"
python3 "$D/credits_hands.py" "$OUT"
# the dancer: GD11's approved candidate and the paid picture credits-dancer-1
CREDITS_PLACE="$THEME/art" python3 "$D/credits_dancer.py" "$SRC/pose-run/kept" "$OUT" "$SRC/refs/credits-dancer-1.png"
# her seated picture's antennae, which that paid picture's top edge cut off, from the later paid picture
# credits-dancer-1b (the same step on it, in a temporary folder, then each antenna moved onto her stalks)
WHOLE=$(mktemp -d)
mkdir -p "$WHOLE/scenes"
CREDITS_PLACE="$THEME/art" python3 "$D/credits_dancer.py" "$SRC/pose-run/kept" "$WHOLE" "$SRC/refs/credits-dancer-1b.png"
python3 "$D/credits_antennae.py" "$OUT/scenes/space-1.png" "$WHOLE/scenes/space-1.png" "$OUT/scenes/space-1.png"
python3 "$D/credits_scene.py" "$OUT"
