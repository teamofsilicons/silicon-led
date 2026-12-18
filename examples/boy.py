"""Golden-haired boy avatar.

python3 examples/boy.py [out-dir]
./led render boy-panel.png --preset square --exposure -2.2
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel, mix

W = H = 48
GOLD = ['#8A5208', '#B87410', '#E09A18', '#FFB41E', '#FFCC30']
SKIN = ['#8A4628', '#B8683C', '#D6844E', '#EA9A5E']
CLOTH = ['#232A5C', '#2E3A82', '#3D4CA6']
RIM = '#2AA8FF'
p = Panel(W, H)
kind = {}


def put(x, y, c, k=None):
    if 0 <= x < W and 0 <= y < H:
        p.put(x, y, c)
        if k:
            kind[x, y] = k


def mirror(x):
    return 47 - x


def inside(poly, x, y):
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


# Shoulders, neck and collar
for y in range(42, H):
    half = min(20, 10 + (y - 42) * 4)
    for x in range(24 - half, 24 + half):
        t = (x - 23.5) / 20
        put(x, y, CLOTH[2 if t < -.2 else 1 if t < .45 else 0], 'cloth')
for y in range(38, 44):
    for x in range(20, 28):
        put(x, y, SKIN[0], 'skin')
for x in range(18, 30):
    put(x, 44 if 20 <= x < 28 else 43, CLOTH[2], 'cloth')
for y in range(45, 48):
    for x in range(20, 28):
        put(x, y, CLOTH[1], 'cloth')


def face_half(y):
    cy = 26.0
    if y <= cy:
        return 12.0 * math.sqrt(max(0, 1 - ((y - cy) / 14) ** 2))
    t = (y - cy) / 14.4
    return 12.0 * max(0, 1 - t ** 2.4) ** .6


for y in range(12, 41):
    hw = face_half(y + .5)
    for x in range(W):
        d = x + .5 - 24
        if abs(d) <= hw:
            c = SKIN[3] if d < 5 else SKIN[2]
            if d > hw - 2.2 and d > 0:
                c = SKIN[1]
            if y >= 39:
                c = SKIN[2] if d < 2 else SKIN[1]
            put(x, y, c, 'skin')
for y in range(27, 32):
    put(11, y, SKIN[2], 'skin')
    put(36, y, SKIN[0], 'skin')
for y in range(28, 31):
    put(10, y, SKIN[2], 'skin')
    put(37, y, SKIN[0], 'skin')

# The locks fan out from the crown, with a separate lighting ramp on each.
CROWN = (23.5, 8.0)
SECT = math.pi / 9
FRINGE = [27, 26, 22, 24, 21, 23, 22, 26, 27]
cap = [(24 + 13.4 * math.cos(a), 17.5 - 11.5 * math.sin(a)) for a in [i * math.pi / 28 for i in range(29)]]
cap += [(37.4, 17.5), (10.6, 17.5)]
hair = {}
for y in range(H):
    for x in range(W):
        dx, dy = x + .5 - CROWN[0], y + .5 - CROWN[1]
        a = ((math.pi - math.atan2(dy, dx)) % (2 * math.pi)) / SECT
        k, f = int(a), a - int(a)
        fringe = y >= 17 and abs(x + .5 - 24) <= 13.4 and k < 9 and y + .5 <= FRINGE[k] - f * 4.5
        if inside(cap, x + .5, y + .5) or fringe:
            v = 4.4 - f * 3.0 - (x - 12) / 26 * .7
            hair[x, y] = 3.6 if math.hypot(dx, dy) < 3 else v

SPIKES = [
    ([(11, 18), (13, 25), (6, 25)], -.8), ([(10, 11), (13, 18), (4, 15)], -.2),
    ([(37, 18), (35, 25), (42, 25)], -1.0), ([(37, 11), (35, 18), (44, 14)], -.5),
    ([(12, 11), (20, 6), (9, 1)], .5), ([(17, 8), (26, 6), (21, 0)], .4),
    ([(24, 7), (32, 8), (33, 0)], .5), ([(30, 8), (37, 13), (42, 3)], 0),
]
for poly, off in SPIKES:
    for y in range(H):
        xs = [x for x in range(W) if inside(poly, x + .5, y + .5)]
        for x in xs:
            u = (x - xs[0]) / (len(xs) - 1) if len(xs) > 1 else .3
            hair[x, y] = 4.3 + off - u * 2.8
for (x, y), v in hair.items():
    put(x, y, GOLD[max(0, min(4, round(v)))], 'hair')
for x, y in ((12, 5), (13, 5), (13, 6), (21, 3), (21, 4), (22, 4), (30, 4), (30, 5)):
    if (x, y) in hair:
        put(x, y, '#FFE9A0')
for (x, y), k in kind.items():
    if k == 'skin' and kind.get((x, y - 1)) == 'hair' and 17 < y < 28:
        put(x, y, SKIN[1])

# Eyes, eyebrows, nose and smile
EYE = ["KKKKKK", ".KWKK.", ".KKKK.", "..BB.."]
EYE_C = {'K': '#000000', 'B': '#B8742A', 'W': '#FFFFFF'}
for j, row in enumerate(EYE):
    for i, c in enumerate(row):
        if c in EYE_C:
            put(14 + i, 27 + j, EYE_C[c])
            put(mirror(14 + i), 27 + j, EYE_C[c if c != 'W' else 'K'])
put(30, 28, '#FFFFFF')
for x, y in ((14, 24), (15, 24), (16, 24), (17, 24), (18, 25), (19, 25)):
    put(x, y, GOLD[0])
    put(mirror(x), y, GOLD[0])
put(24, 33, SKIN[1])
put(24, 34, SKIN[1])
for x in range(21, 26):
    put(x, 37, '#5A1810')
put(26, 36, '#5A1810')
for (x, y), k in kind.items():
    if x > 28 and (x + 1, y) not in kind and k in ('hair', 'cloth'):
        put(x, y, mix(p.get(x, y), RIM, .7))

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    print(p.save(str(out / 'boy-panel.png'), pad=4))
