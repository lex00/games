"""sports-blimp: runway/object16.py blimp16 OUT 224 104, as kept. Output blimp.png; the record pads it to the strip."""
from _step import kept, lay, px, sample

lay()
sample('blimp16.png')
kept('object16.py', 'blimp16', 'blimp.png', px(224), px(104))
