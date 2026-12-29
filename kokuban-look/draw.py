#!/usr/bin/env python3
# 黒板の落書きと囲みを描いて hooks/art.ts に書き出す。絵や色を変えたら `python3 draw.py` をやり直す(標準ライブラリだけ)
import json,math,pathlib,random,re

BOARD='#20262b'
WH,YE,PK,BL,GR='#f6f3e8','#f4d35e','#f5a3b5','#93d0f0','#a9dc9c'

# ---- 字の骨組み(アメリカの小学校で習う活字体)
O='M20 30a10 10 0 1 0-20 0a10 10 0 1 0 20 0'
F={'a':(O+'M20 20V40',20),'b':('M0 0V40M0 30a10 10 0 1 1 20 0a10 10 0 1 1-20 0',20),'c':('M18 24A10 10 0 1 0 18 36',18),
'd':(O+'M20 0V40',20),'e':('M0 30H20A10 10 0 1 0 17 37',20),'f':('M15 4A6.5 7 0 0 0 5 9V40M0 20H12',13),'g':(O+'M20 20V46A9.5 9 0 0 1 3 50',20),
'h':('M0 0V40M0 30A9 10 0 0 1 18 30V40',18),'i':('M0 20V40M0 11v1',0),'j':('M6 20V47A6 7 0 0 1-4 51M6 11v1',6),'k':('M0 0V40M14 20L0 31L15 40',15),
'l':('M0 0V40',0),'m':('M0 20V40M0 28A7.5 8 0 0 1 15 28V40M15 28A7.5 8 0 0 1 30 28V40',30),'n':('M0 20V40M0 29A9 9 0 0 1 18 29V40',18),'o':(O,20),
'p':('M0 20V56M0 30a10 10 0 1 1 20 0a10 10 0 1 1-20 0',20),'q':(O+'M20 20V56l4-5',22),'r':('M0 20V40M0 29A9 9 0 0 1 13 22',13),
's':('M14 23.5C11 18.5 1 19 1 25C1 31 15 29 15 35C15 41 3 42 0 36',15),'t':('M5 6V40M0 20H11',11),'u':('M0 20V31A9 9 0 0 0 18 31M18 20V40',18),
'v':('M0 20L8 40L16 20',16),'w':('M0 20L6 40L12 20L18 40L24 20',24),'x':('M0 20L15 40M15 20L0 40',15),'y':('M0 20L8 40M17 20L3 56',17),'z':('M0 20H15L0 40H15',15),
'A':('M0 40L14 0L28 40M5 26H23',28),'B':('M0 0V40M0 0H10A10 10 0 0 1 10 20H0M10 20H12A10 10 0 0 1 12 40H0',22),'C':('M35 7A20 20 0 1 0 35 33',35),
'D':('M0 0V40M0 0H6A20 20 0 0 1 6 40H0',26),'E':('M20 0H0V40H20M0 20H16',20),'F':('M20 0H0V40M0 20H16',20),'G':('M35 7A20 20 0 1 0 40 20H24',40),
'H':('M0 0V40M24 0V40M0 20H24',24),'I':('M7 0V40M0 0H14M0 40H14',14),'J':('M16 0V30A8 10 0 0 1 0 30',16),'K':('M0 0V40M20 0L0 22L22 40',22),'L':('M0 0V40H18',18),
'M':('M0 40V0L15 28L30 0V40',30),'N':('M0 40V0L24 40V0',24),'O':('M40 20a20 20 0 1 0-40 0a20 20 0 1 0 40 0',40),'P':('M0 40V0H10A11 11 0 0 1 10 22H0',21),
'Q':('M40 20a20 20 0 1 0-40 0a20 20 0 1 0 40 0M26 28L40 42',40),'R':('M0 40V0H10A11 11 0 0 1 10 22H0M10 22L22 40',22),
'S':('M23 7C19-3 1-2 1 10C1 21 25 18 25 30C25 42 4 44 0 32',25),'T':('M0 0H26M13 0V40',26),'U':('M0 0V27A12 13 0 0 0 24 27V0',24),'V':('M0 0L14 40L28 0',28),
'W':('M0 0L10 40L20 0L30 40L40 0',40),'X':('M0 0L24 40M24 0L0 40',24),'Y':('M0 0L12 20L24 0M12 20V40',24),'Z':('M0 0H24L0 40H24',24),
'0':('M20 20A10 20 0 1 0 0 20A10 20 0 1 0 20 20',20),'1':('M0 6L6 0V40',6),'2':('M1 9A10 10 0 1 1 18 16L0 40H20',20),'3':('M1 4A10 9.5 0 1 1 9 19A11 10.5 0 1 1 0 34',20),
'4':('M14 0L0 27H22M16 14V40',22),'5':('M18 0H3L1 17A11.5 12 0 1 1 0 34',20)}

# ---- 落書き集。並べるのは下の Board で選んだものだけ
R=random.Random(1999)
n=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.').replace('-0','0') if abs(v)<.05 else f'{v:.1f}'.rstrip('0').rstrip('.')
def J(p,j):return (p[0]+R.uniform(-j,j),p[1]+R.uniform(-j,j))
def curve(pts,j=1.2,closed=False):
    "点をなめらかに結ぶ。閉じた形は少し行き過ぎて、描き始めとずれる"
    p=[J(q,j) for q in pts]
    if closed:p+= [J(pts[0],j*1.8),J(pts[1],j*1.8)]
    q=[p[0]]+p+[p[-1]];d=f'M{n(p[0][0])} {n(p[0][1])}'
    for i in range(1,len(q)-2):
        a,b,c,e=q[i-1:i+3]
        d+='C'+' '.join(n(v) for v in(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6,c[0],c[1]))
    return d
