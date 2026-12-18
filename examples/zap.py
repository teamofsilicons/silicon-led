"""Zap, a coral spark with a lightning bolt for a ray.

python3 examples/zap.py [out-dir]
./led render zap-panel.png --preset square --exposure -1.9
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel

W, H = 46, 46
CX, CY, R = 23, 24, 10.5
CORAL = ['#6B2410', '#A23A1C', '#C94E28', '#E06232', '#F0743A', '#FF8A48']
BOLTS = {'on': ['#3FD8FF', '#2AA8FF', '#2F7CFF'],
         'flash': ['#B8F4FF', '#7CE4FF', '#48C8FF'],
         'dim': ['#1E5A8C', '#18477A', '#143A6B']}
RIMS = {'on': '#48C8FF', 'flash': '#9CEBFF', 'dim': '#2A78A8'}
PAD = 4
ZAP = """
.....XXXX
....XXXX.
...XXXX..
..XXXX...
.XXXXXXXX
....XXXX.
...XXXX..
..XXX....
.XXX.....
XX.......
"""


def draw(rays=(0,) * 7, dy=0, eyes=3, bolt='on'):
    """One pose. Count the rays counterclockwise from the top."""
    p = Panel(W, H)

    def ray_colour(x, y):
        t = ((x + .5 - CX) * .48 + (y + .5 - CY) * .62) / 14
        return CORAL[max(2, min(5, round(3.6 - t * 1.7)))]

    def straight(x0, y0, dx, step_y, n):
        for k in range(n):
            for s in (0, 1):
                x = x0 + dx * k + (s if dx == 0 else 0)
                y = y0 + step_y * k + (s if step_y == 0 else 0)
                p.put(x, y, ray_colour(x, y))

    def diagonal(x0, y0, sx, sy, n):
        for k in range(n):
            for s in (-1, 0, 1):
                x, y = x0 + sx * (k + s), y0 + sy * k
                p.put(x, y, ray_colour(x, y))

    straight(CX - 1, CY - 13, 0, -1, 7 + rays[0])
    diagonal(CX - 10, CY - 10, -1, -1, 4 + rays[1])
    straight(CX - 13, CY - 1, -1, 0, 6 + rays[2])
    diagonal(CX - 10, CY + 9, -1, 1, 5 + rays[3])
    straight(CX - 1, CY + 12, 0, 1, 5 + rays[4])
    diagonal(CX + 9, CY + 9, 1, 1, 4 + rays[5])
    straight(CX + 12, CY - 1, 1, 0, 6 + rays[6])
    p.sphere(CX, CY, R, CORAL, light=(-.40, -.52, .76), texture=.05, glint='#FFF1E0', rim=RIMS[bolt],
             glint_at=(-.5, -.62))
    for ex in (-5, 3):
        for i in range(2):
            for j in range(3 - eyes, 3) if eyes > 1 else (1,):
                p.put(CX + ex + i, CY - 2 + j, '#FFFFFF')
    for sx, sy in ((-2, 3), (-1, 4), (0, 4), (1, 3)):
        p.put(CX + sx, CY + sy, '#4A1608')

    # The body and texture move together. The bolt stays put.
    out = Panel(W, H)
    out.img.paste(p.img, (0, dy))
    out.sprite(ZAP, CX + 9, CY - 19, {'X': BOLTS[bolt]})
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    print(draw().save(str(out / 'zap-panel.png'), pad=PAD))
