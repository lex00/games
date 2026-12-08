"""The saloon bars' front in deep red mahogany, so the bartender's dark brown trousers stand apart from it.

    python3 runway/saloon_bar_mahogany.py THEME_DIR

The bar's front panel and foot were the same dark brown as his trousers (both near 80, 32, 16; the owner,
2026-12-05: 'the saloon bar is nearly identical color to his pants'). A light oak was tried first and thrown
away ('oh my god it looks horrid'): lifting the dark wood flattened its panels. Of the mock-ups after it the
owner took the red ('only the red, E, would be possible'). This recolours the dark wood of the pieces PIECES
names in THEME_DIR/pieces/saloon: the hue goes to a deep red, held to a muted colour, and the shading stays,
1.15 times as light.
A pixel is the dark wood when it is darker than 0.32, its red is under 140 and its hue is red to orange or
it has hardly any colour (the grooves); the top's orange lip and the brass rail are neither, and stay. The
dark pieces as they were are kept in runway/samples/saloon-bar-dark and read from there, so a second run
writes the same pictures. No call is made.

The rule itself is mahogany() of runway/mahogany.py. Since the rooms went to 8 pixels a game pixel the records
that make these pieces (saloon-tiles, saloon-bar-tiles, bonus-counter) run that rule as their own last step,
at whatever scale they build at, so this script is only needed to put the pieces of scale 2 back: the dark
pieces it reads are 32 pixels a cell, and it writes them at that size whatever the theme's scale.
"""
import os
import sys

from PIL import Image

from mahogany import mahogany

# The front panel and the foot (t01b, t01a), the same two at a bar's last cell (t018, t019), and the bonus
# round's counter: its tall front and the slanted sides' wood.
PIECES = ('t01b.png', 't01a.png', 't018.png', 't019.png', 'bfront.png',
          'br186.png', 'br189.png', 'br18a.png', 'br18b.png', 'br18c.png', 'brr23_31.png')


def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'samples', 'saloon-bar-dark')
    d = os.path.join(sys.argv[1], 'pieces', 'saloon')
    for name in PIECES:
        im, n = mahogany(Image.open(os.path.join(src, name)))
        im.save(os.path.join(d, name))
        print(f'{name}: {n} pixels to mahogany')


if __name__ == '__main__':
    main()
