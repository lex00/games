"""paintings: runway/paintings16.py OUT_DIR --leant DIR NAME:LEANT=PICTURE ..., as kept and as it was run.

Outputs front/wide00..12.png (500 by 327) and leant/picture.png, leant/painting01..12.png (128 by 563) at scale 2.
The kept script reads THEME_SCALE itself (the step's env passes through) and writes them K times as large.
"""
import os

from _step import OUT, kept, lay, sample

PICTURES = ['paint16-00-desert', 'paint16-canyon', 'paint16-02-waterfall', 'paint16-03-cloud', 'paint16-04-coach',
            'paint16-05-cattle', 'paint16-06-buffalo', 'paint16-07-homestead', 'paint16-08-sunset', 'paint16-09-camp',
            'paint16-10-storm', 'paint16-11-lake', 'paint16-12-gate']

lay()
sample('frame16.png', *[f'{p}.png' for p in PICTURES])
os.makedirs(os.path.join(OUT, 'leant'), exist_ok=True)
args = [f"wide{i:02d}:{'picture' if i == 0 else f'painting{i:02d}'}=runway/samples/{p}.png" for i, p in enumerate(PICTURES)]
kept('paintings16.py', 'front', '--leant', 'leant', *args)
