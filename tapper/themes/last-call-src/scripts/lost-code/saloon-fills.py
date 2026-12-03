"""saloon-fills: pieces/saloon/panel.png, the dark panel the how-to-play screen's lines are written on.

Recovered from session 27ba868e, 2026-11-18T03:59:43Z (Bash heredoc). Changed from the session's text: the
picture is written to OUT (the session wrote pieces/saloon/ of the working theme), and the lines that edited
art.txt are left out. No input. The record's made_by also names 2026-11-24 04:20 UTC of session 76824d30: that
command wrote dk.png, which has a record of its own (saloon-dk), and did not touch panel.png.
"""
import os
from PIL import Image
OUT = (os.environ.get('GP_ELEMENT_OUT') or os.environ['LOST_OUT']) + '/'
im=Image.new('RGBA',(32,32),(20,14,10,255))
for x in range(32):
    for y in range(32):
        if (x*7+y*3)%11==0: im.putpixel((x,y),(28,20,14,255))
im.save(OUT+'panel.png')
