"""The five Silicon agents (cat, robot, blob, bird, ghost) and the sparkle, as sprites, laid out as the live mobile
hero (s3e on teamofsilicons.com) or the wide 18:9 wall.

Run: python3 examples/agents.py [mobile|wide] [out-dir]   -> agents-<layout>-panel.png (+ -preview)
     led render <out-dir>/agents-mobile-panel.png --preset mobile
     led render <out-dir>/agents-wide-panel.png --preset wide
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ledart import Panel, grad, mix

# X body (gradient), E eye (white), H hot (near-white highlight), A accent (second colour), . off
CAT = """
X..XXXXXXH..
XHHXXXXXXX..
XXXXXXXXXX..
XXXXXXXXXX..
XEXXEXXXXX.X
XXXXXXXXXXXX
XXXXXXXXXXX.
.XXXXXXXXXX.
.XXXXXXXXX..
.X.XX..X.X..
.X.XX..X.X..
.X.XX..X.XX.
"""
ROBOT = """
....A....
....X....
.XXXXXXX.
XHHXXXXXX
XXXXXXXXX
XEEXXXEEX
XEEXXXEEX
XXXXXXXXX
XXAAAAAXX
XXXXXXXXX
.XXXXXXX.
..XXXXX..
.XXXXXXX.
XX.XXX.XX
...X.X...
..XX.XX..
"""
BLOB = """
...XXXXX...
..XHHXXXX..
.XHXXXXXXX.
XXXXXXXXXXX
XXEXXXXEXXX
XXEXXXXEXXX
XXXXXXXXXXX
XXXXAAAXXXX
XXXXXXXXXXX
.XXXXXXXXX.
"""
BIRD = """
..XXXX...
.XHHXXX..
XXEXXXXAA
XXXXXXX..
XXXXXXX..
.XXXXXXX.
.XXXXXXXX
..XXXXXX.
...X..X..
...X..X..
..XX.XX..
"""
GHOST = """
...XXXX...
..XHHXXX..
.XHXXXXXX.
.XXXXXXXX.
.XEXXXXEX.
.XEXXXXEX.
.XXXXXXXX.
.XXXXXXXX.
.XXXXXXXX.
.XXXXXXXX.
.X.XX.XX.
"""
SPARK = "..X..\n.XXX.\nXXHXX\n.XXX.\n..X.."

# left to right on the wide wall: warm cat, cyan robot, green blob, gold bird, violet ghost
COLOURS = {
    'cat':   (['#FFD07A', '#FF9A55', '#FF6A6E', '#E8435E'], '#FFFFFF'),
    'robot': (['#B8F4FF', '#4FD8FF', '#3A8CFF', '#3B5BF0'], '#FFE08A'),
    'blob':  (['#E4FF8A', '#7FF07A', '#2FD6A0', '#1FA8A8'], '#FFFFFF'),
    'bird':  (['#FFF2A0', '#FFC94A', '#FF9A2E', '#F2742A'], '#FF7A5A'),
    'ghost': (['#F0D8FF', '#C59BFF', '#9B6BFF', '#E06BD8'], '#FFFFFF'),
}
ART = {'cat': CAT, 'robot': ROBOT, 'blob': BLOB, 'bird': BIRD, 'ghost': GHOST}


def agent(p, name, x, y):
    stops, accent = COLOURS[name]
    return p.sprite(ART[name], x, y, {'X': stops, 'E': '#FFFFFF', 'A': accent,
                                      'H': lambda t: mix(grad(stops, t), '#FFFFFF', .7)})


def spark(p, x, y):
    p.sprite(SPARK, x, y, {'X': '#FFBEF0', 'H': '#FFFFFF'})


LAYOUT = sys.argv[1] if len(sys.argv) > 1 else 'mobile'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()

if LAYOUT == 'mobile':          # s3e: a drifting zigzag, free-floating, no shared baselines (top-left x, y)
    p = Panel(56, 70)
    spark(p, 45, 12); agent(p, 'ghost', 38, 17); agent(p, 'cat', 16, 19)
    agent(p, 'blob', 26, 32); agent(p, 'robot', 14, 39); agent(p, 'bird', 34, 46)
else:                           # the 18:9 wall: five in a row, the blob mid-hop and the ghost floating
    p = Panel(80, 40)
    ground = 33
    for name, x, lift in (('cat', 3, 0), ('robot', 20, 0), ('blob', 36, 3), ('bird', 53, 0), ('ghost', 64, 4)):
        h = len(ART[name].strip('\n').split('\n'))
        agent(p, name, x, ground - h - lift)
    spark(p, 64 + 10 - 3, ground - 11 - 4 - 6)
print(p.save(os.path.join(OUT, f'agents-{LAYOUT}-panel.png')))
