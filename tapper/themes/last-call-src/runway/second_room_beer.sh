#!/bin/sh
# The beer of the second room's guests while they drink: runway/new_guest_beer.py once for each drinking
# picture the theme has of them (nine: bodies b1, b9, c1 and c9 in the colour banks that have a picture).
#
#     sh runway/second_room_beer.sh COPY
#
# Run from the theme's source folder (last-call-src). COPY is the page's copy of the theme, the folder
# holding theme/. It makes no paid call and can be run again: the pictures, wrappers and records are
# written over and art.txt's lines are put in once. Then copy COPY/theme/art/drink/beer-*.png and
# COPY/theme/art.txt into ../last-call/theme and run scripts/mug_check.py.
#
# Not here: b1, c1 and c9 in bank 0 (cells GC01, GB01, GA01). The theme has no drinking picture of those
# three, so there is nothing to cut their beer round; they come after their poses are made and approved.
set -e
COPY=${1:?usage: sh runway/second_room_beer.sh COPY}
g() { python3 runway/new_guest_beer.py "$COPY" "$@"; }
g batter-bank1 sprite-customer-b1@1 DQ01 "the second room's ball player with a bat, bank 1"
g batter-bank3 sprite-customer-b1@3 I01 "the second room's ball player with a bat, bank 3"
g helmet-bank0 sprite-customer-b9@0 DN01 "the second room's helmeted player, bank 0"
g helmet-bank1 sprite-customer-b9@1 DO01 "the second room's helmeted player, bank 1"
g helmet-bank3 sprite-customer-b9@3 G01 "the second room's helmeted player, bank 3"
g thinplayer-bank1 sprite-customer-c1@1 DP01 "the second room's tall thin player, bank 1"
g thinplayer-bank3 sprite-customer-c1@3 H01 "the second room's tall thin player, bank 3"
g racket-bank1 sprite-customer-c9@1 DM01 "the second room's woman with a racket, bank 1" --her
g racket-bank3 sprite-customer-c9@3 F01 "the second room's woman with a racket, bank 3" --her
