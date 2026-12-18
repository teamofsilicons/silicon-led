"""Island Time, a tropical lagoon at sunset drawn in LED cells.

python3 examples/tropical.py [out-dir]
./led check tropical-panel.png
./led preview tropical-panel.png
./led render tropical-panel.png --preset wide --exposure -2.10 -o tropical-lagoon-led-2880.png
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ledart import Panel, grad, mix, noise, hexrgb

W, H = 192, 96
WATER = 51
SX, SY, R = 88, 41, 12.65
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

def stroke(x0,y0,x1,y1,c):
    n=max(abs(x0-x1),abs(y0-y1),1)
    for k in range(int(n)+1):
        p.put(x0+(x1-x0)*k/n,y0+(y1-y0)*k/n,c)

def spark(x,y,outer,inner):
    p.sprite(['.X.','XoX','.X.'],x-1,y-1,{'X':outer,'o':inner})

# The sky is coolest at the zenith. A band of tangerine touches the water.
sky=['#061C50','#0D3784','#273B9D','#7630A5','#B62888','#EE3265','#FF4E3A','#FF7622','#FFA32D']
for y in range(WATER):
    for x in range(W):
        xx=x+.5-SX
        yy=y+.5-SY
        u=clamp((y+1.8-5.4*(xx/102)**2)/51)
        c=grad(sky,u)
        heat=math.exp(-1.65*((xx/58)**2+(yy/21)**2))
        c=mix(c,grad(['#CA2776','#F62B52','#FF6322','#FF9B0C','#FFC629'],(y-18)/29),heat)
        h=math.hypot(xx,yy)
        if h<R:
            c=grad(['#FFFBCE','#FFED6F','#FFCE26','#FF9F0A'],(yy+R)/(2*R))
        else:
            c=mix(c,'#FF9217',.36*math.exp(-(h-R)/7))
        p.put(x,y,c)

# Venus and the first stars.
for x,y in [(7,4),(19,8),(40,3),(51,13),(60,9),(63,3),(72,6),(87,12),(83,3),(93,7),(97,14),
            (100,5),(111,3),(118,9),(136,5),(141,14),(147,4),(155,8),(160,3),(180,11)]:
    p.put(x,y,grad(['#5061BD','#948DF2','#FFB4B3'],noise(x,y)))
spark(78,10,'#4A83D6','#C7FCFF')
p.put(122,6,'#A5D5FF')

# Billows built from overlapping, stepped ellipses. The low edge catches
# the warmth on the horizon, leaving the upper edge in purple shade.
def cloud(lo,hi,base,bumps,pal):
    for x in range(max(0,lo),min(hi+1,W)):
        top=max([1]+[r*math.sqrt(max(0,1-((x-a)/b)**2)) for a,b,r in bumps])
        height=max(1,round(top+.35*jitter(x,14)))
        for y in range(base-height+1,base+1):
            down=1-(base-y)/max(1,height-1)
            c=grad(pal,clamp(.64*down+.36*(1-(base-y)/10)))
            p.put(x,y,c)
    row(base,lo,hi,pal[-1])

lilac=['#1A298B','#452892','#852490','#F3478A']
cloud(-2,38,18,[(1,14,10),(15,7,5),(24,7,3)],lilac)
cloud(128,195,17,[(141,7,2),(154,10,5),(166,13,8),(178,8,4),(187,9,5)],lilac)
cloud(42,67,23,[(48,6,3),(55,6,5),(61,4,2)],['#6033A3','#8E3299','#D73586','#FF6970'])
cloud(99,121,14,[(111,7,2),(116,4,2)],['#462895','#6F2BA1','#962A9A','#BA418F'])
haze=['#93227A','#BC206D','#E82C55','#FF844A']
cloud(-2,56,35,[(0,18,10),(20,10,7),(27,11,5),(45,6,3)],haze)
cloud(120,192,33,[(131,7,3),(142,10,6),(151,11,11),(158,14,8),(180,16,11)],haze)
for y,a,b,c in [
    (11,4,21,'#5239A2'),(16,52,62,'#B349A4'),(17,57,65,'#DC50A5'),(19,138,152,'#D5458F'),
    (20,147,162,'#FF5994'),(20,166,171,'#FF5A87'),(21,135,144,'#E2498B'),
    (25,40,58,'#FF5B79'),(26,52,68,'#FF7D77'),(27,64,72,'#FF9868'),(24,158,180,'#F14A84'),
    (31,60,64,'#FF655A'),(32,62,77,'#FF7747'),(33,68,71,'#FF995B'),(29,112,119,'#FF6967'),
    (30,116,133,'#FF735A'),(35,110,135,'#FF8042'),(36,116,128,'#FFA24C'),
    (37,18,43,'#F63559'),(38,37,57,'#FF7350'),(40,52,71,'#FF8127'),(41,64,79,'#FC6E2A'),
    (43,97,118,'#FF7B23'),(44,106,123,'#FFA333'),(46,64,84,'#FC6E22'),(48,95,104,'#FF6A29')]:
    row(y,a,b,c)
for x,y,rows in [
    (104,19,['XX.....XX','..XX.XX..','....X....']),
    (115,22,['XX....','..X..X','...XX.']),
    (121,17,['X...X','.X.X.','..X..'])]:
    p.sprite(rows,x,y,{'X':black})

# The distant islands. Silhouettes, notched peaks, and a few sunlit faces.
def coast(outline,sea,pal,seed=3,roughness=.56):
    trace=path(outline)
    for x in range(max(0,outline[0][0]),min(outline[-1][0]+1,W)):
        roof=round(trace[x]+roughness*jitter(x,seed))
        for y in range(roof,sea+1):
            c=grad(pal,(y-roof)/max(1,sea-roof))
            p.put(x,y,c)

coast([(-1,35),(7,36),(12,41),(22,38),(31,43),(38,40),(43,42),(48,44),(51,43),(57,47),(66,48),(73,50)],
      50,['#762264','#C03960'],5)
coast([(105,50),(114,48),(121,43),(123,44),(126,41),(129,40),(133,42),(138,43),(143,38),(149,40),(153,47)],
      50,['#993366','#C93454'])
coast([(119,50),(126,47),(131,46),(134,43),(139,42),(143,37),(146,36),(149,30),(152,27),(154,28),(156,32),
       (158,36),(160,34),(162,30),(166,32),(168,34),(170,39),(172,40),(176,36),(180,35),(183,39),(187,37),(192,37)],
      50,['#302367','#542576','#732680','#96397E'],16,.7)
for col,shape in [
    ('#87316E',[(129,47),(134,43),(139,42),(143,37),(146,36),(149,30),(152,27),(151,33),(147,40),(148,43),(144,39),(141,44)]),
    ('#BF3767',[(147,36),(150,29),(152,27),(151,31)]),
    ('#3F1F69',[(153,29),(154,35),(151,40),(147,45),(152,35)]),
    ('#211750',[(154,29),(157,36),(161,43),(156,40),(155,43),(156,36)]),
    ('#742875',[(158,37),(162,30),(164,31),(161,37),(161,41)]),
    ('#322177',[(163,33),(167,37),(170,44),(165,41)]),
    ('#662A75',[(171,42),(176,36),(181,35),(177,39),(173,43)])]:
    poly(shape,col)
coast([(133,50),(139,48),(144,45),(151,45),(154,44),(161,43),(164,41),(171,42),(178,39),(184,42),(192,38)],
       50,['#191C58','#342071','#612977'],41,.74)
coast([(0,34),(10,35),(18,40),(21,41),(26,40),(32,43),(38,42),(44,46),(49,47),(54,50)],
      50,['#171548','#382062','#532072'],1,.84)

# Far indigo water to the turquoise band above the sandbar.
blue=['#191E77','#093DA0','#0079B4','#00A7AC','#02C393','#008195','#005687']
for y in range(WATER,H):
    t=(y-WATER)/(H-WATER)
    for x in range(W):
        dx=abs(x+.5-SX)
        k=clamp(t+.04*math.cos(x/19)+.055*(noise(x//9,y)-.5))
        c=grad(blue,k)
        shadow=clamp(max((x-128)/56,(55-x)/50),0,1)
        c=mix(c,'#151259',.83*shadow*clamp(1.3-t*3))
        bend=math.sin(y*1.4)*3
        gleam=math.exp(-((dx+bend)/(25+t*12))**2)
        warm=grad(['#FF4F54','#F65671','#ED4190','#D959AA','#6369C4','#396AA2'],t*1.22)
        c=mix(c,warm,gleam*.94)
        p.put(x,y,c)
# Reefs in the shallows, under ripples.
for i in range(56):
    a=rng.randint(0,185)
    y=rng.randint(60,93)
    if abs(a-SX)<24: continue
    w=rng.randint(3,17)
    for k in range(rng.randint(1,3)):
        for x in range(a,min(a+w,W)):
            p.put(x,y+k,mix(p.get(x,y+k),'#00386D',.30))
        a+=rng.randint(-5,5)
        a=max(0,a)
for i in range(285):
    x=rng.randint(0,W-1)
    y=rng.randrange(WATER+1,H)
    width=rng.randint(1,4+int((y-51)*.23))
    back=p.get(x,y)
    if rng.random()<.5:
        c=mix(back,'#061C71',rng.uniform(.11,.53))
    else:
        c=mix(back,'#FFA3AB' if abs(x-SX)<19 else '#4CFFF2',rng.uniform(.13,.49))
    row(y,x,x+width-1,c)

# Sunlit ripples are more widely spaced towards us.
for i in range(80):
    y=rng.randrange(51,85)
    x=round(rng.triangular(59,116,88))
    r=rng.randint(1,4)
    c=mix('#FF3D40','#FF8D42',rng.random())
    row(y,x-r//2,x+r//2,c)
for y,a,b in [(51,-15,14),(52,-6,10),(53,-14,11),(54,-7,10),(55,-7,8),(56,-12,5),
              (57,-8,9),(58,-5,8),(59,-10,2),(60,-3,7),(61,-5,8),(62,-8,-1),
              (63,-5,4),(65,-6,6),(66,-6,1),(68,-3,6),(70,-7,5),(72,-3,2),(74,-5,4),
              (77,-4,1),(80,1,6),(81,-4,1),(84,-5,2),(85,5,7)]:
    row(y,SX+a,SX+b-1,'#FF8210')
    if y not in (52,55,59):
        row(y,SX+a//2,SX+b//2,grad(['#FFE573','#FFD339','#FF9134','#FF9D57'],(y-51)/37))
    else:
        row(y,SX+a//2,SX-2,'#FD5527')
        row(y,SX+2,SX+b//2,'#F53F37')
for y,a,b,c in [(51,63,80,'#FF804D'),(51,98,118,'#FF6B52'),(53,52,60,'#DD5694'),
                (53,106,110,'#EF5087'),(55,65,73,'#FA835F'),(57,44,57,'#5E75D8'),
                (59,117,134,'#3D9DCF'),(57,117,120,'#D374B3')]:
    row(y,a,b,c)

# A low palm cay in front of the headlands.
def little_palm(x,y,base,root,c):
    h=base-y
    for k in range(h+1):
        t=k/h
        a=round(x+(root-x)*(t**1.44))
        row(y+k,a,a+int(k>h*.56),c)
    if h>=19:
        # Two asymmetric crowns on the point of the island.
        crown = [
            '.......XX.............',
            '........XX....XXXX....',
            '...XXX...XX..XXXXXX...',
            '..XXXXX..XX.XXX...XX..',
            '.XX..XXX..XXXX........',
            '.......XXXXXX..XXXX...',
            '....XXXXXXXXXXXX..XX..',
            '..XXXXX.XXXX.XXXX..XX.',
            '.XX..X.XX.XXX..XXX..X.',
            '.X....XXX..XX...XX....',
            '.....XXX...XXX...XX...',
            '.....XX.....XX....X...',
            '....XX......XX........',
            '....X........X........']
        p.sprite(crown,x-10,y-6,{'X':c},mirror=x>160)
    else:
        p.sprite(['..XX.....XX..','....X...XX...','.XXX.XXXX.XX.',
                  'X...XXXXX...X','..XXX.XXXX...','.XX..XX..XX..',
                  '.X...X....X..','.....X.......'], x-6,y-3,{'X':c},mirror=x<170)

def bushes(l,r,y,h,col,seed):
    local=random.Random(seed)
    x=l
    while x<r:
        radius=local.uniform(.65,1.35)*h
        for dx in range(-round(radius),round(radius)+1):
            up=round(.82*math.sqrt(max(0,radius**2-dx**2))+local.uniform(-.65,.65))
            column(x+dx,y-up,y,col)
        x+=max(1,round(radius*1.45))

deep='#07092C'
little_palm(126,39,59,136,deep)
little_palm(145,45,60,142,deep)
little_palm(179,39,60,185,deep)
little_palm(166,47,61,169,deep)
bushes(151,193,57,7,'#0B1A43',781)
bushes(138,194,58,4,'#032E40',716)
bushes(133,183,59,4,deep,718)
row(60,127,191,deep)
row(61,123,191,'#BB3457')
row(61,123,137,'#FFB95F')
row(61,157,191,'#442B64')
row(60,126,136,'#EF624D')
row(61,145,154,'#72226B')
row(61,165,190,deep)
row(62,163,191,'#131646')
row(62,136,165,'#4A2B71')
for y in range(62,71):
    for x in range(126,192):
        sy=60-round((y-61)*1.8)
        v=p.get(min(W-1,x+rng.randint(-2,2)),sy)
        if max(v)<80 and noise(x//4,y,9)>.26:
            p.put(x,y,mix(v,p.get(x,y),clamp((y-60)/11)))
for y,l,r,c in [(63,129,148,'#24529F'),(64,148,163,'#0A5B98'),(67,165,191,'#096596'),
                (68,172,180,'#0DA6AB'),(68,131,138,'#2BBED5'),(72,140,154,'#38E9CC')]:
    row(y,l,r,c)

# The beaches. A graded band of wet sand, apricot facing the sky.
shore=path([(0,60),(14,63),(26,64),(35,66),(43,70),(48,74),(53,76),(61,77),
            (70,77),(79,78),(94,82),(105,85),(111,88),(115,92),(123,94),(139,96),(162,102),(192,103)])
for x in range(W):
    edge=round(shore[x]+.34*jitter(x,83))
    for y in range(edge,H):
        t=y-edge
        distance=abs(x-SX)
        hot=math.exp(-(distance/23)**2)
        dry=grad(['#FF8945','#F7713E','#E64A38','#C12F44','#7A2059'],clamp((t-5)/18))
        c=grad(['#6352A6','#BB3982','#FC5F6D','#FF9961','#FFA752'],t/5)
        c=mix(c,dry,clamp((t-3)/3))
        c=mix(c,'#FFA837',hot*clamp(1-t*.082)*.82)
        c=mix(c,'#40104B',clamp((42-x)/32)*.78)
        p.put(x,y,c)
    if x>23 and x<106 and rng.random()>.43:
        p.put(x,edge+5+round(jitter(x,1)),'#FFB260')

# Two gently curling lines of foam with gaps that reveal the lagoon.
swell=path([(0,58),(31,60),(52,64),(61,66),(83,67),(102,70),(113,74),(124,75),(137,75),
            (147,77),(159,78),(171,82),(184,81),(191,79)])
for x in range(W):
    y=round(swell[x]+.45*jitter(x,91))
    foam=grad(['#26D3C9','#68FEED','#8DDDFF'],noise(x//5,1,4))
    if noise(x//4,0,5)>.3:
        p.put(x,y-1,mix(p.get(x,y-1),'#0A4497',.36))
        p.put(x,y,mix(foam,'#FFB381',.93*math.exp(-((x-SX)/23)**2)))
    if noise(x//3,2,7)>.72:
        p.put(x,y+1,mix(foam,'#8079B9',.31))
    if shore[x]>=96: continue
    y=round(shore[x]+.42*jitter(x,83))
    glow=math.exp(-((x-SX)/24)**2)
    c=mix('#7AF6F2','#FFDB94',glow)
    p.put(x,y-1,mix('#05BCCB','#FF9537',glow))
    p.put(x,y,mix(c,'#F74773',.28) if x%9==1 else c)
    if noise(x//3,4,18)>.39:
        p.put(x,y+1,mix('#85B9E5','#FFC4AB',glow))
    if noise(x,23,3)>.55:
        p.put(x,y-2,mix('#3DFDEA','#FFE09C',glow))
    if noise(x,22,4)>.83:
        p.put(x,y-3,mix('#56F0FA','#FFCF84',glow))
for x,y in [(112,67),(151,83),(134,73),(73,58),(61,71)]:
    spark(x,y,'#FFBB68' if abs(x-SX)<18 else '#60EEE9','#FFFDDF')
for a,b,y,c in [(123,130,84,'#0BD9CF'),(137,146,85,'#37DFD7'),(104,109,72,'#C187D0'),
                (62,70,85,'#F37553'),(66,80,89,'#EC6842'),(58,63,92,'#C63948'),
                (117,120,89,'#50D9F2'),(152,157,73,'#19F2C1'),(47,54,77,'#FFACC0')]:
    row(y,a,b,c)

# The geometry of a coconut palm. The leaves droop off an arched stem.
def curve(a,b,c,t):
    s=1-t
    return tuple(round(u*s*s+2*v*s*t+w*t*t) for u,v,w in zip(a,b,c))

def frond(base,bow,tip,width,shade=black,rim='#072A37',seed=2):
    local=random.Random(seed+tip[0]*17+tip[1])
    direction=1 if tip[0]>base[0] else -1
    length=math.dist(base,bow)+math.dist(bow,tip)
    prev=None
    used=set()
    for j in range(2*round(length)+1):
        t=j/(2*round(length))
        a=curve(base,bow,tip,t)
        if a==prev: continue
        x,y=a
        if prev: stroke(*prev,*a,shade)
        prev=a
        # A soft central fold and tapered leaflets on either side.
        vx,vy=[(1-t)*(v-u)+t*(w-v) for u,v,w in zip(base,bow,tip)]
        norm=max(.001,math.hypot(vx,vy))
        tx,ty=vx/norm,vy/norm
        nx,ny=-ty*direction,tx*direction
        r=(.74 if base[0]==39 else .87)*width*math.sin(math.pi*t)**.82
        stroke(x,y,round(x+r*nx*.36),round(y+r*ny*.36),shade)
        if .04<t<.97 and (x,y) not in used:
            used.add((x,y))
            depth=r*local.uniform(.8,1.26)
            if local.random()<.26: depth*=.46
            endx=round(x+depth*(nx*.66+tx*.44))
            endy=round(y+depth*(ny*.59+ty*.3+.45))
            stroke(x,y,endx,endy,shade)
            if j%4==1:
                stroke(x,y,x+round(tx*r*.3-nx*r*.27),y+round(ty*r*.3-ny*r*.27),shade)
            if local.random()>.82:
                p.put(x,y,rim)

def trunk(root,bow,crown,r):
    for i in range(130):
        t=i/129
        x,y=curve(root,bow,crown,t)
        w=max(1,round(r*(.98-.68*t)))
        row(y,x-w,x+w,black)
        p.put(x+w,y,'#711934' if i%14<11 else '#2B0C38')
        if i%17<5:
            row(y,x,x+w-1,'#1B0A2A')

def palm():
    # Long purple shadow across the beach.
    poly([(6,78),(21,80),(68,94),(91,96),(52,96),(4,90)],'#782052')
    trunk((11,85),(39,44),(39,23),4.2)
    for i,(bow,tip,d) in enumerate([
        ((25,3),(8,14),4.8),
        ((17,8),(-1,29),5.2),
        ((17,16),(3,39),5.5),
        ((20,25),(18,47),5.1),
        ((35,5),(20,3),3.4),
        ((39,3),(53,3),3.8),
        ((53,3),(69,14),4.8),
        ((61,10),(75,27),5.1),
        ((60,18),(69,39),5.1),
        ((56,24),(55,45),4.8),
        ((46,31),(44,39),3.1)]):
        frond((39,23),bow,tip,d,black,'#092333',i+1)
    for y,a,b in [(23,35,43),(24,35,43),(25,36,42),(26,37,42),(27,37,40)]:
        row(y,a,b,black)
    p.put(42,26,'#751D32')
    p.put(42,27,'#39112D')

# The near headland shades the left end of the beach.
for y in range(54,86):
    for x in range(40):
        t=.84*clamp((39-x)/31)
        p.put(x,y,mix(p.get(x,y),'#161045',t**1.2))
bushes(0,10,54,8,'#081135',33)
bushes(0,14,56,4,'#05072B',23)
row(57,0,20,'#0C123B')
row(58,0,17,'#113674')
# A few glints in the wet sand.
for x,y,length,c in [(77,83,5,'#FFB55B'),(88,87,8,'#FFB049'),(93,90,5,'#FF9457'),
                     (82,92,3,'#FF8552'),(50,85,4,'#CC3745'),(33,74,3,'#FF7352')]:
    row(y,x,x+length,c)
palm()
# A few fronds enter from outside the upper right corner.
for i,(bend,tip,w) in enumerate([((159,-4),(143,10),5.5),((165,2),(151,20),5.8),
                                ((168,6),(166,25),5.3),((177,9),(180,27),5.9),
                                ((190,9),(195,22),4.2)]):
    frond((196,-3),bend,tip,w,black,'#073143',i+5)

# Near foliage. Large blade-shaped leaves nearest us, cool rims against the water.
def leaf(root,tip,bend,width,shade,edge):
    u,v=root
    x,y=tip
    ctrl=((u+x)*.5+bend[0], (v+y)*.5+bend[1])
    norm=math.hypot(u-x,v-y)
    nx,ny=(y-v)/norm,(u-x)/norm
    if ny>0: nx,ny=-nx,-ny
    prev=None
    for j in range(49):
        t=j/48
        a,b=curve(root,ctrl,tip,t)
        r=width*math.sin(math.pi*t)**.85
        a1,b1=round(a+nx*r),round(b+ny*r)
        a2,b2=round(a-nx*r),round(b-ny*r)
        stroke(a1,b1,a2,b2,shade)
        if t>.45 and edge!=shade: p.put(a1,b1,edge)
        prev=(a,b)

def fan(x,y,blades,index=0):
    pal=[(black,'#064044'),('#04112F','#00605D'),('#041A35','#00536C'),
         (black,'#082D3F'),('#031A28','#007867')]
    for i,(a,b,w) in enumerate(blades):
        c,d=pal[(i+index)%len(pal)]
        leaf((x,y),(a,b),((a-x)*-.14,-abs(a-x)*.20),w,c,d)

# Fronds and sea grapes on the dune.
poly([(0,65),(7,73),(16,78),(27,84),(36,90),(55,96),(0,96)],black)
poly([(142,96),(159,91),(171,90),(184,82),(192,76),(192,96)],black)
fan(4,83,[(0,55,2),(6,59,2),(15,65,1.7),(21,70,1.7),(15,77,2)],2)
fan(12,91,[(1,65,2),(16,73,2),(32,74,2),(25,81,2),(32,84,1.7)],1)
fan(31,96,[(18,77,2.5),(31,80,1.7),(40,80,2),(48,85,2),(43,89,1.8)])
fan(41,98,[(40,88,1),(54,87,1.3),(60,92,1.1),(54,96,1)])
fan(2,98,[(5,79,3),(20,85,2.5),(26,93,3)],3)
fan(185,93,[(164,84,2.4),(169,74,2.1),(172,68,1.6),(180,70,2.2),(189,61,2.5),(193,73,3)],2)
fan(166,96,[(144,93,1.2),(139,86,1.8),(149,84,2.2),(155,80,1.4),(159,85,1.8),(166,76,1.6),(173,84,2)],1)
fan(180,99,[(157,96,2),(160,89,2.3),(165,85,1.6),(173,84,1.5),(189,77,1.7),(193,84,2.7)],4)
bushes(0,24,95,3,black,826)
bushes(180,192,95,4,black,424)

# Hibiscus, one flower at a time.
bloom=['...RR...','..RPP..Y','PRRRR.Y.','RRAATYRR','.RTYTRAP','.RRRRRR.',
       'RAARPR..','.RR.P...']
petals={'R':'#E01541','A':'#FF431A','T':'#941237','P':'#FF4484','Y':'#FFBE28'}
p.sprite(bloom,19,81,petals)
p.sprite(bloom,172,83,petals,True)
p.sprite(['..H..','XAX.H','.XYY.','HXXA.','.XH..'],7,74,{'H':'#FB664B','Y':'#FDE152','X':'#F4300C','A':'#C41339'})
p.sprite(['..A..','.XAX.','AXYXX','.AAH.','..A..'],32,89,{'H':'#FD5545','Y':'#FFBB02','X':'#ED2020','A':'#CE0848'})
p.sprite(['.XX.','XXYX','.XXH','..X.'],184,78,{'H':'#FA4566','Y':'#FDC70A','X':'#DC0F35'})

def framed():
    board=Panel(200,100)
    board.img.paste(p.img,(4,2))
    return board

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    out.mkdir(parents=True, exist_ok=True)
    print(framed().save(str(out / 'tropical-panel.png'), preview=False))
