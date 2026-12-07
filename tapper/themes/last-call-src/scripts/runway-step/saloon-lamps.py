"""saloon-lamps: runway/object16.py lamp16 OUT 40 128, as kept. Output lamp_l.png; the record mirrors it for lamp_r."""
from _step import kept, lay, px, sample

lay()
sample('lamp16.png')
kept('object16.py', 'lamp16', 'lamp_l.png', px(40), px(128))
