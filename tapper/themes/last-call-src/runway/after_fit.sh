#!/bin/sh
# Every repair Last Call's fitted pictures need after `gp theme fit` (or the pose editor) has fitted them, in
# order, so the repairs can be made again at any time and at any scale (the owner, 2026-12-06: "on the repairs,
# as long as it is repeatable, and we should try to solve with prompt where we can"). Run it after any fit of
# the cells named here; a second run changes nothing.
#
#   sh runway/after_fit.sh COPY_ROOT RUN
#
# COPY_ROOT is the page's copy of the theme (the folder holding theme/), RUN the theme's pose run folder.
# Each step is here because the fit's magenta key clears skin of the background's colour (gameprinter issue
# 219) or because a pose came from the image model in another colour than the character's. When issue 219 is
# fixed the fills go; when a pose is remade in the right colour its match goes.
set -e
ROOT="$1"; RUN="$2"; HERE="$(dirname "$0")"

# The space dancer, whole figures: holes in the face, chest and tail.
python3 "$HERE/fill_figure_from_pose.py" "$ROOT" "$RUN" GD10 GD11
# The stalk-eyed guest after his drink and on his second step: most of his skin cleared.
python3 "$HERE/fill_figure_from_pose.py" "$ROOT" "$RUN" --apart=80 AJ05 AJ02
# The stalk-eyed guest's two poses that came lighter or brighter than his others.
python3 "$HERE/match_skin.py" "$ROOT" 255 335 \
    sprite-customer-d4@3 sprite-customer-d6@3 sprite-customer-d7@3 sprite-customer-d8@3 sprite-customer-dc@3 \
    -- sprite-customer-d5@3 sprite-customer-d9@3
# Last: every other colour bank's pictures, recoloured from the repaired ones.
python3 "$HERE/other_banks.py" "$ROOT" "$RUN"
