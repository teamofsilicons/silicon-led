"""Make both versions of the GitHub mark in cool white.

python3 examples/github.py [out-dir]
./led render github-padded-panel.png --preset square --exposure -2.1
"""
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel, grad

# The 16-unit GitHub mark. GitHub owns the mark and its trademarks.
PATH = ("M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49"
        "-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66"
        ".07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 "
        "2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 "
        "1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38"
        "A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z")


def flatten(d, steps=24):
    """Expand the cubic curves and the one circular arc used by this outline."""
    toks = re.findall(r'[MCcAz]|[-+]?(?:\d*\.\d+|\d+)', d)
    pts, i, cmd = [], 0, None
    while i < len(toks):
        if toks[i] in 'MCcAz':
            cmd = toks[i]
            i += 1
        if cmd == 'z':
            break
        size = {'M': 2, 'c': 6, 'C': 6, 'A': 7}[cmd]
        v = list(map(float, toks[i:i + size]))
        i += size
        if cmd == 'M':
            pts.append(tuple(v))
        elif cmd in 'Cc':
            start = pts[-1]
            o = start if cmd == 'c' else (0, 0)
            controls = [start] + [(o[0] + v[j], o[1] + v[j + 1]) for j in (0, 2, 4)]
            for step in range(1, steps + 1):
                t = step / steps
                w = [(1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3]
                pts.append(tuple(sum(f * pt[k] for f, pt in zip(w, controls)) for k in (0, 1)))
        elif cmd == 'A':
            dx, dy = pts[-1][0] - 8, pts[-1][1] - 8
            r = math.hypot(dx, dy)
            a0, a1 = math.atan2(dy, dx), math.atan2(v[6] - 8, v[5] - 8)
            for step in range(1, steps * 2 + 1):
                a = a0 + (a1 - a0) * step / (steps * 2)
                pts.append((8 + r * math.cos(a), 8 + r * math.sin(a)))
    return pts


def draw():
    size = 46
    big = size * 20
    poly = [(x / 16 * big, y / 16 * big) for x, y in flatten(PATH)]
    mask = Image.new('L', (big, big))
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    cover = mask.resize((size, size), Image.Resampling.BOX)
    white = ['#D4DEEC', '#B4C2D8', '#8497B5']
    p = Panel(size, size)
    # Mirror the ears and the edges of the head and neck after thresholding.
    fix = {(11, 9): False, (37, 20): True, (37, 23): True, (28, 35): True}
    for y in range(size):
        for x in range(size):
            if fix.get((x, y), cover.getpixel((x, y)) > 127):
                p.put(x, y, grad(white, (x / (size - 1)) * .45 + (y / (size - 1)) * .55))
    return p


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    panel = draw()
    print(panel.save(str(out / 'github-panel.png'), pad=5))
    print(panel.save(str(out / 'github-padded-panel.png'), pad=12))
