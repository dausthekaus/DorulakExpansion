"""Prepare a training scene from the actual stationhouse source, or test a student's copy."""
import bpy,bmesh,sys,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
ops=bpy.ops
args=sys.argv[sys.argv.index('--')+1:]
example=root/'Source/DHN_Locker_Lesson.blend'
if args:
    # Work on a disposable copy in Blender memory and write only a practice mesh.
    ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()))
    ops.preferences.addon_enable(module='bl_ext.user_default.kenshi_io_tools')
    ops.object.select_all(action='DESELECT')
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get()]
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=next(o for o in objs if o.name=='01 Case')
    if len(objs)>1:ops.object.join()
    o=bpy.context.object
    assert o.location.length<.001 and o.data.uv_layers.active and len(o.data.materials)==1
    o.name='Practice_Locker';o.data.calc_loop_triangles()
    file=root/'Review/Practice_Locker.mesh'
    assert 'FINISHED' in getattr(ops,'export').kenshi_ogre_objects(filepath=str(file),export_colour=False,
        export_skeleton=False,export_animation=False,export_poses=False,apply_modifiers=False,tangent_format='TANGENT_4')
    before=set(bpy.context.scene.objects)
    assert 'FINISHED' in getattr(ops,'import').kenshi_ogre_objects(filepath=str(file),import_normals=True,
        use_selected_skeleton=False,import_animations=False)
    other,=[x for x in set(bpy.context.scene.objects)-before if x.type=='MESH']
    other.data.calc_loop_triangles()
    assert (other.dimensions-o.dimensions).length<.02 and other.data.uv_layers.active and len(o.data.loop_triangles)==len(other.data.loop_triangles)
    print('Practice export verified',file,tuple(other.dimensions),len(other.data.loop_triangles))
else:
    ops.wm.open_mainfile(filepath=str(root/'Source/DHN_Stationhouse.blend'))
    s=bpy.context.scene
    original=s.objects['DHN_Locker']
    for ob in list(s.objects):
        if ob!=original:bpy.data.objects.remove(ob,do_unlink=True)
    original.hide_set(False);original.hide_render=False
    bpy.context.preferences.filepaths.save_version=0
    # Each modeled box is six successive quads. Weld only its own corners, retaining UV seams.
    names=['01 Case']+[side+' '+part for side in ('02 Left','03 Right') for part in ('door','vent','panel','label','handle')]+['04 Kick plate','05 Top cap']
    assert len(original.data.polygons)==6*len(names)
    objs=[]
    for i,name in enumerate(names):
        ob=original.copy();ob.data=original.data.copy()
        s.collection.objects.link(ob);ob.name=name;ob.data.name=name
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index//24!=i],context='VERTS')
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        assert len(bm.faces)==6 and len(bm.verts)==8
        bm.to_mesh(ob.data);bm.free()
        if i:
            p=sum((v.co for v in ob.data.vertices),Vector())/8
            for v in ob.data.vertices:v.co-=p
            ob.location=p
        objs.append(ob)
    bpy.data.objects.remove(original,do_unlink=True)
    ops.object.select_all(action='DESELECT')
    objs[4].select_set(True);bpy.context.view_layer.objects.active=objs[4]
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_distance=38;space.region_3d.view_location=(0,0,11)
            space.region_3d.view_rotation=Vector((-1,3,-1)).to_track_quat('-Z','Y')
            space.overlay.show_overlays=True;space.shading.color_type='TEXTURE'
    ops.wm.save_as_mainfile(filepath=str(example))
