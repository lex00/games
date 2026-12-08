"""saloon-bar-tiles: the first saloon's bar top and front, made deeper, and its end tiles: t001, t017, t01b, t018, t019.

Recovered from session 76824d30:
  2026-11-24T06:52:08Z  cp t001.png t017.png; cp t01b.png t018.png; cp t01a.png t019.png   (the end tiles become
                        copies of the middle ones; of these only t019 lasted)
  2026-11-24T06:55:30Z  (Bash heredoc) the top and the front stretched from the tiles as they were just before,
                        which the command first copied to a work folder, bar-before/

Changed from the session's text: the two tiles as they were before are read from IN as t001-before.png and
t01b-before.png (the session read them from ~/.gameprinter/work/themes/last-call-floor/bar-before/, a folder that
is gone; they are the pictures of commit 3fa388f), t01a.png is read from IN, the five pictures are written to OUT,
the cp of t01a to t019 is done here with shutil, and the lines that drew a comparison sheet are left out.

Changed on 2026-12-07 (the rooms at 8 pixels a game pixel):
  - It takes the theme's scale (THEME_SCALE, 2 when not set; see _saloon.py). The boxes and sizes below are
    still the numbers of scale 2. Over 2 the two tiles as they were before are cut again from
    samples/materials.png by the kept build.py, at twice the scale, and each stretch is made from those with
    LANCZOS, so the deeper top and front hold the swatch's own detail and not a small tile's pixels enlarged.
  - The front (t01b, t018) is turned to mahogany as its last step (kept/mahogany.py), which
    runway/saloon_bar_mahogany.py did to the finished theme pictures on 2026-12-05. At scale 2 this gives the
    theme's two pictures byte for byte, where the script before gave the dark ones.
  - t019 is still the theme's t01a as it is given (red since saloon-tiles makes it red), brought to the cell's
    size if the theme holds it at another.
"""
from PIL import Image

from _saloon import IN, K, OUT, before, cut, fit, mahogany

P=OUT
t, f, _ = before()
C = 32 * K
# the top's surface over the cell's whole height, as deep as the original's (16 game pixels), its bright front edge last
top=Image.new('RGBA',(C,C)); top.paste(cut(t,(0,0,32,17),(32,30)),(0,0)); top.paste(cut(t,(0,17,32,18),(32,2)),(0,30*K))
# under it: the lip (4 game pixels), its shadow (4), then the panel in what is left
fr=Image.new('RGBA',(C,C)); fr.paste(cut(t,(0,18,32,24),(32,8)),(0,0)); fr.paste(cut(t,(0,24,32,29),(32,8)),(0,8*K)); fr.paste(cut(f,(0,4,32,32),(32,16),Image.BOX),(0,16*K))
fr=mahogany(fr)
for n,im in (('t001',top),('t017',top),('t01b',fr),('t018',fr)): im.save(P+n+'.png')
fit(Image.open(IN+'t01a.png')).save(OUT+'t019.png') if K > 1 else __import__('shutil').copyfile(IN+'t01a.png', OUT+'t019.png')
