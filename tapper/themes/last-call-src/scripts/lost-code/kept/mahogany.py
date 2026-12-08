"""The rule that turns the saloon bars' dark wood to deep red mahogany, one pixel at a time.

runway/saloon_bar_mahogany.py first held this rule (the owner's pick of 2026-12-05, see its first lines) and
ran it once over eleven finished pieces of pieces/saloon. The scripts that make those pieces now run it
themselves as their last step (build.py for t01a, scripts/lost-code/saloon-bar-tiles.py and bonus-counter.py
for the rest), so a piece comes out red at any scale and no second script has to follow a build.

A pixel is the dark wood when it is darker than 0.32, its red is under 140 and its hue is red to orange or it
has hardly any colour (the grooves). Its hue goes to a deep red held to a muted colour and its shading stays,
1.15 times as light. The top's orange lip and the brass rail are neither, and stay. The rule looks at one
pixel's colour and nothing round it, so it does not depend on the picture's size.

This file is runway/mahogany.py; scripts/runway-step/kept and scripts/lost-code/kept hold byte copies.
"""
import colorsys


def mahogany(im):
    """A copy of the RGBA picture im with its dark wood red. Returns the copy and how many pixels changed."""
    im = im.convert('RGBA')
    px = im.load()
    seen = {}
    n = 0
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            to = seen.get(c)
            if to is None:
                r, g, b, a = c
                h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                if a and (h < 0.09 or s < 0.25) and l < 0.32 and r < 140:
                    r2, g2, b2 = colorsys.hls_to_rgb(0.99, l * 1.15, min(0.55, max(s, 0.4)))
                    to = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
                else:
                    to = c
                seen[c] = to
            if to != c:
                px[x, y] = to
                n += 1
    return im, n
