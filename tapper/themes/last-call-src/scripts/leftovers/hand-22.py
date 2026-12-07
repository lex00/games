"""hand-22: the trickster's thumb-up hand, cut from pose A02's approved picture. Output hand-22.png.

Not a kept script: the code is the inline command of session fbb34202 (claude1, project
-Users-alex-Documents-checkouts-lex00-gameprinter) at 2026-12-02T18:16:25Z, whose result for candidate
4d5976af was copied over art/obj/hand-22.png at 18:16:37Z and landed as games commit ab34d8b. Its text is
kept as it was, with these changes and no other:

- The picture is read from the step's input in/picked.png (pose:A02@SHA) and written to out/hand-22.png. The
  session read ~/.gameprinter/work/theme-runs/tapper/last-call/poses/A02/4d5976af*.png and wrote its scratchpad.
- The session's loop over three candidates (4d5976af, 20f70593, 61927997) is one picture, and its contact
  sheet beside the body tile is left out.

What it does: the right half of the upper half of the picture (the hand's tile of the pose's 2 by 2 sheet of
tiles), the model's magenta cleared by colour, the tile brought to 64 by 64 by Pillow's BOX resize of the
premultiplied picture, a pixel solid where its alpha is 128 or more and its colour divided by that alpha.
"""
import os

from PIL import Image

S = int(os.environ.get('THEME_SCALE', '2'))  # the theme's scale: the hand's 32 by 32 tile is 32 * S a side (64 by default)
N = 32 * S
IN = os.environ.get('GP_ELEMENT_IN') or os.environ['LEFT_IN']
OUT = os.environ.get('GP_ELEMENT_OUT') or os.environ['LEFT_OUT']

im = Image.open(os.path.join(IN, 'picked.png')).convert("RGB"); W, H = im.size
t = im.crop((W // 2, 0, W, H // 2)); tw, th = t.size; px = t.load()
a = Image.new("L", (tw, th), 255); ap = a.load()
for y in range(th):
    for x in range(tw):
        r, g, b = px[x, y]
        if r > 170 and g < 140 and b > 160 and (r - g) > 70 and (b - g) > 60: ap[x, y] = 0
rgba = t.convert("RGBA"); rgba.putalpha(a)
# premultiplied downscale
pm = Image.composite(rgba, Image.new("RGBA", rgba.size, (0, 0, 0, 0)), a)
small = pm.resize((N, N), Image.BOX)
# un-premultiply
sp = small.load(); out = Image.new("RGBA", (N, N), (0, 0, 0, 0)); op = out.load()
for y in range(N):
    for x in range(N):
        r, g, b, al = sp[x, y]
        if al >= 128: op[x, y] = (min(255, r * 255 // al), min(255, g * 255 // al), min(255, b * 255 // al), 255)
out.save(os.path.join(OUT, 'hand-22.png'))
