"""space-glow: the space bars' light at five brightnesses in blue and in white, pieces/space/glow_blue0.png to
glow_blue4.png and glow_white0.png to glow_white4.png.

Recovered from session 76824d30, 2026-11-26T03:45:01Z: a Write of the scratchpad script space_lights.py, run
at 03:45:17Z on a copy of the theme. Of that script, LEVELS, shade() and the loop of main() that saves the ten
pictures are here as written.

Changed from the session's text: the ten pictures are written to OUT (the script wrote
THEME_DIR/theme/pieces/space); the rest of main() is left out: it rewrote the bars' rule in art.txt and removed
the neon pieces. Its two inputs, neon_blue.png and neon_ice.png, are no longer in the theme (commit 6403692
took them out with this change). The kept script runway/neon.py made them from pieces/space/bar.png, so neon()
below is that script's loop for those two colours, copied from it (its main(), the lines from `bar =` to
`out.save`), reading bar.png from IN and writing the two neon pictures to OUT, where main() then reads them.
Checked: neon() on today's bar.png gives the two pictures of the commit before 6403692, byte for byte decoded.

Takes the theme's scale (THEME_SCALE, 2 when it is not set): the cell and its rows are those of scale 2 times
the scale over 2, the light's strength is counted at each row's own height, and the dashed white line is as
thick and its dashes as long on screen. bar.png may be at another scale than the one asked for (the theme's
own): it is measured by its width (1024 at scale 2) and the cell cut from it is brought to the scale asked
for, with no smoothing when it is made larger.
"""
import os

from PIL import Image
from sdraw import K, S
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'

LEVELS = [0.42, 0.62, 0.82, 1.02, 1.28]


def shade(im, k, white=0.0):
    out = Image.new("RGBA", im.size)
    px, op = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if white:
                m = (r + g + b) / 3
                # Towards a cool white: the colour mostly taken out, a little blue left.
                r, g, b = (m + (c - m) * (1 - white) for c in (r, g, b))
                r, g, b = r * 1.08, g * 1.1, b * 1.14
            op[x, y] = tuple(min(255, round(c * k)) for c in (r, g, b)) + (a,)
    return out


COLOURS = {'blue': (70, 130, 255), 'ice': (210, 240, 255)}


def neon():
    bar = Image.open(f'{IN}bar.png').convert('RGB')
    kb = bar.width // 1024
    cell = bar.crop((64 * kb, 224 * kb, 96 * kb, 256 * kb))
    if kb != K:
        cell = cell.resize((S(32), S(32)), Image.NEAREST if K > kb else Image.BOX)
    for name, (R, G, B) in COLOURS.items():
        out = Image.new('RGBA', (S(32), S(32)), (0, 0, 0, 0))
        o = out.load()
        for y in range(S(32)):
            t = 1.0 - abs(y - 15) / 22.0 if K == 1 else 1.0 - abs((y + 0.5) / K - 0.5 - 15) / 22.0   # strongest across the slab's middle
            for x in range(S(32)):
                r, g, b = cell.getpixel((x, y))
                lum = (r + g + b) / 3 / 255.0
                k = 0.55 + 0.45 * t
                o[x, y] = (int(r * (1 - k) + R * k * (0.6 + 0.4 * lum)), int(g * (1 - k) + G * k * (0.6 + 0.4 * lum)), int(b * (1 - k) + B * k * (0.6 + 0.4 * lum)), 255)
        for x in range(S(32)):
            for y in range(S(15), S(16)):
                o[x, y] = (255, 255, 255, 255) if x // K % 8 < 5 else o[x, y]
        out.save(f'{OUT}neon_{name}.png')


def main():
    space = OUT
    blue = Image.open(os.path.join(OUT, "neon_blue.png")).convert("RGBA")
    ice = Image.open(os.path.join(OUT, "neon_ice.png")).convert("RGBA")
    for n, k in enumerate(LEVELS):
        shade(blue, k).save(os.path.join(space, f"glow_blue{n}.png"))
        shade(ice, k * 1.12, white=0.7).save(os.path.join(space, f"glow_white{n}.png"))


neon()
main()
