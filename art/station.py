"""DHN Stationhouse. Blender Z up. Coordinates shared with collisions.py and the layout."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dhn_mesh import *

# A separate, sealed box for the interior terrain cut.
box((-16,78,58.9),(172,192,108.6),0)
finish('Hall_Mask')
# Stone skirt with dressed quoins. Keep collision in one slab, irrespective of stone count.
box((-16,78,-40.4),(180,200,89.7),1)
for j in range(9):
    for k in range(4):
        length=[180,200][k%2]; size=length/7
        for i in range(7+j%2):
            lo=max(0,(i-j%2*.5)*size);hi=min(length,(i+1-j%2*.5)*size)
            x,y=[(0,-101),(91,0),(0,101),(-91,0)][k]
            p=Vector((-16+x,78+y,-.5-10*j))+angle(k*pi/2,'Z')@Vector(((lo+hi-length)/2,0,0))
            box(p,(hi-lo-.23,3,9.72),random.choice([12,13,14]),rot=angle(k*pi/2,'Z'))
    for x in (-106,74):
        for y in (-22,178):box((x,y,-.5-10*j),(8,8,9.76),14)
for x in (-104,72):box((x,78,9),(5,200,9),0)
for x in (-66,33.5):box((x,-20.4,9),(72 if x<0 else 73,5,9),0)
box((-16,176,9),(174,5,9),0)
box((-16,-20,4.65),(28,5,.6),10)
# Driveway. Joins door at Z=5 and disappears underground at Z=-65.
def slope(x,y,z,run,rise,w,depth,c):
    a=math.atan2(rise,run)
    box((x,y+run/2+sin(a)*depth/2,z+rise/2-cos(a)*depth/2),(w,math.hypot(run,rise),depth),c,rot=angle(a,'X'))
slope(-16,-176,-65.32,154,70,56,4,0)
for x in (-43,11):slope(x,-176,-64.4,154,70,3,4.8,4)
for i in range(28):
    y=-176+i*5.5;z=-65+i*2.5
    slope(-16,y,z,5.45,2.48,51,.4,10)
    for x in (-39,7):slope(x,y,z+.09,2.9,1.32,2,.28,3 if i%2==0 else 1)
finish('Hall_Base')

# Exterior. Local coordinates for each facade keep steel sections and fasteners aligned.
for side,(cx,cy,n,w) in enumerate([(-16,-21,5,36),(73,78,5,40),(-16,177,5,36),(-105,78,5,40)]):
    rot=angle(side*pi/2,'Z')
    def p(x,y,z):return Vector((cx,cy,0))+rot@Vector((x,-y,z))
    def slab(x,y,z,a,b,h,c):box(p(x,y,z),(a,b,h),c,rot=rot)
    def pin(x,y,z):pipe(p(x,y,z),p(x,y+1,z),.88,2,6)
    for k in range(n):
        x=(k-2)*w
        if side==0 and k==2:continue
        slab(x,0,62,w,5,99,5)
        for f in [0,54]:
            slab(x,2.8,22+f,w-5,1,18,0)
            slab(x,3.4,22+f,w-7,.7,15,5 if k%2==0 else 2)
            for dx in [-10,-5,0,5,10]:slab(x+dx,4,22+f,1,.8,13.5,0)
            slab(x,3,41+f,w-4,2,19,1)
            for dx in (-1,0,1):
                u=(w-8)/3
                slab(x+dx*u,4.2,41+f,u-1,.7,16.3,8)
            for dz in (32,44,50):slab(x,4.8,dz+f,w-6,1.2,1.15,2 if dz==32 else 0)
            slab(x,5,51+f,w-3,6,1.5,4)
            if k in (0,4):
                for sign in (-1,1):beam(p(x+sign*(w/2-3),5,14+f),p(x-sign*(w/2-3),5,30+f),1.4,2.1,0)
            else:
                for sign in (-1,1):beam(p(x+sign*(w/2-2),5,15+f),p(x+sign*5,5,31+f),1.9,2.2,0)
    for j in range(n+1):
        x=(j-2.5)*w
        for dst in (3,8):slab(x,dst,59,6,1.4,111,0)
        slab(x,5.6,60,2,5,110,2)
        slab(x,5,-5,9,9,34,14)
        for z in (11,59,111):
            slab(x,6,z,8,8,9,4)
            for dz in [-2.1,2.1]:pin(x,10,z+dz)
        for z in (17,65):slab(x,8.85,z,6,.4,3.5,3)
    for z in (10,58,112):
        if side==0 and z==10:
            for dx in (-54,54):slab(dx,3,z,72,8,6,0)
        else:slab(0,3,z,w*n+6,8,6,0)
        if z>10:slab(0,7.2,z+.6,w*n+4,.6,1,3)
# Central raised entrance, recessed seal and shield overhang.
box((-16,-21,78),(36,5,78),0)
box((-16,-26,40),(35,7,3),1,9)
for x in (-32,-.4):
    box((x,-26,24),(4,7,38),2)
    box((x,-30,23),(2,1,34),0)
    beam((x,-29,31),(x,-44,43),2,2,0)
box((-16,-35,44.6),(49,25,3.5),4)
for x in (-39,-29,-19,-9,1,7):box((x,-35,46.6),(1.25,25,1.2),0)
box((-16,-29,79),(42,10,67),0)
box((-16,-35,84),(48,4,26),1,15)
for x in (-35,3):
    box((x,-35,60),(3,3,26),4)
    for z in (53,68,101):pipe((x,-35,z),(x,-38,z),1,2,6)
box((-16,-34.5,58),(32,2,17),2,11)
for x in (-28,-20,-12,-4):box((x,-35,104),(5,2,7),3)
for x in (-95,63):
    for y in (-27,182):
        pipe((x,y,6),(x,y,114),2.3,7)
        for z in (11,35,66,92):pipe((x,y,z),(x,y,z+2),3.1,0)
# Raised monitor roof with deep ribs and contrasting oxidized caps.
box((-16,78,114.5),(199,220,3.5),0)
for sign in (-1,1):
    for j in range(10):
        box((-16+sign*61, -19+j*21.5,121),(77,21.3,2),5 if j%3 else 2,rot=angle(sign*.137,'Y'))
    for j in range(11):
        box((-16+sign*61,-30+j*21.5,122),(77,2,2.7),0,rot=angle(sign*.137,'Y'))
    for y in (-29,185):
        v=[(-16+sign*23,y,115),(-16+sign*100,y,115),(-16+sign*23,y,128)]
        face(v if (sign==1)==(y<0) else v[::-1],4)
    box((-16+sign*98,78,116),(4,219,5),0)
box((-16,78,125),(47,218,22),0)
for x in (-40,8):
    for j in range(10):box((x,-19+j*21.5,131),(1.4,19.3,7.6),8)
box((-16,78,136.8),(56,224,3.3),4)
for j in range(11):box((-16,-30+j*21.5,138.8),(57,2,2.3),0)
box((-16,-32,124),(38,2.7,16),2,11)
# Offset exhaust stack cluster with copper collars, service risers and guards.
for x,y,h in [(37,147,165),(55,147,153),(-84,143,151)]:
    pipe((x,y,115),(x,y,h),6,0,12)
    for z in (126,h-9,h):pipe((x,y,z),(x,y,z+2.3),7.5,4,12)
    pipe((x,y,h+2.31),(x,y,h+2.42),5.5,1,12)
    for z in (h-6,h-3):pipe((x,y,z),(x,y,z+.85),6.7,2,12)
    pipe((x,y+8,117),(x,y+8,h-5),1,7)
finish('Hall_Shell')
# Keep the lower facade visible when viewing the loft. Split at the steel floor band.
import bmesh
upper=parts['Hall_Shell']
lower=upper.copy();lower.data=upper.data.copy()
lower.name='DHN_Hall_Lower';lower.data.name=lower.name
s.collection.objects.link(lower);parts['Hall_Lower']=lower
for ob in (lower,upper):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        plane_co=(0,0,58),plane_no=(0,0,1),clear_outer=ob==lower,clear_inner=ob==upper)
    bm.to_mesh(ob.data);bm.free()


# Interior liners are one-sided so the camera can see through the near walls.
def liner(z):
    def wall(a,b,c,d,t):
        face([(*a,c+z),(*b,c+z),(*b,d+z),(*a,d+z)],t)
    for i in range(5):
        for x,k in [(-101.8,1),(69.8,-1)]:
            y=1.2+i*38.4
            wall((x,y-19.2*k),(x,y+19.2*k),0,54,5)
            for u in [-10,0,10]:
                xx=x+.25*k
                wall((xx,y+u-4.6*k),(xx,y+u+4.6*k),28,44,8)
            for dz in (13,26,46):wall((x+.34*k,y-19.2*k),(x+.34*k,y+19.2*k),dz,dz+1,0)
        x=-84.8+34.4*i
        wall((x-17.2,173.8),(x+17.2,173.8),0,54,5)
        if i!=2 or z>5:wall((x+17.2,-17.8),(x-17.2,-17.8),0,54,5)
        else:
            wall((x+17.2,-17.8),(x-17.2,-17.8),34,54,0)
            wall((-30,-17.8),(-33.2,-17.8),0,34,0)
            wall((1.2,-17.8),(-3,-17.8),0,34,0)
        if i!=2:
            wall((x+12,-17.6),(x-12,-17.6),28,44,8)
            wall((x-12,173.6),(x+12,173.6),28,44,8)
def tiles(x1,x2,y1,y2,n,h,z):
    w=(x2-x1)/n;d=(y2-y1)/h
    for i in range(n):
        for j in range(h):
            x=x1+i*w;y=y1+j*d
            face([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],10 if -31<x+w/2<-2 else (2 if (i+j)%4 else 5))
            if i==0 or j==0:continue
            face([(x,y,z+.04),(x+w,y,z+.04),(x+w,y+.15,z+.04),(x,y+.15,z+.04)],0)
            face([(x,y,z+.05),(x+.15,y,z+.05),(x+.15,y+d,z+.05),(x,y+d,z+.05)],0)
tiles(-102,70,-18,174,9,10,5)
liner(5)
for x in (-62,16):
    for y in (32,121):
        for u in (-2,2):box((x+u,y,30),(1,6,51),0)
        box((x,y,30),(4,1.3,51),2)
        for z in (8,53):box((x,y,z),(7,8,5),4)
        box((x,y,15),(5.3,6.2,4),3)
finish('Hall_Room')
slope(54,21,4.65,108,54,30,2.3,0)
for i in range(27):
    box((54,23+i*4,5.5+i*2),(30,4,2),10)
    box((54,21.1+i*4,6+i*2),(30,.55,1),3)
for x in (39.6,68.4):
    for i in range(10):
        z=5+6*i
        pipe((x,21+12*i,z),(x,21+12*i,z+11),.68,0,6)
    pipe((x,21,16),(x,129,70),.95,3)
    beam((x,21,4),(x,129,58),1.5,4,4)
finish('Hall_Steps')
for x1,x2,y1,y2,n,h in [(-102,38,-18,174,7,10),(38,70,-18,18,2,2),(38,70,129,174,2,2)]:
    box(((x1+x2)/2,(y1+y2)/2,57.4),(x2-x1,y2-y1,3.05),0)
    tiles(x1,x2,y1,y2,n,h,59)
liner(59)
for a,b,count in [((37,17),(37,133),8),((37,17),(69,17),2)]:
    for i in range(count+1):
        if count==2 and i==0:continue
        x,y=Vector(a).lerp(Vector(b),i/count)
        pipe((x,y,59),(x,y,71),.75,0,6)
    for z in (65,71):pipe((*a,z),(*b,z),.77,3)
finish('Hall_Deck')

# Independent player-buildable furniture.
box((0,0,11),(18,9,21),0)
for x in (-4.4,4.4):
    box((x,-4.65,11),(8.35,.65,20),5)
    box((x,-5.06,17.6),(6.5,.35,4.3),2,11)
    box((x,-5.03,6),(6,.29,6),0)
    box((x,-5.28,13.5),(3,.46,1.4),3)
    box((x*.44,-5.45,10.9),(.67,.9,3),2)
for z in (.65,21.45):box((0,0,z),(18.8,9.7,1.3),4)
finish('Locker')
for x in (-12,12):
    for y in (-5,5):
        box((x,y,5),(1.6,1.6,10),0)
        box((x,y,.65),(2.3,2.3,1.3),4)
    box((x,0,2),(1,10,1),2)
box((0,0,9.4),(28,13,1.25),2)
box((0,0,8.3),(26,11,1),0)
box((0,0,2),(24,1,1),0)
box((0,0,10.05),(17,10,.12),10)
for x in (-12,12):box((x,0,10.07),(2,12,.16),9)
for x in (-6,6):
    box((x,-2,7),(10,7,2),5)
    box((x,-5.65,7),(5,.5,.7),3)
finish('Table')
s.render.engine='CYCLES';s.cycles.samples=9;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Dry air');s.world.color=(.4,.47,.56)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def aim(ob,pos,target=(-16,54,44)):
    ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('DHN Stationhouse')
cam.type='ORTHO';cam.clip_end=4000;cam.ortho_scale=461
s.camera=bpy.data.objects.new('Survey',cam);s.collection.objects.link(s.camera)
aim(s.camera,(276,-366,211))
for loc,power,size,color in [((-100,-155,233),950000,115,(1,.81,.61)),((170,37,132),480000,128,(.71,.86,1)),((-90,161,145),790000,90,(1,.86,.65))]:
    ops.object.light_add(type='AREA')
    ob=bpy.context.object;ob.data.energy=power*3.8;ob.data.size=size;ob.data.color=color;aim(ob,Vector(loc)*1.9)
ops.mesh.primitive_plane_add(size=1800,location=(0,0,-23))
plane=bpy.context.object;plane.name='Terrain preview only'
f=bpy.data.materials.new('Sand');f.diffuse_color=(.31,.242,.17,1);plane.data.materials.append(f)
plane.hide_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.region_3d.view_distance=475;space.region_3d.view_location=(-16,60,50)
        space.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();space.shading.color_type='TEXTURE'
        space.overlay.show_overlays=False
ops.object.select_all(action='DESELECT')
for name in ("Hall_Mask","Table","Locker","Hall_Room","Hall_Steps","Hall_Deck"):
    parts[name].hide_set(True);parts[name].hide_render=True
ops.wm.save_as_mainfile(filepath=str(root/'Source/DHN_Stationhouse.blend'))
def load(file,material=m):
    before=set(s.objects)
    result=getattr(ops,'import').kenshi_ogre_objects(filepath=str(file),import_normals=True,use_selected_skeleton=False,import_animations=False)
    assert 'FINISHED' in result
    obj,=[o for o in set(s.objects)-before if o.type=='MESH']
    obj.data.materials.clear();obj.data.materials.append(material)
    return obj
loaded={}
for name,ob in parts.items():
    ob.hide_set(False)
    path=out/('DHN_'+name+'.mesh')
    ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    result=getattr(ops,'export').kenshi_ogre_objects(filepath=str(path),export_colour=False,export_skeleton=False,export_animation=False,export_poses=False,apply_modifiers=False,tangent_format='TANGENT_4')
    assert 'FINISHED' in result
    ob.hide_render=True
    v=loaded[name]=load(path)
    ob.data.calc_loop_triangles();v.data.calc_loop_triangles()
    print('CHECK',name,tuple(v.dimensions),len(v.data.loop_triangles),flush=True)
    assert (v.dimensions-ob.dimensions).length<.1 and len(v.data.loop_triangles)==len(ob.data.loop_triangles) and v.data.uv_layers.active
t.image=bpy.data.images.load(str(out/'DHN_Post.dds'))
# Door preview only. The actual game supplies its sliding door at runtime.
door=bpy.data.materials.new("Door reference");door.use_nodes=True
tex=door.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(Path(os.environ['KENSHI_PATH'])/'data/newland/Assets/Textures/_New-House_components_DIF.dds'))
door.node_tree.links.new(tex.outputs[0],door.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
door_obj=load(Path(os.environ['KENSHI_PATH'])/'data/buildings/StormBuildings/Storm_Shack_Door.mesh',door)

def render(title):
    s.render.filepath=str(root/'Review'/('DHN_'+title+'.png'))
    ops.render.render(write_still=True)
for name,v in loaded.items():v.hide_render=name not in ('Hall_Base','Hall_Shell','Hall_Lower')
render("Stationhouse")
# Kenshi culls the outward face of each room liner.
liner=m.copy();nodes=liner.node_tree.nodes;links=liner.node_tree.links
mix=nodes.new('ShaderNodeMixShader')
links.new(nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
links.new(nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
links.new(mix.outputs[0],nodes.get('Material Output').inputs[0])
import json
game=Path(os.environ['KENSHI_PATH'])
paf=game/'mods/PowerArmorFramework/workbench'
def material(path):
    mat=m.copy();tx=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    tx.image=bpy.data.images.load(str(path))
    return mat
station=material(paf/'PAF_Station.dds');storage=material(paf/'PAF_Storage.dds')
vanilla=material(game/'data/buildings/materials/props_atlas_regular_diffuse.dds')
library={34:loaded['Locker'],36:loaded['Table']}
for key,asset in zip((200,210,211,212,213,214),('Station','ProcessorBin','ServoBin','FrameBin','PlateBin','ModuleChest')):
    library[key]=load(paf/('PAF_'+asset+'.mesh'),station if key==200 else storage)
for key,file in [(3460,'bed1'),(3468,'chair1'),(3470,'shelf1')]:
    library[key]=load(game/('data/buildings/furniture/new_furniture01/'+file+'.mesh'),vanilla)
for item in library.values():item.hide_render=True
props=[[],[]]
for name,floor,x,y,deg in json.loads((root/'workshop.json').read_text()):
    key=int(name.split('-')[0])
    if key==5418:continue # ceiling fixtures hidden from cutaway
    ob=library[key].copy();s.collection.objects.link(ob);ob.location=(x,y,5+54*floor+.12)
    ob.rotation_euler.z=math.radians(deg)
    if key in (3460,3470):ob.scale=(1.1,)*3
    props[floor].append(ob)
for name in ('Hall_Room','Hall_Deck'):
    loaded[name].data.materials[0]=liner
loaded['Hall_Shell'].hide_render=True
loaded['Hall_Lower'].hide_render=True
loaded['Hall_Room'].hide_render=False
loaded['Hall_Steps'].hide_render=False
cam.ortho_scale=440;aim(s.camera,(76,-200,390),(-16,66,30))
for ob in props[0]:ob.hide_render=False
render('Workshop')
loaded['Hall_Deck'].hide_render=False
loaded['Hall_Lower'].hide_render=False
for ob in props[1]:ob.hide_render=False
aim(s.camera,(76,-200,435),(-16,66,49))
render('Loft')
