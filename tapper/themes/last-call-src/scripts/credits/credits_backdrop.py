"""The credits scene's backdrop from the road picture (elements/kept, credits-road).

Usage: python3 credits_backdrop.py ROAD.png THEME_DIR [--skyline]

Writes THEME_DIR/scenes/road.png, the picture's top 15/16 (the screen is 512 by 480
and the picture square) at 4 pixels a game pixel, and with --skyline THEME_DIR/scenes/skyline.png (the scene does not use it),
the rows of the far skyline (game rows 262 to 304) followed by their mirror image,
1024 game pixels long, so the strip repeats with no seam when the scene slides it.
"""
import sys
from PIL import Image, ImageOps

road, theme = sys.argv[1], sys.argv[2]
P = 4                      # pixels a game pixel
TOP, BOTTOM = 262, 305     # the skyline's rows on the screen
im = Image.open(road).convert("RGB").resize((512 * P, 512 * P), Image.LANCZOS)
still = im.crop((0, 0, 512 * P, 480 * P))
still.save(f"{theme}/scenes/road.png")
print("road.png", still.size)
if "--skyline" in sys.argv:
    band = still.crop((0, TOP * P, 512 * P, BOTTOM * P))
    strip = Image.new("RGB", (1024 * P, band.height))
    strip.paste(band, (0, 0))
    strip.paste(ImageOps.mirror(band), (512 * P, 0))
    strip.save(f"{theme}/scenes/skyline.png")
    print("skyline.png", strip.size, "rows", TOP, BOTTOM)