def poly(pts,j=1.5,closed=False):
    "直線のつもりで引いた、少し曲がった線"
    p=[J(q,j) for q in pts]
    if closed:p.append(J(pts[0],j*1.6))
    d=f'M{n(p[0][0])} {n(p[0][1])}'
    for a,b in zip(p,p[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);m=J(((a[0]+b[0])/2,(a[1]+b[1])/2),min(3,L*.035));d+=f'Q{n(m[0])} {n(m[1])} {n(b[0])} {n(b[1])}'
    return d
def circ(x,y,rx,ry=None,j=None,k=9):
    ry=ry or rx;j=min(rx,ry)*.05 if j is None else j;a0=R.uniform(-2.4,-1.2)
    return curve([(x+rx*math.cos(a0+i*2*math.pi/k),y+ry*math.sin(a0+i*2*math.pi/k)) for i in range(k)],j,True)
dot=lambda x,y,r=1.6:circ(x,y,r,r,.2,5)
seg=lambda *a:''.join(poly([a[i],a[i+1]],1) for i in range(0,len(a),2))
def zig(x,y,w,h,k,j=2):return poly([(x+w*i/k,y+(h if i%2 else 0)) for i in range(k+1)],j)

D={}
def dd(f):D[f.__name__]=f;return f
@dd
def sun():return circ(0,0,24)+''.join(poly([(32*math.cos(a),32*math.sin(a)),(R.uniform(44,54)*math.cos(a),R.uniform(44,54)*math.sin(a))],1.5) for a in [i*2*math.pi/11 for i in range(11)])+dot(-8,-5)+dot(8,-5)+curve([(-11,5),(0,13),(11,5)])
@dd
def cools():
    u=17;P=lambda x,y:(x*u,y*u)
    return seg(P(-1,-1.5),P(-1,-.5),P(0,-1.5),P(0,-.5),P(1,-1.5),P(1,-.5),P(-1,.5),P(-1,1.5),P(0,.5),P(0,1.5),P(1,.5),P(1,1.5),P(-1,-.5),P(0,.5),P(0,-.5),P(1,.5),P(1,-.5),P(.5,0),P(-1,.5),P(-.5,0))+poly([P(-1,-1.5),P(0,-2.6),P(1,-1.5)])+poly([P(-1,1.5),P(0,2.6),P(1,1.5)])
@dd
def cat():return circ(0,4,32,28)+poly([(-29,-8),(-31,-40),(-11,-22)])+poly([(11,-22),(31,-40),(29,-8)])+dot(-12,0,2.6)+dot(12,0,2.6)+poly([(-4,9),(4,9),(0,13),(-4,9)],.6)+curve([(-10,20),(-4,21),(0,13)],.8)+curve([(0,13),(4,21),(10,20)],.8)+seg((-20,10),(-50,4),(-20,14),(-50,16),(20,10),(50,4),(20,14),(50,17))
@dd
def dino():return curve([(-54,30),(-34,18),(-22,-2),(-8,-14),(4,-26),(2,-44),(16,-54),(40,-50),(52,-42),(50,-34),(28,-31),(46,-25),(26,-22),(20,-8),(22,10),(12,24)],.8)+poly([(12,24),(14,44),(26,45)],.8)+curve([(-54,30),(-34,30),(-18,26)],.8)+poly([(-18,26),(-14,44),(-1,45)],.8)+curve([(-6,28),(2,31),(12,24)],.6)+poly([(20,-8),(31,-6),(30,1)],.8)+dot(22,-43,2)+poly([(34,-33),(36,-28),(39,-33),(42,-28),(45,-33)],.4)+poly([(-30,12),(-34,2),(-22,-1),(-24,-12),(-9,-13),(-8,-25),(4,-26)],1)
@dd
def rocket():return curve([(0,-52),(16,-32),(18,0),(14,22)],.8)+curve([(0,-52),(-16,-32),(-18,0),(-14,22)],.8)+poly([(-14,22),(14,22)])+circ(0,-14,8)+poly([(-17,2),(-32,24),(-14,20)])+poly([(17,2),(32,24),(14,20)])+poly([(-10,25),(-13,40),(-5,34),(0,54),(6,34),(13,42),(10,25)],1.5)
@dd
def ufo():return circ(0,0,46,13)+curve([(-22,-9),(-18,-32),(0,-38),(18,-32),(22,-9)])+circ(0,-20,8,9)+dot(-3,-21)+dot(3,-21)+dot(-28,2,3)+dot(0,5,3)+dot(28,2,3)+poly([(-22,16),(-36,52)])+poly([(22,16),(36,52)])+seg((-8,22),(-12,44),(8,22),(12,46))
@dd
def ttt():return seg((-15,-44),(-17,45),(16,-46),(14,44),(-46,-15),(45,-17),(-44,16),(46,14))+seg((-40,-38),(-24,-24),(-24,-40),(-40,-24),(-7,-7),(8,8),(8,-8),(-8,8),(24,24),(40,40),(40,24),(24,40))+circ(31,-31,9)+circ(-31,31,9)+circ(31,0,9)+poly([(-52,-50),(52,52)],2)
@dd
def hangman():return poly([(-46,46),(-10,46)])+poly([(-30,46),(-31,-48),(14,-49),(14,-34)])+poly([(-30,-28),(-12,-48)])+circ(14,-24,10)+poly([(14,-14),(13,16)])+seg((14,-6),(0,6),(14,-6),(28,5),(13,16),(2,34))+seg((2,48),(14,48),(20,48),(32,48),(38,48),(50,48))+seg((10,-27),(13,-24),(13,-27),(10,-24),(16,-27),(19,-24),(19,-27),(16,-24))
@dd
def heart():return curve([(0,40),(-26,16),(-42,-8),(-34,-32),(-14,-32),(0,-14)],1.2)+curve([(0,-14),(12,-33),(34,-32),(42,-9),(27,15),(0,40)],1.2)
@dd
def arrowheart():return heart()+poly([(-62,24),(-34,10)])+poly([(35,-19),(62,-33)])+poly([(50,-37),(62,-33),(56,-21)])+poly([(-62,24),(-70,20)])+poly([(-62,24),(-64,33)])+poly([(-56,21),(-64,17)])+word('J+K',0,-3,.6)
@dd
def star():
    p=[(46*math.cos(-math.pi/2+i*4*math.pi/5),46*math.sin(-math.pi/2+i*4*math.pi/5)) for i in range(5)];return poly(p,3,True)
@dd
def flower():return ''.join(circ(18*math.cos(a),-22+18*math.sin(a),10) for a in [i*2*math.pi/5-.3 for i in range(5)])+circ(0,-22,8)+curve([(0,-3),(3,20),(-2,50)])+curve([(1,28),(16,12),(24,14),(18,26),(1,30)])
@dd
def house():return poly([(-34,-4),(-34,44),(34,44),(34,-4)])+poly([(-44,2),(0,-40),(44,2)],2)+poly([(-8,44),(-8,18),(9,18),(9,44)])+poly([(16,2),(28,2),(28,14),(16,14)],1,True)+poly([(20,-24),(20,-42),(30,-42),(30,-14)])+curve([(26,-46),(32,-54),(24,-60),(32,-68)])
@dd
def bus():return poly([(-56,24),(-56,-22),(-50,-28),(32,-28),(36,-6),(55,-3),(56,24)],1.2,True)+poly([(-48,-20),(-32,-20),(-32,-6),(-48,-6)],1,True)+poly([(-27,-20),(-11,-20),(-11,-6),(-27,-6)],1,True)+poly([(-6,-20),(10,-20),(10,-6),(-6,-6)],1,True)+poly([(16,20),(16,-20),(28,-20),(30,20)],1)+circ(-34,26,10)+circ(36,26,10)+dot(-34,26,3)+dot(36,26,3)+poly([(-56,4),(14,4)])+poly([(-56,10),(14,10)])
@dd
def apple():return curve([(0,-18),(-22,-26),(-38,-6),(-30,28),(-10,42),(0,37),(12,42),(32,26),(37,-6),(22,-27),(0,-18)],1.2)+curve([(0,-18),(-1,-32),(6,-46)])+curve([(4,-34),(16,-48),(32,-44),(20,-32),(4,-34)])+circ(16,8,7)+curve([(16,8),(30,2),(40,10),(52,2)])+curve([(18,13),(30,9),(41,17),(54,8),(52,2)])+dot(48,4,1)
@dd
def pizza():return poly([(-38,-30),(0,50),(40,-28)])+curve([(-42,-30),(-20,-44),(18,-44),(44,-28),(38,-20),(0,-34),(-36,-21),(-42,-30)])+circ(-10,-14,8)+circ(14,-10,7)+circ(0,14,7)+curve([(-14,20),(-16,34),(-12,38),(-10,28)])
@dd
def cube():return poly([(-34,-14),(14,-14),(14,36),(-34,36)],1.5,True)+poly([(-12,-36),(36,-36),(36,14),(-12,14)],1.5,True)+seg((-34,-14),(-12,-36),(14,-14),(36,-36),(14,36),(36,14),(-34,36),(-12,14))
@dd
def spiral():return curve([(t*2.1*math.cos(t*.62),t*2.1*math.sin(t*.62)) for t in range(1,23)],.8)
@dd
def bolt():return poly([(8,-50),(-22,6),(-2,4),(-12,50),(26,-12),(4,-10),(22,-50)],1.6,True)
@dd
def smiley():return circ(0,0,38)+poly([(-14,-16),(-13,-4)],.6)+poly([(12,-16),(13,-4)],.6)+curve([(-22,8),(0,24),(22,7)])+curve([(4,22),(6,36),(16,36),(16,17)])+poly([(10,20),(11,29)],.5)
@dd
def eye():return curve([(-50,2),(-24,-22),(4,-27),(30,-20),(52,2)])+curve([(-50,2),(-22,22),(4,26),(30,19),(52,2)])+circ(2,0,19)+circ(2,0,8)+circ(3,0,5)+seg((-34,-19),(-42,-32),(-16,-26),(-20,-41),(4,-29),(4,-45),(24,-25),(31,-39),(40,-13),(51,-25))
@dd
def cloud():return curve([(-40,8),(-50,-8),(-34,-22),(-20,-34),(0,-34),(14,-26),(32,-30),(46,-14),(46,4),(34,10),(-40,8)],1.6)+seg((-26,18),(-32,34),(-6,18),(-12,38),(14,18),(8,34),(32,18),(26,38))
@dd
def plane():return poly([(-34,8),(48,-34),(4,38),(-6,14),(-34,8)],1)+poly([(48,-34),(-6,14),(-4,34),(6,22)],1)
@dd
def trail():return ''.join(curve([(x(t),y(t)),(x(t+.09),y(t+.09)),(x(t+.18),y(t+.18))],.5) for x,y in [(lambda t:-60+t*20+22*math.sin(t*1.9),lambda t:20-20*math.cos(t*1.9)-t*3)] for t in [i*.34 for i in range(18)])
@dd
def football():return curve([(-48,12),(-26,-18),(8,-30),(46,-20),(30,12),(-6,26),(-48,12)],1)+poly([(-20,4),(18,-10)])+seg((-14,-4),(-10,7),(-5,-8),(-1,4),(4,-11),(8,1),(12,-14),(16,-3))
@dd
def ghost():return curve([(-28,42),(-30,0),(-22,-30),(0,-44),(22,-30),(30,0),(28,42)],1)+poly([(-28,42),(-18,32),(-9,43),(0,32),(10,43),(19,32),(28,42)],1)+circ(-10,-12,4,7)+circ(10,-12,4,7)+circ(0,8,5,7)
@dd
def crown():return poly([(-40,28),(-46,-22),(-22,4),(0,-34),(22,4),(46,-22),(40,28)],1.5,True)+dot(-46,-28,4)+dot(0,-40,4)+dot(46,-28,4)+poly([(-39,17),(40,17)])
@dd
def skull():return curve([(-20,22),(-38,8),(-38,-24),(-18,-46),(18,-46),(38,-24),(38,8),(20,22)],1.2)+poly([(-20,22),(-19,44),(19,44),(20,22)])+circ(-15,-8,10,11)+circ(15,-8,10,11)+poly([(0,6),(-5,16),(5,16)],.8,True)+seg((-9,28),(-9,43),(0,28),(0,43),(9,28),(9,43))+zig(-22,-6,14,-7,3,.8)+zig(8,-6,14,-7,3,.8)
@dd
def peace():return circ(0,0,40)+poly([(0,-40),(0,40)])+seg((0,2),(-28,28),(0,2),(28,28))
@dd
def teacher():return curve([(-28,-14),(-30,12),(-18,36),(0,44),(18,36),(30,12),(28,-14)],1)+curve([(-30,6),(-44,-10),(-36,-38),(-10,-48),(18,-46),(40,-34),(44,-8),(30,6)],2)+circ(0,-60,13)+circ(-13,2,10)+circ(13,2,10)+poly([(-3,1),(3,1)],.5)+dot(-12,3)+dot(12,3)+poly([(-24,-16),(-5,-8)],1)+poly([(24,-16),(5,-8)],1)+poly([(-11,28),(-6,22),(0,28),(6,22),(12,28)],.8)+curve([(0,8),(5,16),(-1,17)],.6)
@dd
def robot():return poly([(-28,-34),(28,-34),(28,2),(-28,2)],1.5,True)+poly([(-20,8),(20,8),(22,44),(-22,44)],1.5,True)+poly([(0,-34),(0,-48)])+dot(0,-51,4)+poly([(-17,-25),(-6,-25),(-6,-15),(-17,-15)],.8,True)+circ(12,-20,6)+zig(-15,-8,30,6,6,.6)+poly([(-20,14),(-40,24),(-36,38)])+poly([(20,14),(42,6),(46,-8)])+circ(-8,20,3)+circ(6,20,3)+seg((-10,33),(10,33))
@dd
def stick():return circ(0,-34,12)+poly([(0,-22),(1,14)])+seg((1,14),(-14,46),(1,14),(16,44),(0,-12),(-24,-28),(0,-12),(24,-30))+dot(-4,-36,1)+dot(4,-36,1)+curve([(-6,-31),(0,-27),(6,-31)],.4)+seg((-5,-46),(-8,-54),(0,-47),(0,-56),(5,-46),(9,-54))
@dd
def skater():return D['stick']()+curve([(-36,44),(-28,50),(28,50),(38,42)],.8)+circ(-18,57,5)+circ(18,57,5)+seg((-60,30),(-44,30),(-66,40),(-48,40))
@dd
def baseball():return circ(0,0,34)+curve([(-20,-27),(-9,0),(-20,28)])+curve([(20,-27),(9,0),(20,28)])+seg((-18,-14),(-8,-17),(-15,-3),(-5,-4),(-15,8),(-6,10),(18,-14),(8,-17),(15,-3),(5,-4),(15,8),(6,10))
@dd
def icecream():return poly([(-20,-2),(0,52),(20,-2)],1.2)+curve([(-24,-2),(-28,-20),(-12,-26),(-14,-44),(6,-50),(18,-40),(16,-26),(28,-18),(24,-2),(-24,-2)],1.4)+seg((-14,12),(8,28),(14,10),(-7,28))+circ(4,-55,5)
@dd
def hopscotch():return poly([(-14,56),(14,56),(14,32),(-14,32)],1.5,True)+poly([(-28,32),(28,32),(28,8),(-28,8)],1.5,True)+poly([(0,32),(0,8)])+poly([(-14,8),(14,8),(14,-16),(-14,-16)],1.5,True)+poly([(-28,-16),(28,-16),(28,-40),(-28,-40)],1.5,True)+poly([(0,-16),(0,-40)])+word('1',0,44,.35)+word('2',-14,20,.35)+word('3',14,20,.35)+word('4',0,-4,.35)
@dd
def tally():
    o=''
    for g in range(2):
        x=-44+g*52;o+=seg(*[p for i in range(4) for p in((x+i*9,-18),(x+i*9-2,18))])+poly([(x-7,12),(x+33,-12)])
    return o
@dd
def arrow():return curve([(-46,20),(-20,-16),(10,10),(42,-18)],2)+poly([(24,-22),(43,-19),(36,0)])
@dd
def scribble():return curve([(-40+i*5,(-16 if i%2 else 16)) for i in range(17)],3)
@dd
def x():return poly([(-24,-24),(24,24)],2)+poly([(24,-24),(-24,24)],2)
@dd
def bang():return poly([(-6,-40),(0,14),(9,-40)],1.5,True)+circ(1,32,6)
@dd
def swirlline():return curve([(-56+i*4,14*math.sin(i*.95)) for i in range(29)],.8)
@dd
def moustache():return curve([(0,0),(-12,-10),(-28,-4),(-44,-14),(-34,10),(-14,10),(0,0),(14,10),(34,10),(44,-14),(28,-4),(12,-10),(0,0)],1)
@dd
def triangle():return poly([(-40,34),(-40,-34),(44,34)],1.5,True)+poly([(-40,22),(-28,22),(-28,34)],.8)+word('a',-54,6,.45)+word('b',2,48,.45)+word('c',10,-12,.45)
@dd
def graph():return poly([(-40,-46),(-40,40),(50,40)])+poly([(-46,-38),(-40,-47),(-33,-38)])+poly([(42,33),(51,40),(42,47)])+curve([(-36,-34),(-20,18),(0,32),(20,14),(38,-38)])

EXT={'6':('M16 2C4 6 0 18 0 29A10 10.5 0 1 0 20 29A10 9.5 0 0 0 1 26',20),'7':('M0 0H20L6 40',20),'8':('M10 19C-3 15 -1 0 10 0C21 0 23 15 10 19C-4 23 -3 40 10 40C23 40 24 23 10 19',20),
'9':('M19 13A9.5 10 0 1 1 19 9.5C20 22 17 32 8 40',20),'!':('M2 0L3 27M3 37v2',5),'+':('M0 22H18M9 13V31',18),'=':('M0 17H18M0 27H18',18),'?':('M0 9A9 9 0 1 1 11 18Q8 20 8 28M8 37v2',18),"'":('M2 0L0 9',2),
'-':('M0 22H14',14),'x2':('M0 0',0),'.':('M0 38v2',1),'×':('M0 14L16 30M16 14L0 30',16),'²':('M0 3A5 5 0 1 1 8 8L0 16H10',10)}
def word(t,x=0,y=0,s=1,gap=7,mess=1):
    "字の大きさ・傾き・高さをばらつかせた手書き。点をなぞり直すため、字形の数字だけを少しずらす"
    out=[];cx=0
    for ch in t:
        if ch==' ':cx+=16;continue
        d,w=EXT.get(ch) or F[ch];k=R.uniform(.88,1.12);out.append((d,cx,k,R.uniform(-7,7)*mess,R.uniform(-4,4)*mess));cx+=w*k+gap
    ox=x-(cx-gap)*s/2;oy=y-20*s
    return ''.join(f'\x00{ox+c*s:.1f},{oy+dy*s:.1f},{k*s:.2f},{r:.0f}\x01{d}\x02' for d,c,k,r,dy in out)

# ---- 人の手の線: 折れ線を、震え・筆圧・行き過ぎのある塗りの形に変える
H_=random.Random(1)
def arc(x0,y0,rx,ry,phi,fa,fs,x,y):
    if rx==0 or ry==0 or (x0==x and y0==y):return [(x,y)]
    dx,dy=(x0-x)/2,(y0-y)/2;l=dx*dx/rx/rx+dy*dy/ry/ry
    if l>1:rx*=math.sqrt(l);ry*=math.sqrt(l)
    q=max(0,(rx*rx*ry*ry-rx*rx*dy*dy-ry*ry*dx*dx)/(rx*rx*dy*dy+ry*ry*dx*dx));s=math.sqrt(q)*(-1 if fa==fs else 1)
    cx_,cy_=s*rx*dy/ry,-s*ry*dx/rx;cx,cy=cx_+(x0+x)/2,cy_+(y0+y)/2
    a=math.atan2((dy-cy_)/ry,(dx-cx_)/rx);b=math.atan2((-dy-cy_)/ry,(-dx-cx_)/rx);t=b-a
    if fs and t<0:t+=2*math.pi
    if not fs and t>0:t-=2*math.pi
    k=max(3,int(abs(t)*max(rx,ry)/3));return [(cx+rx*math.cos(a+t*i/k),cy+ry*math.sin(a+t*i/k)) for i in range(1,k+1)]
ARG={'M':2,'L':2,'H':1,'V':1,'A':7,'Q':4,'C':6}
def flat(d):
    out=[];x=y=0;cur=None
    for c,a in re.findall(r'([MLHVAQCmlhvaqc])([^MLHVAQCmlhvaqc]*)',d):
        v=[float(q) for q in re.findall(r'-?\d*\.?\d+',a)];U=c.upper();r=c.islower();k=ARG[U]
        for i in range(0,len(v)-k+1,k):
            w=v[i:i+k];ox,oy=(x,y) if r else (0,0)
            if U=='M' and i==0:cur=[(ox+w[0],oy+w[1])];out.append(cur);x,y=cur[0];continue
            if U in 'ML':n=[(ox+w[0],oy+w[1])]
            elif U=='H':n=[(ox+w[0],y)]
            elif U=='V':n=[(x,oy+w[0])]
            elif U=='A':n=arc(x,y,w[0],w[1],w[2],w[3],w[4],ox+w[5],oy+w[6])
            else:
                P=[(x,y)]+[(ox+w[j],oy+w[j+1]) for j in range(0,k,2)];m=8;n=[]
                for s in range(1,m+1):
                    t=s/m;Q=P
                    while len(Q)>1:Q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(Q,Q[1:])]
                    n.append(Q[0])
            cur+=n;x,y=cur[-1]
    return out
