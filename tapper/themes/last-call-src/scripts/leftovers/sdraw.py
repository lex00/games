"""Drawing by rule at the theme's scale: what a script that draws a piece with PIL's ImageDraw uses to take a scale.

The scripts were written in the pixels of scale 2 (two to a game pixel). K is the scale over 2 (THEME_SCALE, 2 when
it is not set): 1 as written, 4 at scale 8. With K = 1 every call here is PIL's own call with the numbers it was
given, so a script gives the bytes it gave before. With K over 1 a number that named a pixel names that pixel's
K by K square: a box (x0, y0, x1, y1), whose corners PIL counts in, runs from x0 * K to x1 * K + K - 1; a
polygon's or a slanted line's point is the middle of its pixel's square; a line's width is K times as thick; a
point is the whole square. A slant or a curve then steps by one pixel of the larger picture and not by K.

    from sdraw import K, S, SDraw, up
    im = Image.new('RGBA', (S(64), S(62)))
    d = SDraw(im)
    d.ellipse((14, 11, 26, 37), fill=...)      # the numbers as they were written
    im.alpha_composite(up(dither), (0, 0))     # a picture made pixel by pixel at scale 2, each pixel a square

This file is runway/sdraw.py; scripts/runway-step/kept, scripts/lost-code and scripts/leftovers/kept hold byte copies.
"""
import os

from PIL import Image, ImageDraw

K = int(os.environ.get('THEME_SCALE', '2')) // 2


def S(n):
    """A length, a place or a size in the pixels of scale 2, in the picture's pixels."""
    return n * K


def up(im):
    """A picture made at scale 2 with each pixel a K by K square (no smoothing)."""
    return im if K == 1 else im.resize((im.width * K, im.height * K), Image.NEAREST)


def _mid(v):
    return v * K + (K - 1) / 2


def _box(b):
    if len(b) == 2:
        (x0, y0), (x1, y1) = b
    else:
        x0, y0, x1, y1 = b
    return (x0 * K, y0 * K, x1 * K + K - 1, y1 * K + K - 1)


def _pts(xy):
    xy = list(xy)
    if xy and not isinstance(xy[0], (tuple, list)):
        xy = list(zip(xy[0::2], xy[1::2]))
    return [(_mid(x), _mid(y)) for x, y in xy]


class SDraw:
    """ImageDraw.Draw(im) taking the numbers of scale 2."""

    def __init__(self, im):
        self.d = ImageDraw.Draw(im)

    def rectangle(self, xy, **kw):
        if K == 1:
            return self.d.rectangle(xy, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.rectangle(_box(xy), **kw)

    def ellipse(self, xy, **kw):
        if K == 1:
            return self.d.ellipse(xy, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.ellipse(_box(xy), **kw)

    def arc(self, xy, start, end, **kw):
        if K == 1:
            return self.d.arc(xy, start, end, **kw)
        kw['width'] = kw.get('width', 1) * K
        self.d.arc(_box(xy), start, end, **kw)

    def pieslice(self, xy, start, end, **kw):
        if K == 1:
            return self.d.pieslice(xy, start, end, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.pieslice(_box(xy), start, end, **kw)

    def chord(self, xy, start, end, **kw):
        if K == 1:
            return self.d.chord(xy, start, end, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.chord(_box(xy), start, end, **kw)

    def rounded_rectangle(self, xy, radius=0, **kw):
        if K == 1:
            return self.d.rounded_rectangle(xy, radius=radius, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.rounded_rectangle(_box(xy), radius=radius * K, **kw)

    def polygon(self, xy, **kw):
        if K == 1:
            return self.d.polygon(xy, **kw)
        if 'width' in kw:
            kw['width'] *= K
        self.d.polygon(_pts(xy), **kw)

    def line(self, xy, **kw):
        if K == 1:
            return self.d.line(xy, **kw)
        p = _pts(xy)
        w = kw.pop('width', 1)
        kw.pop('joint', None)
        if w <= 1 and len(p) == 2 and (p[0][0] == p[1][0] or p[0][1] == p[1][1]):
            # a level or upright line one pixel thick: its pixels' squares
            xs = sorted(v[0] for v in _raw(xy))
            ys = sorted(v[1] for v in _raw(xy))
            return self.d.rectangle(_box((xs[0], ys[0], xs[1], ys[1])), fill=kw.get('fill'))
        self.d.line(p, width=w * K, joint='curve', **kw)
        r = w * K / 2
        for x, y in (p[0], p[-1]):                      # round ends, so a slanted stroke has no notch
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=kw.get('fill'))

    def point(self, xy, **kw):
        if K == 1:
            return self.d.point(xy, **kw)
        for x, y in _raw(xy):
            self.d.rectangle((x * K, y * K, x * K + K - 1, y * K + K - 1), fill=kw.get('fill'))

    def __getattr__(self, name):
        if K == 1:
            return getattr(self.d, name)
        raise AttributeError(f'SDraw has no {name} at a scale over 2: add it to sdraw.py')


def _raw(xy):
    xy = list(xy)
    if xy and not isinstance(xy[0], (tuple, list)):
        xy = list(zip(xy[0::2], xy[1::2]))
    return xy
