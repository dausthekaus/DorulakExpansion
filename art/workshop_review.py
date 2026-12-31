import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dhn_mesh import *
s.render.engine='CYCLES';s.cycles.samples=9;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Dry air');s.world.color=(.4,.47,.56)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def aim(ob,pos,target=(-16,32,60)):
    ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('DHN Control_Tower')
cam.type='ORTHO';cam.clip_end=4000;cam.ortho_scale=363
s.camera=bpy.data.objects.new('Survey',cam);s.collection.objects.link(s.camera)
aim(s.camera,(215,-398,228))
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
def load(file,material=m):
    before=set(s.objects)
    result=getattr(ops,'import').kenshi_ogre_objects(filepath=str(file),import_normals=True,use_selected_skeleton=False,import_animations=False)
    assert 'FINISHED' in result
    obj,=[o for o in set(s.objects)-before if o.type=='MESH']
    obj.data.materials.clear();obj.data.materials.append(material)
    return obj
loaded={}
for name in ('Hall_Base','Hall_Steps','Hall_Room','Locker','Table'):
    loaded[name]=load(out/('DHN_'+name+'.mesh'))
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
vanilla=material(game/'data/buildings/materials/props_atlas_regular_diffuse.dds')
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
loaded['Hall_Room'].data.materials[0]=liner
cam.ortho_scale=402
aim(s.camera,(-194,-196,410),(-16,65,32))
for ob in props[0]:ob.hide_render=False
if not os.environ.get('LOFT_ONLY'):render('Workshop')
for name in ('Hall_Deck','Hall_Lower'):
    loaded[name]=load(out/('DHN_'+name+'.mesh'))
loaded['Hall_Deck'].data.materials[0]=liner
for ob in props[1]:ob.hide_render=False
aim(s.camera,(-114,-178,485),(-16,70,56))
render('Loft')
