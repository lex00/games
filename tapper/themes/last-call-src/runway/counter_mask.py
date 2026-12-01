"""The bonus round's counter drawn over the trickster as he rises.

    python3 runway/counter_mask.py THEME_DIR

On the board the trickster comes up from behind the bonus round's counter:
his top (bonus_object 6a) rises from y 222 to y 192, and for those 16 frames
the board draws picture 4e at the counter's top (y 224, 32 by 32) over him.
4e's pixels let the counter's tiles show through and hide what is under
them, so nothing of him shows below the counter's top edge. Last Call's 4e
was fitted as his lower half (cell A01's) and came out empty, so his whole
picture was drawn over the counter as he rose.

Every 4e the corpus draws is at y 224 and an x of 10 mod 16 (58, 106, 154,
202, 250, 298), so 4e is drawn as the counter top itself: the room's own
piece pieces/saloon/btop2.png (one 16-pixel cell wide, the counter top's two
rows tall, at 2 art pixels each) laid side by side from art column 20 (game
x 10 of a cell). Drawn over him, it matches the counter it lies on.
Writes art/obj/counter-4e.png.
"""
import os
import sys

from PIL import Image

PHASE = 10  # game x of each 4e within its 16-pixel cell
SCALE = 2


def counter_top(piece, phase=PHASE, size=32):
    """The counter top seen through a size by size game-pixel box whose left edge is at game x = phase mod 16."""
    w, h = piece.size
    out = Image.new('RGBA', (size * SCALE, size * SCALE))
    for x in range(size * SCALE):
        col = (phase * SCALE + x) % w
        out.paste(piece.crop((col, 0, col + 1, h)), (x, 0))
    return out


def main(theme):
    art = os.path.join(theme, 'theme') if os.path.isdir(os.path.join(theme, 'theme')) else theme
    piece = Image.open(os.path.join(art, 'pieces', 'saloon', 'btop2.png')).convert('RGBA')
    assert piece.size == (32, 64), piece.size
    counter_top(piece).save(os.path.join(art, 'art', 'obj', 'counter-4e.png'))


if __name__ == '__main__':
    main(sys.argv[1])
