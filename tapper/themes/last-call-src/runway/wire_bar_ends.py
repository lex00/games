"""Give each screen of a room its own smoothed bar ends in art.txt.

    python3 runway/wire_bar_ends.py THEME_DIR FOLDER SCREEN=OVERLAY_PNG...

A room's rules can serve several screens whose bars stand in different places (the punk club's two, the space
bar's four), and the smoothed ends (runway/bar_ends.py) are one picture a screen. So the `#+ room` block that
names the given screens is written once for each of them, the same rules under a header naming that screen
alone, with two lines added at its end: a class of every cell, and the screen's overlay laid on it. The
overlay holds only pixels that were bar or background in the finished room, so it goes last. Each
OVERLAY_PNG is copied to THEME_DIR/pieces/FOLDER/bar_ends_SCREEN.png and named as a stage piece. A block
that already names one screen only gets the two lines; a second run changes nothing.
"""
import os
import shutil
import sys


def main():
    theme, folder = sys.argv[1], sys.argv[2]
    over = dict(a.split('=', 1) for a in sys.argv[3:])
    path = os.path.join(theme, 'art.txt')
    lines = open(path).read().split('\n')
    heads = [i for i, l in enumerate(lines) if l.startswith('#+ room ')]
    out, done = [], set()
    for n, i in enumerate(heads):
        if n == 0:
            out += lines[:i]
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        words = lines[i].split()
        screens = [w for w in words[2:] if w.startswith('screen_')]
        rest = [w for w in words[2:] if not w.startswith('screen_')]
        body = lines[i + 1:end]
        mine = [s for s in screens if s.replace('screen_', '') in over]
        if not mine:
            out += lines[i:end]
            continue
        while body and body[-1] == '':
            body.pop()
        for s in screens:
            key = s.replace('screen_', '')
            out.append(' '.join(['#+ room', s] + rest))
            out += body
            piece = f'bar_ends_{key}'
            if key in over and not any(piece in l for l in body):
                out.append("# This screen's bars with smooth ends (runway/bar_ends.py), over the finished room.")
                out.append('#+ room_cells bar_ends_cells')
                out.append(f'#+ room_fill bar_ends_cells {piece}')
                done.add(key)
    text = '\n'.join(out)
    for key, png in over.items():
        piece = f'bar_ends_{key}'
        dst = os.path.join(theme, 'pieces', folder, piece + '.png')
        shutil.copyfile(png, dst)
        line = f'stage_piece {piece} pieces/{folder}/{piece}.png 1024 960'
        if line not in text:
            first = text.index('stage_piece ')
            text = text[:first] + line + '\n' + text[first:]
    open(path, 'w').write(text + ('' if text.endswith('\n') else '\n'))
    print('wired:', sorted(done))


if __name__ == '__main__':
    main()