def letters(t,x=0,y=0,s=1,mess=1.):
    "行がうねり、字ごとに大きさ・傾き・幅が違う"
    out=[];cx=0;ph=H_.uniform(0,6);T=[]
    for i,ch in enumerate(t):
        if ch==' ':cx+=17+H_.uniform(-4,5);continue
        d,w=EXT.get(ch) or F[ch];kx,ky=H_.uniform(.8,1.18),H_.uniform(.82,1.2);sh=H_.uniform(-.2,.12)*mess;a=math.radians(H_.uniform(-10,9)*mess);dy=(5*math.sin(ph+i*.9)+H_.uniform(-3,3))*mess
        for p in flat(d):
            q=[]
            for px,py in p:
                X,Y=(px-w/2)*kx-(py-20)*sh,(py-20)*ky;q.append((cx+w*kx/2+X*math.cos(a)-Y*math.sin(a),Y*math.cos(a)+X*math.sin(a)+dy))
            T.append(q)
        cx+=w*kx+9.5+H_.uniform(-3,3)
    return [[(x+(px-cx/2)*s,y+py*s) for px,py in p] for p in T]
def strokes(key):
    if key.startswith('w:'):return letters(key[2:])
    d=D[key]();out=[]
    for part in re.split(r'(\x00.*?\x02)',d):
        if part.startswith('\x00'):
            h,g=part[1:-1].split('\x01');X,Y,S,r=map(float,h.split(','));ca,sa=math.cos(math.radians(r))*S,math.sin(math.radians(r))*S
            out+=[[(X+a*ca-b*sa,Y+a*sa+b*ca) for a,b in p] for p in flat(g)]
        else:out+=flat(part)
    # 形ごとゆがめる(左右や上下がそろわない)
    k=[H_.uniform(-1,1) for _ in range(8)];W=lambda x,y:(x*(1+.07*k[0])+k[1]*.09*y+3.2*math.sin(y*.045+k[2]*3)+2*math.sin(x*.07+k[3]*3),y*(1+.07*k[4])+k[5]*.07*x+3.2*math.sin(x*.045+k[6]*3)+2*math.sin(y*.07+k[7]*3))
    return [[W(*q) for q in p] for p in out]
