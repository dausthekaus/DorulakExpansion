"""Two-level watch station. Twelve bays, south-facing porch, shared DHN door."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dhn_mesh import *
def rails(edges):
    posts=set()
    for a,b,n in edges:
        for j in range(n+1):
            x,y=Vector(a).lerp(Vector(b),j/n)
            if (x,y) in posts:continue
            posts.add((x,y))
            box((x,y,65),(1.4,1.4,13),0)
        for z in (61,66,71):pipe((*a,z),(*b,z),.8,3 if z==71 else 2)
def point(i,r,z):
    a=(i-.5)*pi/6
    return Vector((-16+r*sin(a)/cos(pi/12),56-r*cos(a)/cos(pi/12),z))
def drum(r,z,R,Z,c):
    for i in range(12):
        face([point(i,r,z),point(i+1,r,z),point(i+1,R,Z),point(i,R,Z)],c)
    for rad,h,step in [(r,z,-1),(R,Z,1)]:
        face([point(step*i,rad,h) for i in range(12)],c)
def bay(i,x,r,z):
    return Vector((-16,56,0))+angle(i*pi/6,'Z')@Vector((x,-r,z))
def plate(x,r,z,w,d,h,c):
    box(bay(i,x,r,z),(w,d,h),c,rot=angle(i*pi/6,'Z'))
def slope(y,z,run,rise,w,d,c,x=-16):
    a=math.atan2(rise,run)
    box((x,y+run/2+sin(a)*d/2,z+rise/2-cos(a)*d/2),(w,math.hypot(run,rise),d),c,rot=angle(a,'X'))
drum(74,4.6,74,113,0)
box((-16,-38,86),(56,40,32),0)
finish('Tower_Mask')
drum(78,-85,78,4.9,1)
for i in range(12):
    for j in range(9):
        for x in [-10.5,10.5]:plate(x,78,-.35-j*10,20.8,4,9.7,random.choice([12,13,14]))
    plate(-21,78,-39,4,6,89,14)
    plate(0,78,2,42,5,5,0)
box((-16,-38,2),(64,40,5.85),0)
for j in range(8):box((-16,-20.5-j*5,4.95),(62,4.8,.15),10)
for x in [-45,13]:
    box((x,-54,-42),(8,8,90),14)
    for j in range(9):box((x,-54,-2-j*10),(10,10,9.7),13)
slope(-212,-65,154,70,54,4,0)
for j in range(28):
    slope(-212+j*5.5,-64.9+j*2.5,5.4,2.45,50,.3,10)
    for x in [-40,8]:slope(-212+j*5.5,-64.8+j*2.5,5.4,2.45,2,.6,3 if j%2 else 1,x)
finish('Tower_Base')
for f in [0,54]:
    for i in range(12):
        if i:
            plate(0,76,31.5+f,42,4,53,5)
            plate(0,79,16+f,39,3,17,2)
            for x in [-14,-7,0,7,14]:plate(x,81,16+f,1,1,14,0)
            for x in [-12,0,12]:
                plate(x,79,38+f,11.3,1.7,23,8)
            for z in [26,43,50]:plate(0,80, z+f,39,2,1.4,0)
            plate(0,81,51+f,43,8,2,4)
            for sign in [-1,1]:
                beam(bay(i,sign*18,82,9+f),bay(i,sign*4,82,24+f),1.6,2,0)
        else:
            plate(0,76,49+f,42,5,20,0)
            for x in [-17.5,17.5]:plate(x,76,22+f,7,6,34,2)
            box((-16,-24,45+f),(30,3,10),0,11)
        plate(-21,78,31+f,4,9,53,0)
        plate(-22,83,31+f,5,2,53,2)
        for z in [10,51]:
            plate(-22,83,z+f,7,4,8,4)
            pipe(bay(i,-22,85,z+f),bay(i,-22,86,z+f),1,2,6)
        plate(0,79,55+f,45,8,6,0)
        plate(0,83,56+f,45,1,1.4,3)
    if not f:
        for x in [-45,13]:
            box((x,-54,30),(4,4,52),0)
            for z in [9,48]:box((x,-54,z),(6,6,8),4)
            beam((x,-54,39),(x,-32,56),3,3,0)
            beam((x,-54,42),(-16+(x+16)*.52,-54,56),2,3,2)
        box((-16,-57,51),(29,3,12),0,11)
        box((-16,-38,57.44),(64,40,3),0)
        for j in range(8):box((-16,-20.5-j*5,59),(63,4.8,.1),10)
        rails([((-47,-57),(15,-57),5),((-47,-57),(-47,-16),3),((15,-57),(15,-16),3)])
        box((-16,-58,65),(24,2,13),1,15)
        finish('Tower_Lower')
# Crown with seamed sheet metal, vent cap and antenna array
drum(89,112,89,116,0)
drum(88,116,31,131,5)
drum(32,131,32,141,1)
drum(37,141,37,144,4)
drum(36,144,9,149,2)
for i in range(12):
    beam(point(i,89,116),point(i,31,131),2,2,0)
    plate(0,89,115,48,2,2,4)
    for z in (133,136,139):plate(0,33,z,16,3,1,2)
    beam(point(i,36,144),point(i,9,149),1,1,0)
for x,h in [(-16,184),(-26,166),(-6,171)]:
    pipe((x,56,145),(x,56,h),1,0)
    pipe((x,56,h-5),(x,56,h),1.5,3)
for z,w in [(154,38),(161,29),(175,17)]:
    beam((-16-w/2,56,z),(-16+w/2,56,z),1.6,1.6,4)
    for sign in [-1,1]:pipe((-16+sign*w/2,56,z-3),(-16+sign*w/2,56,z+4),.6,2)
finish('Tower_Shell')
def liner(z):
    for i in range(12):
        def panel(x,w,h,H,c,r=73.8):
            face([bay(i,x+u,r,v+z) for u,v in [(w,h),(-w,h),(-w,H),(w,H)]],c)
        if i:
            panel(0,20,0,54,5)
            for x in [-12,0,12]:panel(x,5.5,22,44,8,73.5)
            for h in (20,37,44):panel(0,20,h,h+1,0,73)
        else:
            panel(0,20,34,54,0)
            for x in [-17,17]:panel(x,3,0,34,2)
from spiral import station,spans,limits,edge
def floor(z):
    bounds=limits if z==59 else spans
    cuts=sorted(set(range(-18,131,4))|{v for _,v in edge}|{23,120})
    for j,(y,Y) in enumerate(zip(cuts,cuts[1:])):
        l,r=bounds(y)
        L,R=bounds(Y)
        v=[(l,y,z),(r,y,z),(R,Y,z),(L,Y,z)]
        face(v,10 if j%5 else 2)
        if z==59:
            face([(x,y,56) for x,y,_ in reversed(v)],0)
            for k in [1,3]+([0] if y==-18 else [])+([2] if Y==130 else []):
                x,A,_=v[k];X,B,_=v[(k+1)%4]
                face([(x,A,56),(X,B,56),v[(k+1)%4],v[k]],0)
    liner(z)
floor(5)
finish('Tower_Room')
# 24 tapered treads hugging the eastern wall. Walk collision uses paired smooth slopes.
def step_pt(j,r,h):
    return (*station(-60+5*j,r),h)
for j in range(24):
    z=5+2.25*(j+1)
    v=[step_pt(k,r,z) for k,r in [(j,42),(j,72),(j+1,72),(j+1,42)]]
    bottom=[(x,y,z-2.3) for x,y,_ in v]
    face(v,10)
    face(bottom[::-1],0)
    for k in range(4):
        n=(k+1)%4
        face([bottom[k],bottom[n],v[n],v[k]],3 if k==0 else 0)
    for r in (43,71):
        beam(step_pt(j,r,z-3.8),step_pt(j+1,r,z-1.55),2,2.5,4)
for j in range(13):
    z=5+j*4.5
    pipe(step_pt(j*2,43,z),step_pt(j*2,43,z+12),.72,0)
    if j<12:
        pipe(step_pt(j*2,43,z+12),step_pt(j*2+2,43,z+16.5),.9,3)
for j in (6,12,18):
    for r in (44,70):
        box(step_pt(j,r,4+j*1.125),(2,2,j*2.25-2),0)
finish('Tower_Steps')
floor(59)
rails([(a,b,1) for a,b in zip(edge,edge[1:])]+[(edge[0],station(-30,74),2)])
finish('Tower_Deck')
import tower_review
