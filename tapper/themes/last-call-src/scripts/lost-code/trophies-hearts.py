"""trophies-hearts: pieces/saloon/buck_right_hearts.png and moose_hearts.png, the trophies' faces while the dancers are up.

Recovered from session 76824d30, 2026-11-24T07:16:17Z (Bash heredoc). That command made a second copy of the
working theme, ~/.gameprinter/work/themes/last-call-hearts, and wrote the smitten faces there under the plain
names: pieces/saloon/buck_right.png, buck.png and moose.png. Loop worker steps then copied two of them into
their trees under the names the theme has, with cp and nothing else: s783d2e1eeee7 at 2026-11-24T19:13:11Z
(buck_right.png to buck_right_hearts.png, moose.png to moose_hearts.png; its log is
~/.gameprinter/work/loop/files/s783d2e1eeee7/1.log), and the main session copied them from tree sb0894ada2bc1
into the working theme at 22:08:10Z. So the adopted record's "not found" is this command.

Changed from the session's text, and nothing else: the four samples are read from IN, object16.py's cut and
down imported from the kept copy (see _lost.py: cut reads its samples beside the script), the two pictures
are written to OUT under the theme's names; the loop's third picture, buck (the bonus room's, 152 wide), was
never taken into the theme and is left out, with the lines that edited the copy's art.txt and the print.
"""
from PIL import Image
import numpy as np
import os
from _lost import OUT, runway
K = int(os.environ.get('THEME_SCALE', '2')) // 2   # the widths below are in the pixels of scale 2; K multiplies them
runway('jackalope16.png', 'jackalope16-drool.png', 'moose16.png', 'moose16-hearts.png')
from object16 import cut, down
H=OUT
def fit(base,face,base_w):
    b=cut(base); f=cut(face); k=base_w/b.shape[1]
    return down(f,max(2,round(f.shape[1]*k)),max(2,round(f.shape[0]*k))), down(b,base_w,round(b.shape[0]*k))
# jackalope on the bars' wall (124 wide) and in the bonus room (152 wide); the moose (150 wide, stored turned round)
for out,base,face,w,flip in (('buck_right_hearts','jackalope16','jackalope16-drool',124,False),('moose_hearts','moose16','moose16-hearts',150,True)):
    f,b=fit(base,face,w*K)
    # line the face up with the base by the plaque's right edge and top: paste into a canvas the face's size
    im=Image.fromarray(f[:, ::-1] if flip else f,'RGBA'); im.save(H+out+'.png')
