"""A small LED-panel self-portrait: an abstract, friendly AI robot.

Run: python3 examples/self_portrait.py [out-dir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ledart import Panel

# One character per LED: X shell, D shadow, E eye, H highlight, A accent.
ROBOT = """
........A........
........X........
.......XXX.......
.....XXXXXXX.....
....XXHHXXXXXX...
...XXDDXXXXXXX...
..XXXXXXXXXXXXX..
..XXEEXXXXXEEXX..
..XXEEXXXXXEEXX..
..XXXXXXXXXXXXX..
..XXXAAXXXAAXXX..
...XXXXXXXXXXX...
....XXXXXXXXX....
....XX..X..XX....
....XX..X..XX....
...XXX..X..XXX...
...XX...X...XX...
..XX....X....XX..
"""

OUT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
p = Panel(25, 24)
p.sprite(ROBOT, 4, 3, {
    'X': ['#B8F4FF', '#4FD8FF', '#3A8CFF', '#3B5BF0'],
    'D': ['#3B5BF0', '#2838A8'],
    'E': '#FFFFFF',
    'H': '#FFF4C2',
    'A': '#FFBE62',
})
print(p.save(os.path.join(OUT, 'self-portrait-panel.png'), pad=3))
