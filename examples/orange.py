"""An orange with a leaf: a dense asset (about 36 LEDs across) lit like a ball in six bands.

Run: python3 examples/orange.py [out-dir]   -> orange-panel.png (+ -preview)
     led render <out-dir>/orange-panel.png   (square, exposure -1.8 picked automatically)
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ledart import Panel, mix, hexrgb

OUT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
G = 56
p = Panel(G, G)

# the orange: six bands of peel, kept saturated at the top (an LED washes pale colours to white), a dimpled texture,
# a glint, and a pink-red back light along the shadow edge
cx, cy, r = 28, 32, 18
p.sphere(cx, cy, r, ['#6E2406', '#A83A0A', '#DC5A0E', '#FF8418', '#FFA232', '#FFC060'],
         texture=.11, glint='#FFF4DC', rim='#FF4F7A')

# the calyx (a small green star) and the stem
sx, sy = cx - .5, cy - r + 1.2
for dx, dy in ((-1, 0), (1, 0), (0, 0), (0, 1)): p.put(sx + dx, sy + dy, '#6E8A22')
p.put(sx, sy - 1, '#4A3A14'); p.put(sx, sy - 2, '#4A3A14')

# the leaf: a lens along an axis from the stem up and to the right; the side facing the light is lighter, the edge a
# step darker, a pale midrib and faint side veins
LEAF = ['#145A2C', '#1F7D38', '#34A548', '#62CF56']; VEIN = '#C6F08A'
ax, ay = sx + .5, sy - 1.5
bx, by = ax + 17, ay - 8
length = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / length, (by - ay) / length
W = 5.6
for y in range(G):
    for x in range(G):
        px_, py_ = x + .5 - ax, y + .5 - ay
        t = (px_ * ux + py_ * uy) / length
        side = px_ * -uy + py_ * ux
        if not 0 <= t <= 1: continue
        w = W * math.sin(math.pi * t) ** .8 * (1 - .25 * t)
        if abs(side) > w: continue
        edge = abs(side) > w - 1
        upper = side < 0
        lvl = (2 if upper else 1) + (1 if t > .45 and upper else 0) - (1 if edge else 0)
        c = hexrgb(LEAF[max(0, min(3, lvl))])
        if abs(side) < .55 and t < .9: c = hexrgb(VEIN)
        if .15 < t < .8 and abs(side) > .9 and not edge and abs(((t * length) - abs(side) * .9) % 3.4) < .5:
            c = mix(c, VEIN, .55)
        p.put(x, y, c)

print(p.save(os.path.join(OUT, 'orange-panel.png'), pad=5))
