"""drink-bands: write_bands of runway/drinkmug.py, as kept. Outputs theme/art/drink/band.png, band-left.png.

drinkmug.py whole needs the board's pictures drawn from the ROM (--pieces); its bands are constants and
read nothing, so only that function is called.
"""
import sys

from _step import RUNWAY, lay

lay('art/drink')
sys.path.insert(0, RUNWAY)
import drinkmug  # noqa: E402

drinkmug.write_bands('theme')
