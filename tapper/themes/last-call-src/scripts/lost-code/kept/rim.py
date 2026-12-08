"""The backdrop's colour taken off the edge of a thing cut from a sample, for a picture made over scale 2.

A sample is a thing on a flat violet backdrop (magenta, about 250 3 245). Its own edge is its colour run into the
backdrop's, a pixel or two of violet, which a picture at scale 2 averages away and a larger one shows as a rim.

    from rim import no_rim
    solid = no_rim(a, solid)       # a: the sample's pixels (h, w, 3) as whole numbers; solid: what is kept

A violet pixel (red and blue both well over green) that is beside an empty pixel becomes empty, three times
over, so a rim up to three pixels deep goes and no violet inside the thing is touched. The scripts call it only
over scale 2, so the pictures of scale 2 are what they were. Used by refit_bay.py, craft.py, portfront.py and
scripts/lost-code/space-ship.py; scripts/runway-step/kept and scripts/lost-code/kept hold byte copies.
"""
import numpy as np


def no_rim(a, solid, rounds=3, over=20):
    h, w = solid.shape
    violet = (a[..., 0] > a[..., 1] + over) & (a[..., 2] > a[..., 1] + over)
    solid = solid.copy()
    for _ in range(rounds):
        e = np.pad(~solid, 1, constant_values=True)
        by = np.zeros_like(solid)
        for dy in (0, 1, 2):
            for dx in (0, 1, 2):
                by |= e[dy:dy + h, dx:dx + w]
        solid &= ~(violet & by)
    return solid
