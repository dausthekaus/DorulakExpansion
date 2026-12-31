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
for name in ("Tower_Mask","Tower_Room","Tower_Steps","Tower_Deck"):
    parts[name].hide_set(True);parts[name].hide_render=True
ops.wm.save_as_mainfile(filepath=str(root/'Source/DHN_Control_Tower.blend'))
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
    print('CHECK',name,tuple(v.dimensions),len(v.data.loop_triangles),len(ob.data.loop_triangles),flush=True)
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
for name,v in loaded.items():v.hide_render=name not in ('Tower_Base','Tower_Shell','Tower_Lower')
# Exterior unchanged
loaded['Tower_Shell'].hide_render=True
for name in ['Tower_Deck','Tower_Room','Tower_Steps']:loaded[name].hide_render=False
aim(s.camera,(-180,-241,482),(-16,39,50))
cam.ortho_scale=317
render("Tower_Upper")

loaded['Tower_Lower'].hide_render=True
loaded['Tower_Deck'].hide_render=True
aim(s.camera,(-195,-174,387),(-16,39,19))
render("Tower_Ground")
