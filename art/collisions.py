"""Box colliders use Blender space. The game converts (x,y,z) to (x,z,-y)."""
from pathlib import Path
import math
from xml.etree import ElementTree as ET
assets=Path(__file__).resolve().parent/'Assets'
def nums(values):return ' '.join(f'{v:.8g}' for v in values)
def block(x,y,z,w,d,h,r=0):return (x,y,z,w,d,h,r)
def incline(x,y,z,width,run,rise,depth):
    # (x,y,z) is the low end of the top surface. Tilt the box around X.
    a=math.atan2(rise,run)
    return block(x,y+run/2+math.sin(a)*depth/2,z+rise/2-math.cos(a)*depth/2,width,math.hypot(run,rise),depth,a)
def write(name,*shapes):
    root=ET.Element('NXUSTREAM2')
    sdk=ET.SubElement(root,'NxuPhysicsCollection',id='DHN',sdkVersion='285',nxuVersion='103')
    scene=ET.SubElement(sdk,'NxSceneDesc',id=name)
    for i,(x,y,z,w,d,h,a) in enumerate(shapes):
        actor=ET.SubElement(scene,'NxActorDesc',id=f'part{i}',hasBody='false')
        ET.SubElement(actor,'globalPose').text='1 0 0 0 1 0 0 0 1 0 0 0'
        box=ET.SubElement(actor,'NxBoxShapeDesc',dimensions=nums([w/2,d/2,h/2]))
        pose=ET.SubElement(box,'NxShapeDesc',name=f'solid{i}')
        if isinstance(a,tuple):
            c,s=math.cos(a[0]),math.sin(a[0])
            tilt=a[1] if len(a)>1 else 0
            ct,st=math.cos(tilt),math.sin(tilt)
            ET.SubElement(pose,'localPose').text=nums([c,-s*ct,s*st,s,c*ct,-c*st,0,st,ct,x,y,z])
            continue
        c,s=math.cos(a),math.sin(a)
        ET.SubElement(pose,'localPose').text=nums([1,0,0,0,c,-s,0,s,c,x,y,z])
    ET.indent(root)
    ET.ElementTree(root).write(assets/f'DHN_{name}.xml')
# Post keeps the vanilla interior and gains a 58-unit approach.
write('Post_Base',block(-2.5,40.7,-31,76,124.6,71.4),incline(-3.16,-152,-53.6,53.8,130.4,58.2,4))
# The entrance uses the same door origin and threshold as the Field Post.
write('Hall_Base',block(-16,78,-40,180,200,90),incline(-16,-176,-65,56,154,70,4))
write("Hall_Room",*(block(x,y,30,5,6,51) for x in (-62,16) for y in (32,121)))
write('Hall_Mask',block(-16,78,58.9,172,192,108.6))
write('Hall_Steps',incline(54,21,5,30,108,54,2.6))
# Upper floor with stairwell on the east side. Partial railings leave both landings free.
write('Hall_Deck',block(-34,78,57.5,144,194,3),block(54,-.5,57.5,32,37,3),block(54,154.5,57.5,32,41,3),
      block(37,75.5,65,1.5,117,12),block(53,17,65,32,1.5,12),block(54,131.5,57.5,32,5,3))
write('Hall_Shell',block(-104,78,59,4,200,108),block(72,78,59,4,200,108),block(-16,176,59,172,4,108),
      block(-66,-20.5,59,72,5,108),block(33.5,-20.5,59,73,5,108),block(-16.5,-20.5,76,27,5,74),block(-16,78,115,180,200,4))
write('Locker',block(0,0,11,18,9,22))
write('Table',block(0,0,5,28,13,10))
# Control tower. Match the dodecagonal perimeter with overlapping floor strips.
def disc(radius,z,h):
    for j in range(-radius,radius,4):
        u=abs(j+2)
        w=min(radius,(radius-u*.5)/math.cos(math.pi/6),2*radius-math.sqrt(3)*u)
        y=58+j
        yield block(-16,y,z,2*w,4,h)
walls=[]
for i in range(1,12):
    a=i*math.pi/6
    walls.append(block(-16+76*math.sin(a),56-76*math.cos(a),59,41.5,4,108,(a,)))
write('Tower_Shell',*walls,*(block(x,-20,59,7,5,108) for x in [-33.5,1.5]),
      *(block(-16,-20,z,28,5,20) for z in [49,103]),*disc(78,114,3))
write('Tower_Base',*disc(78,-40,90),block(-16,-38,2,64,40,6),incline(-16,-212,-65,54,154,70,4),
      *(block(x,-54,-40,10,10,90) for x in [-45,13]))
from spiral import station,limits,edge
# A balcony mask down to deck height also cuts out the porch below in the exterior navmesh.
write('Tower_Mask',*disc(74,58.8,108.4),block(-16,-38,86,56,40,32))
write('Tower_Room',*(block(x,-54,30,4,4,52) for x in [-45,13]))
steps=[]
for i in range(12):
    a=math.radians(-55+10*i)
    run=114*math.sin(math.radians(5))
    t=math.atan2(4.5,run)
    x,y=station(-55+10*i,57*math.cos(math.radians(5)))
    steps.append(block(x-1.25*math.sin(a)*math.sin(t),y+1.25*math.cos(a)*math.sin(t),
        5+4.5*(i+.5)-1.25*math.cos(t),30,14.5,2.5,(a,t)))
write('Tower_Steps',*steps)
deck=[]
for y in range(-17,130,2):
    l,r=limits(y)
    deck.append(block((l+r)/2,y,57.5,r-l,2,3))
for a,b in zip(edge,edge[1:]):
    dx,dy=b[0]-a[0],b[1]-a[1]
    deck.append(block((a[0]+b[0])/2,(a[1]+b[1])/2,65,1.25,math.hypot(dx,dy),12,(math.atan2(-dx,dy),)))
deck.append(block(*station(-30,57.5),65,33,1.25,12,(math.radians(-30),)))
write('Tower_Deck',*deck,block(-16,-38,57.5,64,40,3),
      block(-16,-57,65,62,1.5,12),*(block(x,-36.5,65,1.5,41,12) for x in [-47,15]))
