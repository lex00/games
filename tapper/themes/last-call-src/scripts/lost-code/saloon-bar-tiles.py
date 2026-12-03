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
"""
import os, shutil
from PIL import Image
IN = (os.environ.get('GP_ELEMENT_IN') or os.environ['LOST_IN']) + '/'
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
P=OUT
t=Image.open(IN+'t001-before.png').convert('RGBA'); f=Image.open(IN+'t01b-before.png').convert('RGBA')
# the top's surface over the cell's whole height, as deep as the original's (16 game pixels), its bright front edge last
top=Image.new('RGBA',(32,32)); top.paste(t.crop((0,0,32,17)).resize((32,30),Image.NEAREST),(0,0)); top.paste(t.crop((0,17,32,18)).resize((32,2),Image.NEAREST),(0,30))
# under it: the lip (4 game pixels), its shadow (4), then the panel in what is left
fr=Image.new('RGBA',(32,32)); fr.paste(t.crop((0,18,32,24)).resize((32,8),Image.NEAREST),(0,0)); fr.paste(t.crop((0,24,32,29)).resize((32,8),Image.NEAREST),(0,8)); fr.paste(f.crop((0,4,32,32)).resize((32,16),Image.BOX),(0,16))
for n,im in (('t001',top),('t017',top),('t01b',fr),('t018',fr)): im.save(P+n+'.png')
shutil.copyfile(IN+'t01a.png', OUT+'t019.png')
