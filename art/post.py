"""DHN Field Post. Run in Blender with Kenshi IO."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dhn_mesh import *
# Foundation. Retain the door opening and the stock floor plane. Mortared courses.
box((-2.5,40,-31.2),(75.6,126,70.8),1)
for j in range(10):
    z=1-j*7.1
    for y in (-23.4,103.4):
        for i in range(4+j%2):
            a=max(-41,-41+19.25*(i-.5*(j%2)));b=min(36,-41+19.25*(i+1-.5*(j%2)))
            box(((a+b)/2,y,z),(b-a-.25,2.25,6.87),random.choice([12,13,14]))
    for x in (-40.6,35.6):
        for i in range(7+j%2):
            a=max(-22,-22+17.7*(i-.5*(j%2)));b=min(102,-22+17.7*(i+1-.5*(j%2)))
            box((x,(a+b)/2,z),(2.1,b-a-.22,6.87),random.choice([12,13,14]))
box((-2.5,40,3.68),(78,129,1.2),0)
# Inclined steel approach, z=4.56 at y=-21.6. Bottom disappears into terrain.
r=math.atan(.407595/.913163)
def ramp(x,y,w,d,h,z,c):
    box((x,y,4.56+(y+21.6)*math.tan(r)+z),(w,d,h),c,rot=angle(r,'X'))
ramp(-3.16,-86.56,53.8,142.7,4,-2.25,0)
for x in (-29,22.7):
    ramp(x,-86.56,2.7,142.7,5,-1.8,4)
for i in range(28):
    y=-23.88-i*4.64
    ramp(-3.16,y,49.2,4.94,.48,-.18,10)
    if i%3==0:
        for x in (-25.5,19.1): ramp(x,y,2,4.7,.28,.1,3)
# Interior shell lip, threshold and baseboard.
for x in [-38.5,33.55]: box((x,40,10.35),(4.1,127,11.65),0)
box((-2.5,101,10.35),(69,5,11.65),0)
for x,w in [(-35.3,10.4),(16.1,38.4)]:box((x,-20.9,10.35),(w,4.5,11.65),0)
for x in [-40,35]:
    box((x,40,6.55),(4.6,129,3),4)
    box((x,40,15.85),(4.8,129,1.45),2)
finish("Post_Base")
# Side elevations. Recessed glazed bays, rolled steel flanges, diagonal gussets.
for sign,x in [(-1,-38.5),(1,33.55)]:
    def side(distance,y,z,w,h,thick,c):
        box((x+sign*distance,y,z),(thick,w,h),c)
    side(0,40,35.15,127,38,4.1,5)
    for y in [-1,40,81]:
        side(2.13,y,27,36,19,.7,5)
        side(2.49,y,24.6,31,10,.6,0)
        side(2.92,y,24.6,29.6,8.8,.43,5)
        for u in [-11,-5.5,0,5.5,11]: side(3.22,y+u,24.7,1,7,.6,2)
        side(2.38,y,39.1,35,17.6,1.7,1)
        side(3.33,y,39.1,32.5,15.3,.42,7)
        for u in [-10,0,10]:
            side(3.64,y+u,39.1,9.2,13.9,.36,8)
        for u in [-15.5,-5,5,15.5]: side(4.05,y+u,39.1,1.1,15.5,.73,0)
        for z in (31.4,40.9,46.8):side(4.24,y,z,32.9,.79,1,0)
        side(4.7,y,47.62,35,1.12,5.8,4)
        side(3.1,y,30.45,34.2,1.15,3.5,2)
        for u in (-1,1):
            a=(x+sign*4,y+u*18,17);b=(x+sign*4,y+u*7,30.4)
            beam(a,b,1.6,2.25,0)
    for y in [-21.5,19.5,60.5,101.5]:
        for offset in (2.3,6.1):side(offset,y,29.8,5.2,50.4,1.15,0)
        side(4.2,y,29.8,1.55,49,3.8,2)
        side(4.45,y,8.4,7.7,8,6.5,0)
        side(4.45,y,51,7.5,7.2,6,4)
        side(6.8,y,28,5.6,4,.35,3)
        for z in (11,17,42,49,53):
            pipe((x+sign*6,y,z),(x+sign*7.7,y,z),.77,2,6)
    side(3.5,40,53,129,5,7.4,0)
    side(7.32,40,54.6,129,.9,.48,3)
# Front. Sliding door supplied by Kenshi, space reserved left of center.
for x,w in [(-35.3,10.4),(16.1,38.4)]:box((x,-20.9,35),(w,4.5,38),5)
box((-16.6,-20.9,46.25),(27.1,4.5,15.5),5)
for x in [-38,-31.95,-1.05,33.4]:
    box((x,-24.5,29.5),(3.8,4,49.5),0)
    box((x,-26.7,28),(2.55,.55,44),2)
    for z in (9,35,47):pipe((x,-26.8,z),(x,-27.6,z),.72,1,6)
box((-16.5,-24.6,39.45),(32,6,2.35),0,9)
box((-16.5,-27.5,41.15),(36,15,1.45),4)
for x in (-32,-1):
    beam((x,-26,33),(x,-34,40.9),1.25,1.25,0)
box((-16.5,-24.8,48.2),(32.7,3.6,11.8),1,15)
box((16,-24,32),(28,3.5,18.6),0)
for x in (7.8,16,24.2):box((x,-26,32),(7.55,.65,15.45),8)
for z in (24.4,35.5,39.7):box((16,-26.65,z),(26,.8,1.1),2)
box((16,-26.5,41.6),(30,8,1.45),4)
box((16,-23.95,16.1),(28,3,10.1),2,11)
box((16,-23.8,47.75),(26,1,4.5),6)
for x in (4,28):
    pipe((x,-25.5,47.75),(x,-23,47.75),.69,0,6)
# Rear. Service pipes and enclosed heat exchangers.
box((-2.5,101,35),(72,5,38),5)
for x in (-26,-2,22):
    box((x,105,34),(18,4,27),0)
    box((x,107.5,34),(16,1.3,24),11)
for x in (-37,-14,10,33):
    pipe((x,107,9),(x,107,54),1.7,7)
    for z in (14,32,48):pipe((x,107,z),(x,107,z+1.6),2.3,0)
    pipe((x,107,9),(x,99,9),1.73,7)
# Folded steel roof. Raised ridge, standing seams, duct intake and paired stacks.
box((-2.5,40,54.4),(86,134,3.2),0)
for sign in (-1,1):
    slope=-sign*math.atan(8/43)
    for j in range(8):
        box((-2.5+sign*21.5,-17.7+j*16.5,59.7),(44,16.4,1.55),5 if j%3 else 2,rot=angle(-slope,'Y'))
    for j in range(9):
        box((-2.5+sign*21.5,-26+j*16.5,60.4),(44,1.4,2.2),0,rot=angle(-slope,'Y'))
    for y in (-25.5,105.5):
        x=-2.5+sign*43
        v=[(-2.5,y,55),(x,y,55),(-2.5,y,63.7)]
        face(v if (sign==1)==(y<0) else v[::-1],4)
        beam((-2.5,y,56),(x,y,55.9),1.5,2.5,0)
box((-2.5,40,64),(5.3,135,2.25),4)
box((-2.5,41,64),(14,51,6),0)
box((-2.5,41,67.16),(11.5,47,.6),11)
for x in (-9.5,4.5):box((x,41,66.6),(1,51,1.4),3)
for x,y,z in [(21,84,77),(10,84,84)]:
    pipe((x,y,57),(x,y,z),3.6,0,12)
    for k in (63,z-5,z):pipe((x,y,k),(x,y,k+1.6),4.5,4,12)
    pipe((x,y,z+1.59),(x,y,z+1.71),3.2,1,12)
finish("Post_Shell")
# Interior. One-sided liners disappear on the near wall for top-down play.
for i in range(4):
    for j in range(7):
        x=-36.7+17.15*i;y=-18.66+16.76*j
        q=[(x,y),(x+17.08,y),(x+17.08,y+16.69),(x,y+16.69)]
        face([(a,b,4.9-.0046*b) for a,b in q],10 if i==1 else 2)
def panel(a,b,z1,z2,c):
    if a[1]==b[1]: a,b=b,a  # end walls face into the room
    face([(*a,z1),(*b,z1),(*b,z2),(*a,z2)],c)
for x in (-36.4,31.45):
    for y in [-1,40,81]:
        def strip(d,w,z1,z2,c):
            a=x+(-d if x>0 else d)
            u=y+min(w,20.5)*(1 if x<0 else -1)
            panel((a,2*y-u),(a,u),z1,z2,c)
        strip(0,20.5,15,52.3,5)
        strip(.12,16,31,47,1)
        for y0 in (y-10,y,y+10):
            w=4.46*(1 if x>0 else -1)
            xx=x+(.22 if x<0 else -.22)
            panel((xx,y0+w),(xx,y0-w),32,46,8)
        strip(.4,16,40.4,41.3,0)
        strip(.25,17,29.4,31,2)
    for y in (19.5,60.5):
        dy=1.69*(1 if x<0 else -1)
        xx=x+(.1 if x<0 else -.1)
        panel((xx,y-dy),(xx,y+dy),12,52,0)
panel((31.6,98.39),(-36.5,98.39),15,52,5)
panel((31.6,98.1),(-36.5,98.1),29,31,4)
panel((-36.6,-18.55),(-30,-18.55),15,52,5)
panel((-3,-18.55),(31.6,-18.55),15,52,5)
panel((-30,-18.55),(-3,-18.55),38.5,52,0)
panel((3,-18.39),(29,-18.39),24,40,8)
finish("Post_Interior")
s.render.engine='CYCLES';s.cycles.samples=9;s.cycles.use_denoising=True
s.render.resolution_x=1280;s.render.resolution_y=960;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Dry air');s.world.color=(.4,.47,.56)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def aim(ob,pos,target=(-2,20,19)):
    ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('DHN Post')
cam.type='ORTHO';cam.ortho_scale=235
s.camera=bpy.data.objects.new('Survey',cam);s.collection.objects.link(s.camera)
aim(s.camera,(223,-277,154))
for loc,power,size,color in [((-100,-155,233),950000,115,(1,.81,.61)),((170,37,132),480000,128,(.71,.86,1)),((-90,161,145),790000,90,(1,.86,.65))]:
    ops.object.light_add(type='AREA')
    ob=bpy.context.object;ob.data.energy=power;ob.data.size=size;ob.data.color=color;aim(ob,loc)
ops.mesh.primitive_plane_add(size=1800,location=(0,0,-14))
plane=bpy.context.object;plane.name='Terrain preview only'
f=bpy.data.materials.new('Sand');f.diffuse_color=(.31,.242,.17,1);plane.data.materials.append(f)
plane.hide_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.region_3d.view_distance=246;space.region_3d.view_location=(0,22,17)
        space.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();space.shading.color_type='TEXTURE'
        space.overlay.show_overlays=False
ops.object.select_all(action='DESELECT')
ops.wm.save_as_mainfile(filepath=str(root/'Source/DHN_Post.blend'))
def load(file,material=m):
    before=set(s.objects)
    result=getattr(ops,'import').kenshi_ogre_objects(filepath=str(file),import_normals=True,use_selected_skeleton=False,import_animations=False)
    assert 'FINISHED' in result
    obj,=[o for o in set(s.objects)-before if o.type=='MESH']
    obj.data.materials.clear();obj.data.materials.append(material)
    return obj
loaded={}
for name,ob in parts.items():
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
load(Path(os.environ['KENSHI_PATH'])/'data/buildings/StormBuildings/Storm_Shack_Door.mesh',door)
loaded['Post_Interior'].hide_render=True
s.render.filepath=str(root/'Review/DHN_Post.png')
ops.render.render(write_still=True)
loaded['Post_Interior'].hide_render=False
loaded['Post_Shell'].hide_render=True
# Kenshi culls the outward face of each room liner.
liner=m.copy();nodes=liner.node_tree.nodes;links=liner.node_tree.links
mix=nodes.new('ShaderNodeMixShader')
links.new(nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
links.new(nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
links.new(mix.outputs[0],nodes.get('Material Output').inputs[0])
loaded['Post_Interior'].data.materials[0]=liner
cam.ortho_scale=253;aim(s.camera,(95,-93,239),(0,24,12))
s.render.filepath=str(root/'Review/DHN_Inside.png')
ops.render.render(write_still=True)
