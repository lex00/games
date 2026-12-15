"""His legs in the kick at a level's end, as one picture on one sprite.

    python3 runway/kick_legs.py THEME_DIR

The owner, 2026-12-14: 'During celebration after kicking glass his body separates', and of the way to mend it:
'look how we handle this on other parts of the game, we draw the whole thing on one spreite'.

For the kick the board draws his torso sprite-player-43 (pose R16, fitted over his standing legs, bartender part
0f) on his walking legs, bartender parts 45 and 46 (pose R03), which stand 4 game pixels further over than the
standing legs do. The walking legs are also drawn 4 rows below the board's, so that his feet reach the floor
when he runs (art.txt, 'The running figure'). In the kick his halves so stood 4 pixels apart sideways and a
4-row slit showed the bar through his waist.

Both legs are laid here in one picture, 4 pixels toward his torso and at the board's own rows, and hung on
part 46; part 45 draws nothing. A picture's offset is not turned with a flipped sprite, and he kicks facing
either way, so the picture is as wide to the left of part 46's box as to the right (40 game pixels each side)
and turns about the box's middle.

The two rules hold while the figure shows his kick torso, or the kicked mug or its shards (bonus objects 17
and 10 to 13): as the mug falls past his legs gp takes the legs for part of the mug's figure, and a rule that
named the torso alone let go for those frames. Those bonus objects are drawn only in this kick.

Run again it writes the same picture and leaves art.txt as it is. No picture of the game is read.
"""
import os
import sys

from PIL import Image

S = int(os.environ.get('THEME_SCALE', '8'))
SIDE = 40                    # game pixels of canvas each side of part 46's box
TOWARD = 4                   # game pixels the legs move toward his torso
NAME = 'art/sprite-bartender_part-46-kick.png'
WITH = ('#+ with sprite-player-43 sprite-bonus_object-17 sprite-bonus_object-10 sprite-bonus_object-11 '
        'sprite-bonus_object-12 sprite-bonus_object-13 pic ')
BEGIN, END = '# --- kick legs (runway/kick_legs.py)', '# --- end kick legs'
LINES = [
    BEGIN,
    '# His legs in the kick at a level\'s end: both on part 46, 4 pixels toward his torso and at the board\'s rows;',
    '# part 45 draws nothing. runway/kick_legs.py says why.',
    WITH + f'sprite-bartender_part-46 {NAME} {32 + 2 * SIDE} 33 {-SIDE} -1',
    WITH + 'sprite-bartender_part-45 art/obj/blank.png 32 32 0 0',
    END,
]


def main():
    theme = sys.argv[1]
    back = Image.open(os.path.join(theme, 'art/sprite-bartender_part-45.png')).convert('RGBA')   # 32 by 33
    front = Image.open(os.path.join(theme, 'art/sprite-bartender_part-46.png')).convert('RGBA')  # 32 by 32
    assert back.size == (32 * S, 33 * S) and front.size == (32 * S, 32 * S), (back.size, front.size)
    c = Image.new('RGBA', ((32 + 2 * SIDE) * S, 33 * S))
    c.alpha_composite(back, ((SIDE - 32 - TOWARD) * S, 0))
    c.alpha_composite(front, ((SIDE - TOWARD) * S, S))
    c.save(os.path.join(theme, NAME))
    p = os.path.join(theme, 'art.txt')
    text = open(p).read()
    if BEGIN in text:
        i, j = text.index(BEGIN), text.index(END) + len(END)
        new = text[:i] + '\n'.join(LINES) + text[j:]
    else:
        new = text.rstrip('\n') + '\n' + '\n'.join(LINES) + '\n'
    if new != text:
        open(p, 'w').write(new)
    print(NAME, c.size, 'art.txt', 'changed' if new != text else 'as it was')


if __name__ == '__main__':
    main()
