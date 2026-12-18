"""Afterglow, an 18:9 mountain landscape drawn in LED cells.

python3 examples/alpine.py [out-dir]
./led check alpine-panel.png
./led preview alpine-panel.png
./led render alpine-panel.png --preset wide --exposure -1.95 -o alpine-lake-led-2880.png
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel, grad, mix, noise, hexrgb

W, H = 192, 96
WATER = 57
SX, SY, R = 116, 38, 11.25
p = Panel(W,H)
black = (0,0,0)
rng = random.Random(382)
def clamp(v, a=0., b=1.):
    return min(b, max(a,v))

def row(y, x0, x1, col):
    for x in range(max(0,int(x0)),min(W, int(x1)+1)):
        p.put(x,y,col)

def column(x, y0, y1, col):
    for y in range(max(0,int(y0)), min(H,int(y1)+1)):
        p.put(x,y,col)

def path(knots):
    result = [knots[0][1]]*W
    for (x,y),(x2,y2) in zip(knots,knots[1:]):
        for xx in range(max(0,x), min(W,x2)):
            result[xx] = y+(y2-y)*(xx-x)/(x2-x)
    for xx in range(max(0,knots[-1][0]),W):
        result[xx] = knots[-1][1]
    return result

def poly(vertices,col):
    for y in range(min(q[1] for q in vertices),max(q[1] for q in vertices)+1):
        cy=y+.5
        xs=sorted(x+(b-x)*(cy-z)/(c-z) for (x,z),(b,c) in zip(vertices,vertices[1:]+vertices[:1]) if (z>cy)!=(c>cy))
        for left,right in zip(xs[::2],xs[1::2]):
            row(y, math.ceil(left-.5), math.floor(right-.5), col)

def bead(x,y,c):
    p.put(x,y,c)

def jitter(x,seed):
    return (noise(x,0,seed)-.5)*1.3+(noise(x//3,0,seed+8)-.5)*.7

# Sky from late blue hour to a narrow, hot horizon.
sky = ['#070B29','#0A1856','#292578','#763787','#AE276C','#D83C58','#EE4528','#F98422','#FDA336']
warm = ['#D13864','#EB3841','#FA6020','#FF8F17','#FFAF23']
for y in range(WATER):
    for x in range(W):
        xx=x+.5-SX
        yy=y+.5-SY
        u=clamp((y+3.3-7*(xx/126)**2)/54)
        a=grad(sky,u)
        heat=math.exp(-1.8*((xx/54)**2+(yy/25)**2))
        a=mix(a,grad(warm,clamp((y-18)/30)),heat)
        if (xx*xx + yy*yy)<R*R:
            a=grad(['#FFF9B8','#FFED67','#FFC227','#FF9417'], (yy+R)/(2*R))
        else:
            a=mix(a,'#FFAA17',.56*math.exp(-(xx*xx+yy*yy)/300))
        p.put(x,y,a)

# First stars. Only one bright enough to throw a diffraction cross.
for n in range(55):
    x=rng.randrange(1,W-1)
    y=rng.randrange(0,20)
    if 8<x<186 and 2<=y<18 and not (x<56 and y>11):
        c=grad(['#304480','#5776BE','#A9ACFB'], (1.-y/23)*rng.uniform(.3,1))
        if sum(c)>sum(p.get(x,y))+28 and abs(x-174)>2 and abs(x-74)>1:
            bead(x,y,c)
for x,y,v in [(22,9,'#A8D9FF'),(57,4,'#82C3FF'),(89,11,'#F5BE8D'),(153,10,'#FFB4C5'),
              (131,4,'#8AC4EB'),(174,5,'#B482CC'),(113,7,'#ACBAFD')]:
    bead(x,y,v)
p.sprite(['.x.','xox','.x.'],73,8,{'x':'#639CFB','o':'#FCF6E2'})

# Flat sunset clouds, with the sun catching the lower edges.
def cloud(x,y, strips, pal):
    for dy,items in enumerate(strips):
        for a,b,idx in items:
            row(y+dy, x+a,x+b,pal[idx])

haze = ['#422579','#712F89','#A73D85','#E05276','#FF8560']
cloud(0,9,[
    [(0,5,0),(10,17,0)], [(2,22,0)], [(0,27,0),(30,31,1)],
    [(0,20,1),(21,35,1)], [(7,25,2),(26,42,2),(49,52,2)],
    [(0,11,2),(16,31,3),(35,39,3)]],haze)
cloud(140,9,[
    [(37,48,0)],[(31,51,0)],[(28,51,0)],[(14,18,0),(23,51,0)],
    [(10,51,1)],[(4,28,1),(33,46,1)],[(0,21,2),(32,35,2)],
    [(8,28,3)]],haze)
pink=['#803078','#B93678','#DA3C6E','#F66565','#FF9E67']
cloud(54,17,[[(5,11,0)],[(0,16,0)],[(4,16,1),(18,19,1)],
             [(3,23,2)],[(10,13,3),(17,24,3)]], pink)
cloud(123,22,[[(26,39,0)],[(21,45,0)],[(11,16,0),(18,49,1)],
           [(7,38,2)],[(0,4,2),(8,24,3),(28,32,2)],[(12,23,4)]],pink)
for y,l,r,c in [(23,57,66,'#F64B6C'),(25,58,71,'#FF816E'),(26,77,80,'#FF8869'),
                (29,86,98,'#FA795C'),(30,90,93,'#FAA05D'),(32,77,92,'#FF896A'),(33,81,87,'#FFA357'),
                (35,126,137,'#FFAA38'),(37,134,144,'#FF6A39'),(42,89,109,'#FA802B'),
                (44,120,134,'#FF9224'),(44,122,127,'#FF7A14')]:
    row(y,l,r,c)

# Low distant peaks, beyond the lake.
def ridge(points, palette, bottom, seed=5, rough=.6, glow=0):
    trace=path(points)
    for x,top in enumerate(trace):
        y0=round(top+rough*jitter(x,seed))
        for y in range(y0,bottom):
            c=grad(palette,(y-y0)/max(1,bottom-y0))
            if glow:
                c=mix(c,'#FC6741', glow*math.exp(-((x-SX)/19)**2))
            p.put(x,y,c)
ridge([(35,44),(60,31),(69,38),(78,35),(80,36),(86,35),(94,39),(97,38),(101,42),(102,41),(106,45),
       (112,45),(114,46),(118,45),(121,44),(124,45),(131,39),(134,41),(142,34),(144,36),(150,36),(161,30),(184,46)],
      ['#962D66','#F45A60'], WATER,25,.65,.66)
ridge([(23,40),(53,31),(74,42),(79,39),(88,44),(93,43),(103,48),(109,49),(124,47),(130,42),
        (134,43),(142,39),(162,32),(192,38)], ['#713774','#D1618E'],WATER,2,.8,.57)

# Broken ridgelines. Snow on the faces turned towards the sun.
crest=[(-1,25),(4,27),(10,26),(16,31),(22,27),(27,29),(32,24),(35,26),(38,24),(42,20),
       (44,20),(47,16),(48,17),(52,24),(54,25),(57,29),(61,26),(63,27),(66,24),(70,30),
       (74,32),(79,37),(82,36),(87,41),(92,42),(95,45),(102,48),(109,50),(110,51),(117,53),
       (125,51),(130,49),(135,49),(139,45),(143,40),(146,42),(151,34),(153,36),
       (157,32),(160,32),(165,26),(167,26),(170,30),(173,32),(177,30),(179,29),(185,35),(189,31),(192,32)]
ridge(crest, ['#102267','#323289','#5B55AC','#BD4E99'],WATER,8,.5,.2)
# Ridges facing right, with couloirs in shadow.
blue='#333080'
violet='#534196'
lavender='#8550A5'
rose='#CE5685'
coral='#FE7260'
apricot='#FFAA74'
for c,points in [
    (blue,[(47,16),(44,27),(37,31),(40,30),(34,37),(41,34),(38,40),(52,44),(48,32),(50,30)]),
    (violet,[(47,16),(48,17),(52,24),(54,25),(57,29),(64,40),(55,35),(54,37),(49,30),(48,32),(45,28)]),
    (lavender,[(47,16),(50,21),(52,24),(54,25),(57,29),(56,32),(50,26),(52,31),(48,26),(47,21),(45,25)]),
    (rose,[(47,16),(48,17),(52,24),(54,25),(58,31),(50,25),(49,23),(49,26),(47,21),(46,24)]),
    (violet,[(42,20),(44,20),(39,27),(36,28),(31,34),(33,29),(31,33),(29,34),(32,24),(35,26),(38,24)]),
    (blue,[(35,26),(32,32),(28,34),(32,28),(32,25)]),
    (violet,[(66,24),(70,30),(74,32),(79,37),(82,36),(87,41),(93,43),(98,47),(81,42),(71,36),(74,41),(65,34),(63,37)]),
    (lavender,[(66,24),(70,30),(74,32),(79,37),(71,33),(70,34),(67,30),(65,33)]),
    (rose,[(66,24),(70,30),(74,32),(77,35),(70,32),(66,29)]),
    (lavender,[(61,26),(63,27),(60,30),(58,35),(58,29)]),
    (blue,[(165,26),(167,26),(170,30),(174,33),(178,37),(175,36),(178,41),(167,34),(171,40),(164,36)]),
    (violet,[(167,26),(165,34),(160,39),(164,37),(160,42),(147,48),(138,46),(143,40),(147,40),(151,35),
             (153,36),(157,32),(160,32),(165,26)]),
    (lavender,[(166,26),(163,31),(162,34),(156,39),(156,36),(150,42),(153,36),(157,32),(160,32),(165,26)]),
    (rose,[(166,26),(162,32),(158,33),(157,35),(153,36),(157,32),(160,32),(165,26)]),
    (violet,[(179,29),(178,34),(174,38),(174,35),(170,37),(173,32),(177,30)]),
    (rose,[(179,29),(177,33),(174,33),(171,35),(173,32),(177,30)])]:
    poly(points,c)

# Snow follows the high spurs. Rows painted by hand.
def snow(x,y,strokes):
    p.sprite(strokes,x,y,{'S':'#5754B4','B':'#787BDB','P':'#B589DD','G':apricot,'R':coral,'M':rose})
snow(36,16,[
    '...........G',
    '..........BPG',
    '..........BPGG',
    '.........BSPGG',
    '......SSBSS.PRGR',
    '.....SSS..P..PGR',
    '....SB...S...GRRG',
    '...SS...S....MR.R',
    '..S............M.RR',
    '.................MRR',
    '...................R'])
# Shade in the bent rock spurs lower down the mountain.
poly([(44,26),(42,33),(36,39),(40,32),(38,32)],'#242676')
poly([(48,27),(49,34),(51,39),(47,35),(46,31)],'#493CAA')
poly([(51,28),(60,36),(57,35),(61,40),(56,37)],'#9054BC')
poly([(54,29),(56,30),(62,36),(58,34)],'#AB509F')
poly([(42,21),(39,29),(34,34),(39,26)],'#5456BC')
poly([(65,30),(61,38),(60,39),(64,31)],'#453B91')
poly([(63,32),(64,35),(62,40),(61,40)],'#263081')
poly([(158,35),(149,45),(153,38)],'#875FBA')
poly([(159,36),(158,41),(151,44)],'#5746A1')
poly([(163,34),(167,41),(162,38)],'#2F2980')
poly([(165,26),(162,38),(159,42),(161,37)],'#5140A0')
poly([(167,27),(171,32),(168,31),(171,36),(167,32)],'#5256B7')
poly([(150,35),(148,42),(141,46)],'#6549A6')
snow(40,23,['...B...SP..G','.BS.....P..R','S......P..RRR','........S....R','.......S....MRR','...........M..R','...............MR','................M'])
snow(28,24,['....B','...SSR','..S..MR'])
snow(60,24,['......G','.....BGG','..B.S.RR','..P...MRR','.......RMR','.........RR'])
snow(156,26,['.........GG','........GGRB','.......RRMSSS','......RR...S.S','.....RR.M....S',
             '.....M........S','.RRRR','RR.M'])
# Summit highlights and a few distant crags.
snow(149,33,['..G','.PRR','R..SS'])
snow(164,28,['...B','M..PB','M.S.SS','..S...B','..S.....S'])
snow(63,28,['..BRP','....R','.....RG','...M...R','....M....MRR','.....M.....R'])
p.put(73,31,'#BE477F')
# Last light on two banks of hazy foothills.
ridge([(0,32),(15,34),(24,40),(32,37),(44,43),(51,45),(57,39),(59,39),(65,43),(70,42),
       (78,46),(84,46),(94,50),(109,53),(122,53),(130,50),(140,48),(145,45),(153,44),
       (163,40),(175,43),(192,38)], ['#181D68','#3A3388','#6966AC'],WATER,4,.6,.25)
ridge([(0,37),(12,42),(28,43),(39,44),(45,48),(54,48),(61,46),(66,48),(73,49),(80,50),
        (84,51),(91,52),(98,54),(109,55),(123,55),(136,52),(148,51),(156,46),
        (165,44),(173,46),(181,43),(192,41)], ['#151748','#2A337B','#585598'],WATER,33,.6,.18)

# A small flock, just above the warm band.
p.sprite(['XX.....XX','..X...X..','...X.X...','....X....'],84,16,{'X':black})
p.sprite(['......X','XX..XX.','..XX...'],95,20,{'X':black})
p.sprite(['X...X','.X.X.','..X..'],103,14,{'X':black})

# Reflections from the high skyline. Ripples break the contours into short
# horizontal facets. A little of the lake's own blue shows through.
for y in range(WATER,H):
    d=y-WATER
    t=d/(H-WATER-1)
    x=0
    while x<W:
        dx=round(rng.uniform(-1,1)*(1+6*t))
        dy=round(rng.uniform(-1,1)*(1+2.3*t))
        span=rng.randint(1,3+round(5*t))
        dest=round(WATER-1-d*.95+dy)
        for i in range(x,min(x+span,W)):
            sx=max(0,min(W-1,i+dx))
            sky_y=max(0,min(WATER-1,dest))
            reflected=p.get(sx,sky_y)
            dist=abs(i-SX+.5)
            tint=grad(['#784DAD','#363BA4','#1342AA','#0B65B9','#067EBC'],t)
            col=mix(reflected,tint,.25+.38*t)
            sparkle=math.exp(-((dist+dx)/(17+17*t))**2)
            sunwater=grad(['#F14C52','#ED4433','#B02D74','#6337A9','#1837A1'],t)
            col=mix(col,sunwater,.78*sparkle)
            col=mix(col,'#111D7F',clamp((abs(i-100)-58)/100)*.62)
            p.put(i,y,col)
        x+=span

# Horizontal skips of cool light in front and pink towards the horizon.
for i in range(260):
    y=rng.randrange(WATER+1,H)
    x=rng.randrange(W)
    d=(y-WATER)/(H-WATER)
    length=rng.randint(1, 4+int(11*d))
    inv=rng.random()
    c=p.get(x,y)
    if inv<.5:
        c=mix(c, '#081546',rng.uniform(.23,.64))
    else:
        c=mix(c, '#CC7DDE' if d<.4 or abs(x-SX)<27 else '#1DAAFF',rng.uniform(.22,.62))
    row(y,x,x+length-1,c)
for i in range(36):
    y=rng.randrange(WATER,H-1)
    t=(y-WATER)/(H-WATER)
    x=round(rng.triangular(SX-39,SX+39,SX))
    n=rng.randint(1,3+int(t*7))
    c=mix('#FF945A','#ED4781', t+rng.uniform(-.3,.2) if t>.4 else t)
    row(y,x-n//2,x+n//2,c)

# A path of sun-glitter, with irregular breaks between the wavelets.
glints = [(57,-17,14),(58,-8,9),(59,-13,6),(60,-6,8),(61,-9,10),(62,-4,2),(63,-11,8),
          (64,-6,6),(65,-1,7),(66,-8,3),(67,-3,6),(68,-4,0),(69,-7,4),(71,-2,10),
          (72,-4,1),(73,-7,4),(75,-5,1),(76,-3,7),(78,-7,-1),(80,1,6),(81,-6,-2),
          (83,-3,2),(85,1,5),(88,-3,2),(90,-6,0),(94,-3,0)]
for i,(y,a,b) in enumerate(glints):
    t=(y-WATER)/(H-WATER)
    row(y,SX+a,SX+b-1,grad(['#FFA629','#FF7215','#FF5525','#FF5252'],t))
    if i%3!=2:
        k=rng.randrange(0,3)
        row(y,SX+a//2+k-1,SX+b//2+k-1,grad(['#FFE67A','#FFCF45','#FFAB20','#FF8734'],t))
for i in range(48):
    y=rng.randrange(WATER,H)
    x=SX+(1 if rng.random()>.5 else -1)*rng.randrange(4,15)
    n=rng.randrange(1,5 if y<70 else 4)
    if rng.random()<1.1-(y-WATER)/44:
        row(y,x,x+n-1, rng.choice(['#FF7531','#FFB335','#FFAD50','#FF594D']))
row(57,89,98,'#B669BA')
row(57,132,141,'#BE5685')
row(59,93,99,'#D94D99')

def pine(cx,base,h,c,lit=None,spread=.19,seed=1):
    """Irregular tiers of descending branches with tiny bits of sky in between."""
    local=random.Random(seed+700*h+cx)
    top=base-h+1
    trunk=(h-2)//40
    for k in range(max(0,h)):
        rad=round(max(0,trunk)*min(1,k/h*1.55))
        row(k+top,cx-rad,cx+rad,c)
    if h<5:
        if h>2: row(base,cx-1,cx+1,c)
        return
    if h<10:
        for dy in range(2,h-1):
            if dy%3!=1 or dy>h-4:
                r=max(1,round(dy*spread))
                row(top+dy,cx-r,cx+r,c)
        return
    if h>=50:
        # Each side of the two tall firs has its own broken outline. Each
        # list gives the outer span at the successive tiers of boughs.
        L=[0,0,1,1,2,0,1,2,3,1,2,3,4,1,2,3,4,5,2,2,4,5,7,3,3,4,
           6,7,8,3,5,6,7,8,10,7,4,5,8,9,10,8,7,4,8,9,12,11,6,5,9,10,11,13,11,9]
        R=[0,0,1,2,1,1,2,3,1,1,2,3,4,1,3,4,5,2,3,4,5,6,3,3,5,6,
           8,7,3,4,5,7,8,9,6,4,7,9,10,9,7,5,8,8,10,12,10,7,6,8,11,12,10,13,10,7]
        for sign,branch in zip((-1,1), (L,R) if cx<SX else (R,L)):
            for dy,r in enumerate(branch):
                if dy>h-4: break
                w=round(r*h/70)
                for j in range(1,w+1):
                    p.put(cx+sign*j,top+dy,c)
                if r>=4 and r>branch[dy-1] and r>=branch[dy+1]:
                    if dy>19: p.put(cx+sign*(w-1),top+dy-1,c)
                    if dy%2==0 and dy>19:
                        p.put(cx+sign*w,top+dy+1,c)
                    if lit and sign==(-1 if cx>SX else 1) and dy>16:
                        p.put(cx+sign*w,top+dy-1,lit)
        return
    # Boughs are in pairs. Successive tiers droop further as they spread.
    k=2
    while k < h*.82:
        u=k/h
        width=max(1,round(h*spread*u**.8))
        for sign in (-1,1):
            length=max(1,round(width*local.uniform(.84,1.13)))
            drop=max(1,round(length*local.uniform(.49,.86)))
            sy=top+k+local.choice([0,0,1])
            for n in range(1,length+1):
                v=n/length
                z=cx+sign*n
                y=sy+int(v*drop) + local.choice([-1,0,0,0,0,0])*(length>=3 and n<length)
                thick=round((1-v)*(.9*drop+2.3))
                column(z,y,y+thick,c)
                if v>.4 and n<length and local.random()>.5:
                    p.put(z,y-1,c)
                if (n==length and length>3) or (n>1 and local.random()<.18):
                    p.put(z,y+thick+1,c)
                if lit and sign==(-1 if cx>SX else 1) and n==length and local.random()>.42:
                    p.put(z,y,lit)
        k+=2+math.floor(width*.35)+local.choice([0,0,1])
    # Crown of the middle-distance trees.
    for dy in (2,3,5,6,8,9):
        if dy<h-2:
            span=1+int(dy>=5 and dy%3==0)+int(h>22 and dy==9)
            row(top+dy,cx-span,cx+span,c)
    p.put(cx,top-1,c)

def shore(points, base, palette, heights, start,end, seed, amount, limit):
    """An uneven forest margin and its broken reflection."""
    local=random.Random(seed)
    contour=path(points)
    trace={}
    lo=base
    for x in range(start,end+1):
        a=round(contour[x]+jitter(x,seed)*.4)
        trace[x]=a
        for y in range(a,base+1):
            c=grad(palette,(y-a)/max(1,base-a))
            p.put(x,y,c)
        if local.random()<.75:
            scale=min(1,abs(x-(end if start==0 else start))/18)
            high=round(local.uniform(*heights)*scale)
            pine(x,a+1,high,palette[0],spread=.155,seed=seed)
            lo=min(lo,a-high)
    for k in range(1,min(H-base,base-lo+1,limit)):
        for x in range(start,end+1):
            j=local.randrange(-2,3) if k>3 else local.choice([-1,0,0,0,1])
            sx=max(0,min(W-1,x+j))
            sy=base+1-round(k*1.15)
            if sx not in trace or local.random()>.97-.62*k/limit:
                continue
            c=p.get(sx,sy)
            if sy>=trace[sx] or c==hexrgb(palette[0]):
                p.put(x,base+k,mix(p.get(x,base+k),c, amount*(1-k/limit)**.65))

shore([(0,39),(13,42),(31,47),(37,46),(51,51),(65,52),(73,55),(79,55),(89,57)],57,
      ['#0B1756','#272976','#494E95'],(1,4),0,89,35,.86,14)
shore([(129,56),(138,55),(147,51),(156,52),(168,48),(178,46),(191,39)],56,
      ['#111D60','#2D387A','#3E428B'],(1,4),129,191,54,.8,11)
shore([(0,42),(21,48),(33,54),(41,56),(51,57),(55,60),(64,61),(68,63)],63,
      ['#0C194D','#102B6C','#153378'],(2,9),0,68,9,.85,18)
shore([(143,63),(149,62),(157,59),(166,58),(176,52),(191,49)],64,
      ['#13184B','#133073','#173579'],(2,8),143,191,52,.9,18)

# The closer headland and the dark pines reflected below it.
before=p.img.copy()
land=path([(136,74),(140,72),(145,71),(151,70),(154,69),(161,70),(170,68),(179,65),(191,62)])
for x in range(136,W):
    column(x,round(land[x]+.7*jitter(x,19)),74,'#060D28')
for x,height in [(140,5),(145,8),(149,16),(151,5),(153,11),(156,4),(159,6),(165,11),(168,8),
                 (171,15),(175,14),(179,16),(183,12),(188,24)]:
    pine(x,round(land[x])+1,height,'#080F2D',spread=.205,seed=17)
for x in range(136,W):
    for y in range(75,94):
        k=y-74
        sx=max(0,min(W-1,x+round(rng.randrange(-2,3)*.6)))
        sy=74-k
        if p.get(sx,sy)!=before.getpixel((sx,sy)) and rng.random()>.05+k*.018:
            p.put(x,y,mix('#050C24',p.get(x,y),.08+.73*k/20))
row(75,144,169,'#16123E')
row(76,132,145,'#9751AA')
row(77,139,153,'#54338E')
row(79,149,159,'#363C8B')
row(74,132,138,'#652680')

# Distinct groups of trees, from side to side, with the lake open between.
for x,y,h in [(0,70,41),(7,71,36),(18,76,35),(21,77,43),(28,78,26),(31,80,21),(36,80,29),
              (44,82,24),(49,83,12),(52,83,9),(161,73,13),(161,73,27),(175,73,34),(186,71,35),(190,72,41)]:
    pine(x,y,h,'#060A27',lit='#172867',spread=.187,seed=38)
for x,y,h,s in [(2,81,49,.21),(14,78,73,.218),(26,80,42,.18),(33,82,23,.19),
                (40,82,20,.188),(170,74,25,.195),(183,75,60,.192),(191,74,39,.227)]:
    pine(x,y,h,black,lit='#172161',spread=s,seed=8)

# Nearest edge. Faceted stones dip into the water, grass against the light.
ridge_pts=[(0,68),(9,70),(17,73),(22,72),(26,75),(32,76),(37,78),(42,79),(48,82),
        (52,81),(54,83),(64,85),(71,88),(79,96)]
foot=path(ridge_pts)
for x in range(82):
    y0=round(foot[x]+.65*jitter(x,4))
    column(x,y0,H-1,black)
    if x>25 and x<76:
        row(y0,x,x,'#0A1434')
for x in range(4,58):
    if rng.random()>.33:
        top=round(foot[x])-rng.randint(0,3)
        column(x,top,round(foot[x])+2,black)
        p.put(x+1,top-1,'#0B1539')
for i in range(50):
    x=rng.randrange(3,70)
    y=round(foot[x])+rng.randrange(1,9)
    row(y,x,x+rng.randint(0,3),rng.choice(['#080D23','#0E1740','#0D1937']))
def stone(x,y,r,h,edge='#334492',shade='#0A133F'):
    poly([(x-r-1,y+1),(x-r,y-1),(x-r//2,y-h),(x+r//3,y-h),(x+r,y),(x+r,y+1)],shade)
    row(y-h,x-r//2,x+r//3,edge)
    row(y+1,x-r-1,x+r,black)
    row(y+2,x-r-2,x+r+2,shade)
stone(59,86,7,3,'#26306E')
stone(74,88,5,2,'#464396')
stone(90,92,3,1,'#5F599D')
stone(168,87,7,3)
stone(157,88,3,1)
stone(179,84,8,4)
near=path([(141,95),(151,93),(156,94),(165,91),(178,88),(182,82),(191,78)])
for x in range(141,W):
    column(x,round(near[x]+jitter(x,27)),95,black)
for x,y,h,side in [(58,84,5,1),(57,84,3,-1),(45,82,4,1),(48,82,5,-1),(42,80,3,-1),
                (30,80,6,1),(178,90,6,-1),(175,90,4,-1),(182,84,6,1),(172,91,3,-1)]:
    for k in range(h):
        z=x+side*round((k/h)**1.7*h*.63)
        row(y-k,z,z+1 if k<h/2 else z,black)
for x in range(158,W):
    if rng.random()>.22:
        y0=round(near[x]+jitter(x,11))
        column(x,y0-rng.randint(1,5),y0+2,black)
for x,y,r in [(67,89,6),(68,90,8),(81,90,3),(84,94,11),(130,88,5),(135,89,8),(151,87,4)]:
    row(y,x,x+r,'#283473')
# A few reflected flecks of evening light.
for x,y,c in [(11,71,'#FF9E31'),(27,67,'#E75C1D'),(23,75,'#FF6724'),(38,81,'#FAA936'),
              (17,80,'#6E58BD'),(41,77,'#CD4B19'),(177,62,'#EA6D24'),(187,78,'#FF7A22')]:
    p.put(x,y,c)

# The border is part of the physical panel. Keep the overall ratio at 2:1.
def framed():
    out=Panel(200,100)
    out.img.paste(p.img,(4,2))
    return out

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    print(framed().save(str(out / 'alpine-panel.png'), preview=False))
