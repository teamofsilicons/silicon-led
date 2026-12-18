"""Generate 24 panels for a two-second loop at 12 fps.

python3 examples/zap_motion.py [out-dir]
"""
import math
import sys
from pathlib import Path

from zap import draw, PAD

N, SLOTS = 24, 8
BLINK = {9: 2, 10: 1, 11: 2}
FLICKER = {20: 'flash', 21: 'dim', 22: 'flash'}


def pose(f):
    rays = tuple(1 if math.cos(2 * math.pi * (f / N - i / SLOTS)) > .5 else 0 for i in range(7))
    return dict(rays=rays, dy=1 if 12 <= f < 24 else 0, eyes=BLINK.get(f, 3), bolt=FLICKER.get(f, 'on'))


if __name__ == '__main__':
    out = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()) / 'frames'
    out.mkdir(parents=True, exist_ok=True)
    for f in range(N):
        draw(**pose(f)).save(str(out / f'zap-{f:02d}-panel.png'), pad=PAD, preview=False)
    print(out)
