"""title-sign: the Last Call sign at its 14 fill stages, pieces/logo/fill-01.png to fill-14.png, and pieces/logo/black.png.

Recovered from a loop worker's step, not from a session of the main checkout: step sba746284d5a2, session
848d9094-a16b-4f0c-9fcd-8ecd38c36b82, whose log is ~/.gameprinter/work/loop/files/sba746284d5a2/1.log, two Write calls of scripts it then ran:
  .wip/logo_pieces.py  2026-11-29T21:21:57Z, run 21:22:02Z   the 832 by 320 box at (96, 224) of each title picture
  .wip/black_piece.py  2026-11-29T21:22:16Z, run 21:22:19Z   a 32 by 32 black picture
Both are here whole: read_png, write_png and the black piece's bytes as written (they use zlib and no image
library).

The crop's inputs were art/title/title-01.png to title-14.png, which commit 123fae3 took out of the theme with
this change. The kept script runway/title.py makes them from runway/samples/title.png, so this script first runs
that script's own text (the byte copy kept/title.py) with its two folder names, R and T, pointed into OUT, and a
stand-in art.txt for the rule lines it writes; then logo_pieces.py's crop reads the title pictures from there.
Checked: title.py on today's samples/title.png gives the 14 title pictures of the commit before 123fae3.

Changed from the worker's text otherwise: logo_pieces.py's main() takes its folders from OUT in place of
sys.argv[1], its report of what lies outside the box and its look at dk.png are left out, and black_piece.py
writes OUT/black.png in place of sys.argv[1].
"""
import os
import struct
import zlib
from pathlib import Path
from _lost import HERE, IN, OUT

# ---- runway/title.py, as kept, its R and T pointed into OUT
T = OUT + '_title/theme'
R = OUT + '_title/samples'
os.makedirs(T + '/art/title', exist_ok=True)
os.makedirs(R, exist_ok=True)
Path(R + '/title.png').write_bytes(Path(IN + 'title.png').read_bytes())
Path(T + '/art.txt').write_text('scale 2\n')
text = Path(HERE + '/kept/title.py').read_text()
for name, to in (('R', R), ('T', T)):
    old = [l for l in text.split('\n') if l.startswith(name + " = '/Users/")]
    assert len(old) == 1, name
    text = text.replace(old[0], f'{name} = {to!r}')
exec(compile(text, 'kept/title.py', 'exec'), {'__name__': 'title'})


# ---- .wip/logo_pieces.py
def read_png(path):
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    pos = 8
    idat = b""
    plte = None
    trns = None
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            plte = body
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
    assert depth == 8 and interlace == 0, (path, depth, interlace)
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * chans
    rows = []
    prev = bytearray(stride)
    i = 0
    for _ in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - chans] if x >= chans else 0
            b = prev[x]
            c = prev[x - chans] if x >= chans else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(line)
        prev = line
    out = []
    for line in rows:
        px = []
        for x in range(w):
            s = line[x * chans:(x + 1) * chans]
            if ctype == 6:
                px.append(tuple(s))
            elif ctype == 2:
                px.append((s[0], s[1], s[2], 255))
            elif ctype == 3:
                k = s[0]
                al = trns[k] if trns and k < len(trns) else 255
                px.append((plte[3 * k], plte[3 * k + 1], plte[3 * k + 2], al))
            elif ctype == 0:
                px.append((s[0], s[0], s[0], 255))
            else:
                px.append((s[0], s[0], s[0], s[1]))
        out.append(px)
    return w, h, out


def write_png(path, px):
    h = len(px)
    w = len(px[0])
    raw = bytearray()
    for row in px:
        raw.append(0)
        for p in row:
            raw.extend(p)

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)


def main():
    src = Path(T) / "art" / "title"
    dst = Path(OUT)
    x0, y0, x1, y1 = 96, 224, 928, 544
    for k in range(1, 15):
        w, h, px = read_png(src / f"title-{k:02d}.png")
        assert (w, h) == (1024, 960), (k, w, h)
        crop = [row[x0:x1] for row in px[y0:y1]]
        # Outside the sign the title pictures are black; keep that black in the piece.
        write_png(dst / f"fill-{k:02d}.png", crop)


main()


# ---- .wip/black_piece.py
def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)


raw = b"".join(b"\x00" + b"\x00\x00\x00\xff" * 32 for _ in range(32))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 6, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
Path(OUT + 'black.png').write_bytes(png)
