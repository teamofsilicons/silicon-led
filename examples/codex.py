"""Codex / Zap, a cloud at a terminal. One cell per LED, on black.

python3 examples/codex.py [out-dir]
./led check codex-panel.png
./led preview codex-panel.png
./led render codex-panel.png --preset square --exposure -1.95 -o codex-led-1080.png
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel

p = Panel(56, 56)
off = '#000000'

def line(y, a, b, c):
    for x in range(a,b+1):
        p.put(x,y,c)

def dots(x, y, rows, colours, flip=False):
    p.sprite(rows, x, y, colours, mirror=flip)

def twin(x, y, c):
    p.put(x, y, c)
    p.put(55-x, y, c)

def twinrow(y, l, r, c):
    for x in range(l, r + 1):
        twin(x, y, c)

# Two little sparks in the dark. The gold bolt is Zap's signature.
dots(3, 8, ['..A..','.CBC.','ABHBA','.CBC.','..A..'],
     {'A': '#FF9A14','B':'#FFD349','H':'#FFF4AD','C':'#A34105'})
dots(10, 4, ['X'], {'X': '#96F9FF'})
dots(45, 0, ['.....XXXX',
            '....XXXX.',
            '...XXXX..',
            '..XXXX...',
            '.XXXXXXXX',
            '.XXXXXXX.',
            '....XXX..',
            '...XXX...',
            '..XXX....',
            '.XX......',
            'XX.......',
            'X........'], {'X':['#FFE020','#FFA503','#FF5B04']})

# Soft blue sleeves behind the computer.
for y,a in enumerate([14,11,9,8,7,6,5,5,5,5,6,7,9],33):
    line(y, a, 55-a, '#16378F' if y<38 else '#112273')
    twinrow(y, a, a+1, '#2064D6' if y<42 else '#1D238B')
    if y<40: twin(a,y,'#5168FF')

# Cloud. Step the contours by hand and light the crown and two lobes separately.
outline = [24,21,19,17,16,15,14,13,13,12,9,8,7,6,5,5,4,4,4,4,4,4,4,5,5,6,7,8,9,11,14,17,21]
shell = ['#11135A','#1A199D','#1831E7','#1051FF','#0A77FD','#04A6FA','#2CDFFF']
for y, l in enumerate(outline,5):
    for x in range(l,56-l):
        w = min(x,55-x)
        c = (1-((x-19)/22.5)**2-((y-8)/20)**2)
        arm = (1-((x-(8 if x<28 else 42))/10.5)**2-((y-19)/12.5)**2) if w<16 and y>13 else -2
        t = max(c, arm * (.88 if x<28 else .6))
        level = min(5, max(0, int(t*5.3+.42)))
        if w == l:
            level = 6 if x<28 and y<=22 else 4 if y<=13 else 3
        p.put(x, y, shell[level])
# Lavender rim on the right.
for y,l in enumerate(outline,5):
    if y >= 10:
        p.put(55-l,y, '#808AFF' if y<26 else '#C276FF')
    if 22<=y<33:
        p.put(54-l,y,'#6E43F4')
    if y>=27:
        p.put(l,y,'#318EFF')
        p.put(l+1,y,'#1A3FC0')
for y,a,b in [(5,24,31),(6,21,23),(7,19,20),(8,17,18),(9,16,16),(10,15,15),(11,14,14),
               (15,9,11),(16,8,8),(17,7,7)]:
    line(y,a,b,shell[6])
# Warm reflections from the bolt.
for y,a,b,c in [(7,35,36,'#9239FC'),(8,37,38,'#B554EC'),(9,39,39,'#FF7090'),
                (10,40,40,'#FF9473'),(11,41,41,'#FF7F80'),(12,42,42,'#D85DDF'),
                (13,42,42,'#9C45FF'),(15,44,46,'#AF50DB'),(16,47,47,'#D560E2')]:
    line(y,a,b,c)
for y,a,b in [(8,22,24),(9,19,21),(10,18,19),(12,16,16),(18,8,9),(19,7,7)]:
    line(y,a,b,'#A8F8FF')

# Inset face. A dark band at the brow, a blue reflection from below.
face = [22,18,16,14,13,12,11,11,10,10,10,10,10,10,10,11,11,12,14,16,18]
for y,l in enumerate(face,14):
    line(y,l-1,56-l,'#182086' if y<=24 else '#126AFD')
for y,l in enumerate(face,14):
    line(y,l,55-l, '#060B23' if y<29 else '#08123A' if y<31 else '#101D68')
    twin(l,y,'#0D1B53' if y<29 else '#1153BB')
for y,a,b in [(14,22,33),(15,18,21),(15,34,37),(16,16,17),(16,38,39)]:
    line(y-1,a,b,'#2036B1')
# Soft little eyes and a smile.
eye = ['.AA.','AAAA','BBBB','BBBB','CCCC','CCCC','.DD.']
for x in (18,34):
    dots(x,20,eye,{'A':'#A1FFF9','B':'#34FFF1','C':'#03E7CA','D':'#04AFDC'})
for x in (14,39):
    dots(x,27,['PPP','RRR'],{'P':'#FF638E','R':'#CB265F'})
dots(25,27,['X....X','.XXXX.'],{'X':'#29EBDF'})

# Laptop, dark glass with a narrow rim.
for y in range(33,49):
    l = 11 + (y-33)//6
    if y == 33: l = 12
    if y == 48: l = 14
    line(y, l-1, 56-l, '#06082C')
    line(y, l, 55-l, '#384BED')
    for x in range(l+1, 55-l):
        b = (x-11)*.4 + (y-33)*1.3
        p.put(x,y, '#2F3174' if b<9 else '#24235F' if b<17 else '#171754' if b<28 else '#221252')
    twin(l,y,'#7189FF' if y<40 else '#9352FF')
line(33,12,43,'#318DFF')
line(33,13,22,'#64D5FF')
line(34,13,42,'#214ABA')
line(48,14,41,'#3830BA')
line(49,7,48,'#5868FF')
line(49,22,33,'#221A7D')
line(50,8,47,'#3231BB')
line(51,10,45,'#201768')
line(49,8,14,'#9ECFFF')
line(49,42,47,'#BC83FF')

# Curled fingers at the sides of the lid.
mitt = ['....KKKKK..',
        '...BAAAABK.',
        '..BAHHHAABK',
        '.BAAAAABBCK',
        'ABBBBCCCSSK',
        'BBBCCBAABCK',
        'ABCCBBBBCK.',
        'BCCCCCSSKK.',
        '.CCCSSSKK..',
        '..SSSSKK...']
for right in [False,True]:
    dots(41 if right else 4,37,mitt,{'S':'#181389','C':'#1A33CF','B':'#1065FF',
                                    'A':'#08A0FF','H':'#60E5FF','K':off},right)

# Prompt centred on the lid.
dots(21,37,[
    'XX............',
    '.XX...........',
    '..XX..........',
    '...XX.........',
    '....XX........',
    '...XX.........',
    '..XX..........',
    '.XX....XXXXXXX',
    'XX.....XXXXXXX'],{'X':['#73F5FF','#18EAD0','#02C2C1']})

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    print(p.save(str(out / 'codex-panel.png'), pad=11))