def noise(*ws):
    P=[(2*math.pi/(w*H_.uniform(.8,1.25)),H_.uniform(0,6.3),a) for w,a in ws];return lambda s:sum(a*math.sin(f*s+p) for f,p,a in P)
def resample(p,st):
    o=[p[0]];acc=0
    for a,b in zip(p,p[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L==0:continue
        t=st-acc
        while t<=L:o.append((a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L));t+=st
        acc=(acc+L)%st
    if math.hypot(o[-1][0]-p[-1][0],o[-1][1]-p[-1][1])>.6:o.append(p[-1])
    return o
def rdp(p,e):
    if len(p)<3:return p
    a,b=p[0],p[-1];L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1e-9
    m,i=max((abs((b[0]-a[0])*(a[1]-q[1])-(a[0]-q[0])*(b[1]-a[1]))/L if L>1e-6 else math.hypot(q[0]-a[0],q[1]-a[1]),j) for j,q in enumerate(p[1:-1],1))
    return rdp(p[:i+1],e)[:-1]+rdp(p[i:],e) if m>e else [a,b]
U=3
SKIN=False
def emit(poly):
    if SKIN:return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in poly)+'Z'
    P=[(round(x*U),round(y*U)) for x,y in poly];d=f'M{P[0][0]} {P[0][1]}l';f=True
    for a,b in zip(P,P[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        if dx==dy==0:continue
        d+=('' if f or dx<0 else ' ')+f'{dx}'+('' if dy<0 else ' ')+f'{dy}';f=False
    return d+'z' if not f else ''
def hand(p,w=4,wob=1.,over=3,tol=.28,press=1.):
    "1本の線 → 塗りの輪郭。wob は震え、over は端の行き過ぎ、press は筆圧の差"
    L=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(p,p[1:]))
    if L<w*1.6:
        x,y=p[0];r=w*H_.uniform(.6,.85);return emit([(x+r*H_.uniform(.75,1.2)*math.cos(i*.9),y+r*H_.uniform(.75,1.2)*math.sin(i*.9)) for i in range(7)])
    if L>24:
        a,b=p[0],p[1];l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1;o=H_.uniform(-.3,1)*over;p=[(a[0]-(b[0]-a[0])/l*o,a[1]-(b[1]-a[1])/l*o)]+p[1:]
        a,b=p[-1],p[-2];l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1;o=H_.uniform(-.3,1)*over;p=p[:-1]+[(a[0]-(b[0]-a[0])/l*o,a[1]-(b[1]-a[1])/l*o)]
    st=2.6;q=resample(p,st)
    for _ in range(2):q=[q[0]]+[((a[0]+2*b[0]+c[0])/4,(a[1]+2*b[1]+c[1])/4) for a,b,c in zip(q,q[1:],q[2:])]+[q[-1]]
    k=min(1,(L/75)**1.3)*wob;nx=noise((95,1.5*k),(38,.75*k),(13,.28*wob));ny=noise((88,1.5*k),(34,.75*k),(12,.28*wob))
    q=[(x+nx(i*st),y+ny(i*st)) for i,(x,y) in enumerate(q)];N=len(q)
    if N<3:q=[q[0],((q[0][0]+q[-1][0])/2,(q[0][1]+q[-1][1])/2),q[-1]];N=3
    pr=noise((70,.24*press),(27,.14*press),(9,.07*press));A=[];B=[]
    for i,(x,y) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(N-1,i+1)];tx,ty=b[0]-a[0],b[1]-a[1];l=math.hypot(tx,ty) or 1;s=i*st;e=(N-1-i)*st
        h=w/2*max(.3,.92+pr(s))*min(1,.62+s/11)*min(1,.3+e/20);j1,j2=H_.uniform(-.22,.22),H_.uniform(-.22,.22)
        A.append((x-ty/l*(h+j1),y+tx/l*(h+j1)));B.append((x+ty/l*(h+j2),y-tx/l*(h+j2)))
    return emit(rdp(A,tol)+rdp(B[::-1],tol))
def hatch(poly,gap,ang,w,wob=1.,inset=.93):
    "形の中をぐしゃぐしゃに塗る1本の線。はみ出しも塗り残しもある"
    ca,sa=math.cos(ang),math.sin(ang);P=[(x*ca+y*sa,-x*sa+y*ca) for x,y in poly];y0,y1=min(p[1] for p in P),max(p[1] for p in P);z=[];y=y0+gap*.8;f=0
    while y<y1-gap*.3:
        X=sorted(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(P,P[1:]+P[:1]) if (a[1]<=y)!=(b[1]<=y))
        if len(X)>1:
            l,r=X[0],X[-1];m,h=(l+r)/2,(r-l)/2*inset;j=lambda:H_.uniform(-.16,.09)*h
            z+=[(m-h-j(),y),(m+h+j(),y+gap*.4)] if not f else [(m+h+j(),y),(m-h-j(),y+gap*.4)];f^=1
        y+=gap*H_.uniform(.7,1.35)
    z=[(x*ca-y*sa,x*sa+y*ca) for x,y in z]
    return hand(z,w,wob,0,.35) if len(z)>2 else ''
FILLED={'sun':0,'heart':0,'apple':0,'bus':0,'pizza':0,'dino':None,'football':0,'icecream':1,'crown':0,'bolt':0,'ghost':None,'arrowheart':None}

# ---- 空いている所を探して散らかす
CELL=10;W,H=1512,982
def hull(P):
    P=sorted(set(P));
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0:h.pop()
            h.append(p)
        return h[:-1]
    return half(P)+half(P[::-1])
def cells(h):
    x0,x1=min(p[0] for p in h),max(p[0] for p in h);y0,y1=min(p[1] for p in h),max(p[1] for p in h);o=set()
    for i in range(int(x0//CELL),int(x1//CELL)+1):
        for j in range(int(y0//CELL),int(y1//CELL)+1):
            x,y=(i+.5)*CELL,(j+.5)*CELL
            if all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])>=-CELL*60*0-1 for a,b in zip(h,h[1:]+h[:1])):o.add((i,j))
    return o
Lz=((300,480),(60,940),264,520);Rz=((1290,1480),(30,950),1250,1540)
ZONE={'edge':[Lz,Rz],'L':[Lz],'R':[Rz],'mid':[((540,1230),(60,850),505,1268)],'side':[((30,230),(300,940),-30,262)],'all':[((0,W),(0,H),-60,W+60)]}
def body(tilts):
    b=BODY
    for i,c in enumerate(['u1','u2']):b=b.replace('<section class="msg user">',f'<section class="msg user {c}">',1)
    for i,c in enumerate(['a1','a2']):b=b.replace('<section class="msg ai">',f'<section class="msg ai {c}">',1)
    return b
def grain():
    "板の目: 板の色の粉つぶを、大きさの違う3枚のタイルで重ねる(絵の上にだけ見える)"
    r=random.Random(3);d='';u=''
    for i,(w,h,n,s) in enumerate([(61,67,150,1.1),(83,79,190,1.5),(103,97,120,2.1)]):
        p=''.join(f'M{r.uniform(1,w-3):.0f} {r.uniform(1,h-3):.0f}l{r.choice([.1,.1,1,2])} {r.choice([.1,-1,-.5])}' for _ in range(n))
        d+=f'<pattern id="g{i}" width="{w}" height="{h}" patternUnits="userSpaceOnUse"><path d="{p}" stroke="{BOARD}" stroke-width="{s}" stroke-linecap="round"/></pattern>';u+=f'<rect width="{W}" height="{H}" fill="url(#g{i})" fill-opacity=".72"/>'
    return f'<defs>{d}</defs>',u
class Board:
    pad=0 # 落書きのまわりに空けるマス(1マス10)
    def __init__(s,seed,w,wob,press,passes,fill=.5,gap=7):
        s.r=random.Random(seed);H_.seed(seed);R.seed(seed);s.used=set();s.out={};s.live=[];s.st=(w,wob,press,passes,fill,gap);s.block(262,0,490,125)
    def block(s,x0,y0,x1,y1):s.used|={(i,j) for i in range(int(x0//CELL),int(x1//CELL)+1) for j in range(int(y0//CELL),int(y1//CELL)+1)}
    def ink(s,key,S,k,thin=1):
        w,wob,press,passes,fill,gap=s.st;w*=thin*min(1.2,max(.55,k**.55));o='';f=FILLED.get(key)
        if fill and f is not None and k>.45:
            P=S[f]+(S[1][1:] if key=='heart' else []);o=hatch(P,gap*max(.7,k**.6),-.75+s.r.uniform(-.25,.25),w*.8,wob)
        main=''
        for n in range(passes):
            for p in S:
                if n==0 or (key[:2]!='w:' and sum(math.dist(a,b) for a,b in zip(p,p[1:]))>70 and s.r.random()<.7):main+=hand(p,w*(1 if n==0 else .62),wob*(1+.5*n),3.5*k+n*3,.34,press)
        return o,main
    def put(s,key,color,size,zone,tilt=20,tol=.04,live=None,at=None,thin=1):
        S0=strokes(key)
        if key.startswith('w:') and len(key)>4 and s.r.random()<.75:
            xs=[p[0] for q in S0 for p in q];a,b=min(xs),max(xs)
            for i in range(s.r.choice([1,1,2])):S0.append([(a+s.r.uniform(-6,12),31+i*7),((a+b)/2,28+i*8+s.r.uniform(-2,3)),(b+s.r.uniform(-14,8),29+i*7+s.r.uniform(-3,3))])
        for t in range(900):
            k=size*(1-.4*t/900);a=math.radians(s.r.uniform(-tilt,tilt));ca,sa=math.cos(a)*k,math.sin(a)*k
            z=s.r.choice(ZONE[zone]);x,y=at or (s.r.uniform(*z[0]),s.r.uniform(*z[1]))
            S=[[(x+p[0]*ca-p[1]*sa,y+p[0]*sa+p[1]*ca) for p in q] for q in S0];xs=[p[0] for q in S for p in q]
            if not at and not any(z[2]<=min(xs) and max(xs)<=(min(z[3],1500) if key[:2]=='w:' else z[3]) for z in ZONE[zone]):continue
            c=cells(hull([p for q in S for p in q]))
            if at or len(c&s.used)<=tol*len(c):
                s.used|={(i+p,j+q) for i,j in c for p in range(-s.pad,s.pad+1) for q in range(-s.pad,s.pad+1)};h,m=s.ink(key,S,k,thin)
                if live:s.live.append((live,color,h,m))
                else:
                    g=s.out.setdefault((color,'mid' if zone=='mid' else 'edge'),['','']);g[0]+=h;g[1]+=m
                return True
        return False
    def many(s,items,zone,cols,lo,hi,**k):
        for it in items:s.put(it,s.r.choice(cols),s.r.uniform(lo,hi),zone,**k)
    def svg(s,edge=.93,mid=.3):
        fill=s.st[4];G=lambda c,h,m,op:f'<g fill="{c}" fill-opacity="{op}">'+(f'<path fill-opacity="{op*fill:.2f}" d="{h}"/>' if h else '')+f'<path d="{m}"/></g>'
        o=''.join(G(c,h,m,edge if z=='edge' else mid) for (c,z),(h,m) in s.out.items());css=''
        for j,(kind,c,h,m) in enumerate(s.live):
            if kind=='wig':css+=f'.l{j}{{transform-box:fill-box;transform-origin:center;animation:wig 11s {-j*2.3:.1f}s infinite}}'
            else:
                p=4+j*7;css+=f'.l{j}{{animation:l{j} 80s linear infinite}}@keyframes l{j}{{0%,{p}%{{clip-path:inset(-10% 105% -10% -5%);opacity:1}}{p+5}%,94%{{clip-path:inset(-10% -5% -10% -5%);opacity:1}}98%,100%{{clip-path:inset(-10% -5% -10% -5%);opacity:0}}}}'
            o+=f'<g class="l{j}">{G(c,h,m,edge)}</g>'
        css+='@keyframes wig{0%,86%,90%,94%,98%{transform:rotate(0)}88%,96%{transform:rotate(4deg)}92%{transform:rotate(-4deg)}}'
        d,g=grain()
        return css,f'<svg width="100%" height="100%" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{d}<g transform="scale({1/U:.4f})">{o}</g>{g}</svg>'

# ---- 消し跡
rnd=random.Random(7)
def smears(n,op):
    o='';s=''
    for _ in range(n):
        x,y=rnd.randint(0,1500),rnd.randint(40,920);a=rnd.randint(-24,14)
        o+=f'<ellipse cx="{x}" cy="{y}" rx="{rnd.randint(220,460)}" ry="{rnd.randint(50,120)}" transform="rotate({a} {x} {y})"/>'
        for _ in range(5):
            dy=rnd.randint(-40,40);L=rnd.randint(120,300);dx=rnd.randint(-120,60)
            s+=f'<path d="M{x+dx} {y+dy}q{L//2} {rnd.randint(-16,4)} {L} 0" transform="rotate({a} {x} {y})" stroke-width="{rnd.uniform(.8,3):.1f}"/>'
    return f'<svg width="100%" height="100%" viewBox="0 0 1512 982" preserveAspectRatio="xMidYMid slice"><defs><radialGradient id="dust"><stop offset="0" stop-color="#fff" stop-opacity="{op}"/><stop offset=".6" stop-color="#fff" stop-opacity="{op*.45:.3f}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><g fill="url(#dust)">{o}</g><g fill="none" stroke="#fff" stroke-opacity="{op*.5:.3f}" stroke-linecap="round">{s}</g></svg>'

# ---- 囲み
def sk(seed):
    global SKIN
    H_.seed(seed);SKIN=True
def box(w,h,m,wv,passes,lw,wob,cross=4,r=0):
    "四辺を別々に引いた四角。角で行き過ぎる"
    o=[];R=H_
    for n in range(passes):
        j=lambda a=2.2:R.uniform(-a,a)*(1+n*.7);c=cross
        for q in ([(m-c,m+j()),(w*.3,m+j(wv)),(w*.66,m+j(wv)),(w-m+c,m+j())],[(w-m+j(),m-c),(w-m+j(wv),h*.5),(w-m+j(),h-m+c)],[(w-m+c,h-m+j()),(w*.62,h-m+j(wv)),(w*.3,h-m+j(wv)),(m-c,h-m+j())],[(m+j(),h-m+c),(m+j(wv),h*.5),(m+j(),m-c)]):
            o.append(hand(q,lw*(1 if n==0 else .6),wob,2,.12))
    return o

# ==== 絵
b=Board(11,4.5,1.4,1.15,1,.5,8);b.pad=3
for k,c,s,z,l in [('dino',GR,1.6,'R','wig'),('bus',YE,1.55,'L',None),('ufo',BL,1.35,'L','wig'),('sun',YE,1.5,'R',None),('cat',WH,1.35,'R',None),('ttt',WH,1.1,'L',None),('house',WH,1.15,'R',None),('rocket',WH,1.3,'L','draw')]:b.put(k,c,s,z,live=l)
b.many(['crown','plane','hopscotch','flower'],'mid',[WH,YE,PK,BL],1.2,1.7,tilt=22)
b.many(['star'],'side',[WH],1.2,1.4)
b.many(['heart','star','spiral','heart','x','w:?','star'],'edge',[PK,YE,BL,WH,PK],.45,.62,tilt=35)
b.live.sort(key=lambda l:l[0]!='draw');motion,doodles=b.svg(.95,.22)
dust=smears(10,.09)
inner=lambda s:s[s.index('>')+1:s.rindex('</svg>')] # 全部同じ 1512x982 の絵なので、入れ子の svg は外す
SCENE=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><style>{motion}</style>'
       f'<rect width="{W}" height="{H}" fill="{BOARD}"/>{inner(dust)}{inner(doodles)}</svg>')
assert len(SCENE)<110000,f'背景が大きすぎる: {len(SCENE)}'

def frame(vb,sl,ground,lines,color,seed):
    "九分割で伸び縮みする囲み。線の縁は、板の色のつぶで欠く"
    r=random.Random(seed);T,Ri,Bo,Le=sl;grit=['']
    for d in lines:
        v=[float(q) for q in re.findall(r'-?\d+\.?\d*',d)];p=list(zip(v[::2],v[1::2]))
        for (x0,y0),(x1,y1) in zip(p,p[1:]):
            for _ in range(max(1,int(math.dist((x0,y0),(x1,y1))/3.2))):
                if r.random()<.62:
                    u=r.random();x,y=x0+(x1-x0)*u,y0+(y1-y0)*u
                    a=r.uniform(.5,1.5)*(.24 if Le<x<vb[0]-Ri else 1);c=r.uniform(.5,1.3)*(.45 if T<y<vb[1]-Bo else 1) # 引き伸ばされる中央は細く
                    if len(grit[-1])>16000:grit.append('') # d は 16,384 字まで
                    grit[-1]+=f'M{x-a:.1f} {y:.1f}L{x:.1f} {y-c:.1f}L{x+a:.1f} {y+c*.3:.1f}L{x+a*.2:.1f} {y+c:.1f}Z'
    paths=[{'d':ground,'color':BOARD}]+[{'d':d,'color':color} for d in lines]+[{'d':d,'color':BOARD} for d in grit]
    assert len(paths)<=64 and all(len(q['d'])<=16384 for q in paths) and max(sl)<=48 and max(vb)<=256
    return {'viewBox':vb,'slice':sl,'paths':paths}
# 塗りは偶奇規則なので、自分と交わる線は交わらない長さに分けて引く
def bubble(color,seed):
    sk(seed)
    pts=[(18,9),(60,6),(120,10),(180,7),(193,16),(190,40),(194,66),(184,80),(176,82),(189,104),(152,84),(100,87),(50,82),(16,85),(7,72),(10,44),(6,22),(16,8),(34,6)]
    pts=[(x+H_.uniform(-1.6,1.6),y+H_.uniform(-1.6,1.6)) for x,y in pts]
    lines=[hand(pts[:10],4.6,1.1,1,.12),hand(pts[9:],4.6,1.1,1,.12),hand([(30,13),(90,11),(150,14)],2.2,1.2,2,.12)]
    return frame((200,108),(26,48,40,26),'M14 10L188 10L188 80L178 81L186 100L154 83L12 83Z',lines,color,seed)
sk(4);reply=frame((200,120),(30,30,30,30),'M10 10H190V110H10Z',box(200,120,9,3.4,1,4.4,1.1,3),WH,4)
sk(9);tips=[(13+9.4*math.cos(-math.pi/2+i*4*math.pi/5),15+9.4*math.sin(-math.pi/2+i*4*math.pi/5)) for i in range(6)]
tool=frame((134,38),(4,10,12,28),'M0 0H134V38H0Z',[hand([p,q],2.6,.5,1,.08) for p,q in zip(tips,tips[1:])]+[hand([(28+i*3,33+(1.5 if i%2 else -1.2)) for i in range(34)],2.4,.4,0,.1)],BL,9)
FRAMES={'yellow':bubble('#f7e08c',2),'pink':bubble('#f8b6c4',7),'reply':reply,'tool':tool}

out=pathlib.Path(__file__).parent/'hooks'/'art.ts'
out.write_text('// draw.py が書き出したもの。直接は直さない\n'
  f'export const BOARD = {json.dumps(BOARD)}\n\nexport const SCENE =\n  {json.dumps(SCENE)}\n\nexport const FRAMES = {json.dumps(FRAMES)} as const\n')
print('背景',len(SCENE),'字 / 囲み',{k:(len(v['paths']),sum(len(q['d']) for q in v['paths'])) for k,v in FRAMES.items()})
