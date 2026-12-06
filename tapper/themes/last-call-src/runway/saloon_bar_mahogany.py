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
"""
import colorsys
import os
import sys

from PIL import Image

# The front panel and the foot (t01b, t01a), the same two at a bar's last cell (t018, t019), and the bonus
# round's counter: its tall front and the slanted sides' wood.
PIECES = ('t01b.png', 't01a.png', 't018.png', 't019.png', 'bfront.png',
          'br186.png', 'br189.png', 'br18a.png', 'br18b.png', 'br18c.png', 'brr23_31.png')


def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'samples', 'saloon-bar-dark')
    d = os.path.join(sys.argv[1], 'pieces', 'saloon')
    for name in PIECES:
        im = Image.open(os.path.join(src, name)).convert('RGBA')
        px = im.load()
        n = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                if a and (h < 0.09 or s < 0.25) and l < 0.32 and r < 140:
                    r2, g2, b2 = colorsys.hls_to_rgb(0.99, l * 1.15, min(0.55, max(s, 0.4)))
                    px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
                    n += 1
        im.save(os.path.join(d, name))
        print(f'{name}: {n} pixels to mahogany')


if __name__ == '__main__':
    main()
